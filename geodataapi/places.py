"""Names-only query index. Input releases are reviewed offline, never fetched at request time."""
import base64
import hashlib
import json
import re
from collections import defaultdict
from datetime import date
from functools import lru_cache
from pathlib import Path

from .catalog import PEMBA_REFERENCE, PEMBA_REGIONS, catalog, ident, norm

KINDS = frozenset({"region", "district", "council", "ward", "ward_shehia", "wadi", "shehia", "mtaa", "village"})
PLACE_ID = re.compile(r"^[a-zA-Z0-9.:-]{1,110}$")
DEFAULT_SOURCE = "tanzania"
DATA_RELEASES = Path(__file__).parent / "data" / "releases.json"
ZANZIBAR = tuple(f"{prefix}-" for prefix in ("pemba", "unguja"))
LEVEL_GROUPS = {"locality": {"mtaa", "village"}, "ward-area": {"ward", "ward_shehia", "shehia"}}
ALLOWED_PARENT = {
    "district": {"region"}, "council": {"district"}, "ward": {"district", "council"},
    "ward_shehia": {"district"}, "wadi": {"district"}, "shehia": {"district", "wadi"},
    "mtaa": {"ward"}, "village": {"ward"},
}
OFFICIAL_REFERENCES = [
    {"name": "NBS / OCGS · Administrative reports", "url": "https://www.nbs.go.tz/statistics/subtopic/administrative-reports"},
    {"name": "TAMISEMI · Mainland administrative counts", "url": "https://tamisemi.go.tz/region-history"},
    {"name": "NaPA · National Physical Addressing", "url": "https://napa.mawasiliano.go.tz/"},
    {"name": "TCRA · Official postcodes", "url": "https://www.tcra.go.tz/services/postcodes"},
    {"name": "Zanzibar · Majimbo, wadi na shehia (2025)", "url": "https://www.arkuusmz.go.tz/storage/uploads/document_files/MAJIMBO%20WADI%20NA%20SHEHIA%202025-1_1760958402.pdf"},
    {"name": "NBS · 2022 Census geographic dataset", "url": "https://microdata.nbs.go.tz/index.php/catalog/49"},
]


def legacy_data():
    _, _, _, regions, district_lists, _, wards, legacy = catalog()
    rows = []
    for region_id, name in regions.items():
        zone = "zanzibar" if region_id.startswith(ZANZIBAR) else "mainland"
        parent = "r:" + region_id
        notice = "pemba_parent_dispute" if region_id in PEMBA_REGIONS else None
        rows.append({"id": parent, "name": name, "type": "region", "parentId": None,
                     "coverage": notice or "mapped", "zone": zone})
        for district in district_lists.get(region_id, []):
            district_id = "d:" + region_id + ":" + district["id"]
            status = district["wardsStatus"]
            rows.append({"id": district_id, "name": district["name"], "type": "district", "parentId": parent,
                         "coverage": status, "zone": zone})
            if status == "available":
                kind = "ward_shehia" if zone == "zanzibar" else "ward"
                for place in wards[norm(district["name"])]:
                    # Scope by the exact district and label, never by names alone.
                    suffix = hashlib.sha256(place.encode("utf-8")).hexdigest()[:12]
                    rows.append({"id": "w:" + region_id + ":" + district["id"] + ":" + suffix,
                                 "name": place, "type": kind, "parentId": district_id, "coverage": "not_published", "zone": zone})
    return {
        "id": "legacy", "title": {"sw": "Tanzania", "en": "Tanzania"},
        "version": legacy["version"], "published": legacy["sourceRepositoryDate"], "effectiveDate": None,
        "license": None, "sourceUrl": legacy["sourceUrl"], "status": "historical",
        "coverage": {"mainland": "partial", "zanzibar": "partial",
                     "levels": ["region", "district", "ward", "ward_shehia"]},
        "notices": [{"code": "pemba_parent_dispute", "regionIds": ["r:pemba-kaskazini", "r:pemba-kusini"], "sourceUrl": PEMBA_REFERENCE}],
    }, rows


