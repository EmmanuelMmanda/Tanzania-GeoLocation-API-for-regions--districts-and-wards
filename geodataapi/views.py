from django.http import FileResponse, Http404, JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods, require_safe
from django.utils.cache import patch_vary_headers
from pathlib import Path

from .catalog import PEMBA_REFERENCE, PEMBA_REGIONS, WITHHELD, catalog, norm

LEGACY_ROOT = {"data": [{
    "message": "Hello, Users. You're at the Tanzania GeoData API index.",
    "regions_endpoint": "/api/v1/regions/",
    "districts_endpoint": "/api/v1/districts/",
    "wards_endpoint": "/api/v1/wards/",
    "github_repo": "https://github.com/EmmanuelMmanda/Tanzania-GeoLocation-API-for-regions--districts-and-wards",
    "vercel_deployment": "https://tzgeodata.vercel.app/",
}]}
CSP = ("default-src 'self'; object-src 'none'; base-uri 'none'; "
       "frame-ancestors 'none'; form-action 'none'; script-src 'self'; style-src 'self'")
SITE = Path(__file__).parent / "site"
ASSETS = {
    "query.1.css": "text/css; charset=utf-8",
    "query.1.js": "text/javascript; charset=utf-8",
    "geo.1.css": "text/css; charset=utf-8",
    "geo.3.js": "text/javascript; charset=utf-8",
    "figtree.woff2": "font/woff2",
    "icon.svg": "image/svg+xml",
    "location-picker.html": "text/html; charset=utf-8",
    "Figtree-OFL.txt": "text/plain; charset=utf-8",
}


def answer(data, status=200):
    res = JsonResponse(data, status=status, json_dumps_params={"ensure_ascii": False})
    res["Access-Control-Allow-Origin"] = "*"
    res["Cache-Control"] = "public, max-age=300, s-maxage=3600" if status == 200 else "no-store"
    return res


def not_found():
    return answer({"error": "not_found"}, 404)


@require_safe
def explore(request):
    response = render(request, "geodataapi/index.html")
    response["Content-Security-Policy"] = CSP
    response["Cache-Control"] = "public, max-age=60, s-maxage=600"
    return response


@require_safe
def index(request):
    preferred = request.get_preferred_type(["application/json", "text/html"])
    response = explore(request) if preferred == "text/html" else answer(LEGACY_ROOT)
    patch_vary_headers(response, ["Accept"])
    return response


@require_safe
def asset(request, name):
    if name not in ASSETS:
        raise Http404
    file_name = "OFL-Figtree.txt" if name == "Figtree-OFL.txt" else name
    res = FileResponse((SITE / file_name).open("rb"), content_type=ASSETS[name], as_attachment=name == "location-picker.html")
    res["Cache-Control"] = "public, max-age=86400"
    return res


@require_http_methods(["GET"])
def all_regions(request):
    return answer({"regions": [x["region"] for x in catalog()[0]]})


@require_http_methods(["GET"])
def all_districts(request):
    return answer({"districts": [x["District"] for x in catalog()[1]]})


@require_http_methods(["GET"])
def all_wards(request):
    return answer({"wards": [x["Ward"] for x in catalog()[2]]})


@require_http_methods(["GET"])
def districts_by_name(request, region):
    # Keep v1 capitalization, matches and ordering for existing consumers.
    return answer({"districts": [x["District"] for x in catalog()[1] if x["region"] == region.capitalize() + " Region"]})


@require_http_methods(["GET"])
def wards_by_name(request, district):
    # v1 historically accepts a substring. V2 never assumes a partial match.
    return answer({"wards": [x["Ward"] for x in catalog()[2] if district.lower() in x["District"].lower()]})


@require_safe
def v2_regions(request):
    _, _, _, regions, _, _, _, meta = catalog()
    return answer({"version": meta["version"], "regions": [{"id": k, "name": v} for k, v in regions.items()]})


@require_safe
def v2_districts(request, region):
    _, _, _, regions, districts, _, _, meta = catalog()
    if region not in regions:
        return not_found()
    data = {
        "version": meta["version"],
        "region": {"id": region, "name": regions[region]},
        "districts": sorted(districts.get(region, []), key=lambda item: norm(item["name"])),
    }
    if region in PEMBA_REGIONS:
        data["notice"] = {"code": "pemba_parent_dispute", "sourceUrl": PEMBA_REFERENCE}
    return answer(data)


@require_safe
def v2_wards(request, region, district):
    _, _, _, regions, _, districts, wards, meta = catalog()
    if (region, district) in WITHHELD:
        return answer({"error": "disputed_parent", "sourceUrl": PEMBA_REFERENCE}, 409)
    entry = districts.get((region, district))
    if not entry:
        return not_found()
    names = sorted(wards[norm(entry["name"])], key=norm) if entry["wardsStatus"] == "available" else []
    return answer({"version": meta["version"], "region": {"id": region, "name": regions[region]}, "district": entry, "status": entry["wardsStatus"], "wards": names})


@require_safe
def metadata(request):
    return answer(catalog()[-1])
