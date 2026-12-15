"""Versioned read-only indexes; no inferred administrative relationships."""
import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

DATA = Path(__file__).parent / "Countries" / "Tanzania"
SOURCE = "https://github.com/EmmanuelMmanda/Tanzania-GeoLocation-API-for-regions--districts-and-wards/tree/14ee8bef2781101ff3c5f42a95a0959f4c8081fe/geodataapi/Countries/Tanzania"
REFERENCE = "https://www.nbs.go.tz/statistics/subtopic/administrative-reports"
PEMBA_REFERENCE = "https://www.nbs.go.tz/uploads/statistics/documents/en-1778320754-54.%20Kaskazini%20Pemba%20Region%20Basic%20Demographic%20and%20Socio-Economic%20Profile.pdf#page=62"
PEMBA_REGIONS = {"pemba-kaskazini", "pemba-kusini"}
WITHHELD = {("pemba-kusini", "wete-district"), ("pemba-kusini", "micheweni-district")}


def norm(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())


def ident(value):
    return re.sub("[^a-z0-9]+", "-", norm(value)).strip("-")


@lru_cache(maxsize=1)
def catalog():
    blobs = [(DATA / f"{stem}.json").read_bytes() for stem in ("Regions", "Districts", "Wards")]
    regions, districts, wards = tuple(tuple(feature["properties"] for feature in json.loads(blob)["features"]) for blob in blobs)
    region_ids = {ident(row["region"]): row["region"] for row in regions}
    if len(region_ids) != len(regions) or "" in region_ids:
        raise ValueError("Unexpected region identifier collision")
    district_keys = Counter(norm(row["District"]) for row in districts)
    district_regions = defaultdict(list)
    ward_districts = defaultdict(list)
    for row in wards:
        ward_districts[norm(row["District"])].append(row["Ward"])
    district_lookup = {}
    for row in districts:
        name = row["District"]
        region = ident(row["region"].removesuffix(" Region"))
        key = norm(name)
        identifier = ident(name)
        if not identifier or region not in region_ids:
            raise ValueError("Unexpected district identifier or region")
        if (region, identifier) in WITHHELD:
            continue
        if (region, identifier) in district_lookup:
            if norm(district_lookup[(region, identifier)]["name"]) != key:
                raise ValueError("Unexpected district identifier collision")
            continue
        status = "ambiguous" if district_keys[key] != 1 else ("available" if key in ward_districts else "missing")
        district = {
            "id": identifier,
            "name": name,
            "wardsStatus": status,
            "wardsCount": len(ward_districts[key]) if status == "available" else 0,
        }
        district_regions[region].append(district)
        district_lookup[(region, identifier)] = district
    metadata = {
        "version": "legacy-2023-04-" + hashlib.sha256(b"".join(blobs)).hexdigest()[:12] + "-links2",
        "sourceUrl": SOURCE,
        "sourceRepositoryDate": "2023-04-07",
        "surveyDate": None,
        "referenceUrl": REFERENCE,
        "referenceDate": "2022-12-17",
        "official": False,
        "notices": [{"code": "pemba_parent_dispute", "regionIds": sorted(PEMBA_REGIONS), "sourceUrl": PEMBA_REFERENCE}],
        "counts": {
            "regionRows": len(regions),
            "districtRows": len(districts),
            "wardRows": len(wards),
            "exactLinkedWardRows": sum(d["wardsCount"] for d in district_lookup.values()),
            "districtsWithoutLinkedWards": sum(d["wardsStatus"] == "missing" for d in district_lookup.values()),
            "withheldDistrictLinks": len(WITHHELD),
            "ambiguousDistrictLabels": sum(d["wardsStatus"] == "ambiguous" for d in district_lookup.values()),
        },
    }
    return regions, districts, wards, region_ids, district_regions, district_lookup, ward_districts, metadata