def national_data(zanzibar):
    """A single browse tree. Council membership qualifies a ward, not a district."""
    tree = json.loads(DATA_RELEASES.with_name("mainland-phc.json").read_text(encoding="utf-8"))
    rows = list(zanzibar.items.values())

    def add(key, name, kind, parent=None, **fields):
        rows.append({"id": key, "name": name, "type": kind, "parentId": parent,
                     "coverage": "not_published" if kind == "ward" else "mapped",
                     "zone": "mainland", **fields})

    for region, districts in tree.items():
        region_key = ident(region)
        add("r:" + region_key, region, "region")
        for district, councils in districts.items():
            key = region_key + ":" + ident(district)
            add("d:" + key, district, "district", "r:" + region_key)
            for council, wards in councils.items():
                for ward in wards:
                    # Repeated names within a district can refer to different councils.
                    suffix = hashlib.sha256((council + ":" + ward).encode()).hexdigest()[:12]
                    add("w:" + key + ":" + suffix, ward, "ward", "d:" + key, councilName=council)

    counts = defaultdict(int)
    for row in rows:
        counts[row["type"]] += 1
    return {
        "id": DEFAULT_SOURCE, "title": {"sw": "Tanzania", "en": "Tanzania"},
        "version": "tz-phc2022-znz2025-r1", "status": "combined",
        "published": None, "effectiveDate": None,
        "sourceUrl": "https://www.nbs.go.tz/statistics/topic/gis",
        "corroborationUrl": zanzibar.source["sourceUrl"],
        "references": {"mainland": "Tanzania National Bureau of Statistics, 2022 Population and Housing Census, Tanzania Wards",
                       "zanzibar": zanzibar.source["id"]},
        "license": None, "counts": dict(counts),
        "coverage": {"mainland": "census-2022", "zanzibar": zanzibar.source["coverage"]["zanzibar"],
                     "levels": sorted(counts)},
    }, rows


class Index:
    def __init__(self, source, places):
        self.source = source
        self.items = {}
        self.children = defaultdict(list)
        self.search = {}
        for p in places:
            if (not PLACE_ID.fullmatch(p["id"]) or p["id"] in self.items or p["type"] not in KINDS or
                    not isinstance(p["name"], str) or not p["name"].strip() or len(p["name"]) > 150 or
                    p["zone"] not in {"mainland", "zanzibar"}):
                raise ValueError("Invalid place record or duplicate ID")
            self.items[p["id"]] = p
            self.children[p["parentId"]].append(p)
            self.search[p["id"]] = norm(" ".join((p["name"], p["id"], p.get("constituency", ""))))
        for place in self.items.values():
            if place["parentId"] is None and place["type"] != "region":
                raise ValueError("Only region records may be top-level")
            parents = self.breadcrumb(place["parentId"])
            if parents and (place["zone"] != parents[-1]["zone"] or
                            parents[-1]["type"] not in ALLOWED_PARENT.get(place["type"], set())):
                raise ValueError("Invalid release hierarchy")
        self.ordered = sorted(self.items.values(), key=self.sort)
        for group in self.children.values():
            group.sort(key=self.sort)

    def sort(self, place):
        group = place["zone"] if self.source["id"] == DEFAULT_SOURCE else ""
        return group, norm(place["name"]), place["id"]

    def breadcrumb(self, place_id):
        chain, seen = [], set()
        while place_id:
            if place_id in seen or place_id not in self.items or len(chain) >= 6:
                raise ValueError("Invalid parent chain")
            seen.add(place_id)
            place = self.items[place_id]
            chain.append(place)
            place_id = place["parentId"]
        return list(reversed(chain))

    def view(self, item):
        parent = self.items.get(item["parentId"])
        return {**item, "parentName": parent["name"] if parent else None,
                "hasChildren": bool(self.children.get(item["id"]))}

    def notice(self, parent_id):
        if not parent_id:
            return None
        for notice in self.source.get("notices", []):
            if parent_id in notice["regionIds"]:
                return {"code": notice["code"], "sourceUrl": notice["sourceUrl"]}
        return None


