"""Normalize independently transcribed 2025 Gazette Notice 71 facts, never OCR at runtime."""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

SOURCE = {
    "id": "zanzibar-election-2025",
    "title": {"sw": "Zanzibar · Uchaguzi 2025", "en": "Zanzibar · Election 2025"},
    "version": "zanzibar-2025-07-09-notice-71-r1",
    "published": "2025-07-09",
    "effectiveDate": None,
    "status": "electoral",
    "validatedDate": "2026-12-15",
    "datasetScope": "2025 election only",
    "corroborationUrl": "https://www.arkuusmz.go.tz/storage/uploads/document_files/MAJIMBO%20WADI%20NA%20SHEHIA%202025-1_1760958402.pdf",
    "sourceUrl": "https://archive.gazettes.africa/archive/tz-znz/2025/tz-znz-government-gazette-dated-2025-07-09-no-7366.pdf#page=2",
    "rightsUrl": "https://www.wipo.int/wipolex/en/legislation/details/11121",
    "license": "Factual names and relationships only; Zanzibar Copyright Act §5",
    "coverage": {"mainland": "not_published", "zanzibar": "electoral-2025-notice-71",
                 "levels": ["region", "district", "wadi", "shehia"]},
}
COUNTS = {"region": 5, "district": 11, "wadi": 110, "shehia": 388}


def record_id(kind, *parts):
    key = json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "znz25:" + kind + ":" + hashlib.sha256(key).hexdigest()[:16]


def generate(facts):
    places, constituencies, district_children = {}, set(), set()

    def add(kind, name, path, parent=None, **fields):
        place_id = record_id(kind, *path)
        if place_id not in places:
            places[place_id] = {"id": place_id, "name": name, "type": kind, "parentId": parent,
                                "coverage": "not_published" if kind == "shehia" else "mapped",
                                "zone": "zanzibar", **fields}
        return place_id

    for fact in facts:
        region, district, constituency, wadi, shehia = (
            fact[k].strip() for k in ("region", "district", "constituency", "wadi", "shehia")
        )
        sheet = fact["pdfPage"]
        if (not all((region, district, constituency, wadi, shehia)) or
                not isinstance(sheet, int) or not 2 <= sheet <= 12 or
                (region, district, shehia.casefold()) in district_children):
            raise ValueError("Invalid or duplicated gazette fact")
        district_children.add((region, district, shehia.casefold()))
        constituencies.add((region, district, constituency))
        parent = add("region", region, [region])
        parent = add("district", district, [region, district], parent)
        parent = add("wadi", wadi, [region, district, constituency, wadi], parent, constituency=constituency)
        add("shehia", shehia, [region, district, constituency, wadi, shehia], parent,
            constituency=constituency, sourcePage=sheet)

    counts = dict(Counter(place["type"] for place in places.values()))
    if counts != COUNTS or len(constituencies) != 50:
        raise ValueError(f"Notice 71 counts do not reconcile: {counts}, {len(constituencies)} constituencies")
    return [{"source": {**SOURCE, "counts": COUNTS, "listedConstituencies": len(constituencies)},
             "rows": sorted(places.values(), key=lambda p: p["id"])}]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("verified_facts", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    source = json.loads(args.verified_facts.read_text(encoding="utf-8"))
    facts = source["rows"] if isinstance(source, dict) else source
    release = generate(facts)[0]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as output:
        output.write('[{"source":' + json.dumps(release["source"], ensure_ascii=False, separators=(",", ":")) + ',"rows":[\n')
        output.write(",\n".join(json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in release["rows"]))
        output.write("\n]}]\n")


if __name__ == "__main__":
    main()