@lru_cache(maxsize=1)
def indexes():
    source, records = legacy_data()
    result = {source["id"]: Index(source, records)}
    if DATA_RELEASES.exists():
        for item in json.loads(DATA_RELEASES.read_text(encoding="utf-8")):
            meta = item["source"]
            if (not re.fullmatch(r"[a-z0-9-]{2,45}", meta["id"]) or meta["id"] in result or
                    not meta.get("license") or not meta.get("published") or not meta.get("sourceUrl", "").startswith("https://")):
                raise ValueError("New releases require explicit provenance, coverage and reuse terms")
            date.fromisoformat(meta["published"])
            if meta.get("effectiveDate"):
                date.fromisoformat(meta["effectiveDate"])
            if not set(meta["coverage"]["levels"]) <= KINDS:
                raise ValueError("Unknown release coverage level")
            result[meta["id"]] = Index(meta, item["rows"])
    meta, rows = national_data(result["zanzibar-election-2025"])
    result[DEFAULT_SOURCE] = Index(meta, rows)
    return result


def cursor_key(index, parent, kind, query, limit, zone):
    fields = [index.source["id"], index.source["version"], parent, kind, query, limit]
    if zone:
        fields.append(zone)
    return hashlib.sha256(json.dumps(fields, ensure_ascii=False).encode()).hexdigest()[:20]


def cursor(offset, key):
    return base64.urlsafe_b64encode(f"{key}:{offset}".encode()).decode().rstrip("=")


def offset_from(value, key):
    if not value:
        return 0
    if not re.fullmatch(r"[A-Za-z0-9_-]{8,64}", value):
        raise ValueError("invalid_cursor")
    try:
        fields = base64.urlsafe_b64decode(value + "=" * (-len(value) % 4)).decode("ascii").split(":")
    except (ValueError, UnicodeError):
        raise ValueError("invalid_cursor") from None
    if len(fields) != 2 or fields[0] != key or not re.fullmatch(r"\d{1,8}", fields[1]):
        raise ValueError("invalid_cursor")
    return int(fields[1])


def places(index, parent, kind, query, size, page, zone=""):
    if zone not in ("", "mainland", "zanzibar") or (zone and parent and index.items[parent]["zone"] != zone):
        raise ValueError("invalid_zone")
    if kind not in KINDS and kind not in LEVEL_GROUPS and kind:
        raise ValueError("unknown_level")
    wanted = LEVEL_GROUPS.get(kind, {kind})
    needle = norm(query)
    key = cursor_key(index, parent, kind, needle, size, zone)
    offset = offset_from(page, key)
    source = index.source
    notice = index.notice(parent)
    if parent:
        items = index.children.get(parent, [])
    elif kind or needle:
        items = index.ordered
    else:
        items = index.children[None]
    if kind or needle:
        items = [item for item in items if (not kind or item["type"] in wanted) and
                 (not needle or needle in index.search[item["id"]])]
    if zone:
        items = [p for p in items if p["zone"] == zone]
    if offset and offset >= len(items):
        raise ValueError("invalid_cursor")
    rows = [index.view(item) for item in items[offset:offset + size]]
    coverage = "not_published" if kind and not wanted.intersection(source["coverage"]["levels"]) else (
        index.items[parent]["coverage"] if parent and not rows and not needle and not kind else None)
    return {"source": source["id"], "version": source["version"], "places": rows,
            "path": [index.view(item) for item in index.breadcrumb(parent)], "total": len(items), "offset": offset,
            "limit": size, "previous": cursor(max(0, offset - size), key) if offset else None,
            "next": cursor(offset + size, key) if offset + size < len(items) else None,
            "notice": notice, "coverage": coverage}
