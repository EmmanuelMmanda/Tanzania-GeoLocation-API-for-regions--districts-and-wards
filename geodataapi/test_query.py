from django.test import SimpleTestCase
from .places import Index, indexes


class QueryAPI(SimpleTestCase):
    api = "/api/v3/places/"

    def get(self, **query):
        return self.client.get(self.api, {"source": "legacy", **query})

    def test_default_root_cursors_and_limits(self):
        a = self.get(limit=10).json()
        self.assertEqual(a["total"], 31)
        self.assertTrue(all(p["type"] == "region" and p["parentId"] is None for p in a["places"]))
        b = self.get(limit=10, cursor=a["next"]).json()
        self.assertEqual(b["offset"], 10)
        self.assertEqual(len(b["places"]), 10)
        self.assertFalse({p["id"] for p in a["places"]}.intersection(p["id"] for p in b["places"]))
        c = self.get(limit=10, cursor=b["previous"]).json()
        self.assertEqual(a["places"], c["places"])
        self.assertEqual(self.get(limit=25, cursor=a["next"]).status_code, 400)
        self.assertEqual(self.get(limit=101).json(), {"error": "invalid_limit"})
        self.assertEqual(self.get(cursor="bad").status_code, 400)

    def test_scope_direct_search_detail_and_notice(self):
        a = self.get(parent="d:arusha:arusha-city", type="ward-area", q="  BaRaa ").json()
        self.assertEqual([p["name"] for p in a["path"]], ["Arusha", "Arusha City"])
        self.assertEqual([p["name"] for p in a["places"]], ["Baraa"])
        leaf = a["places"][0]
        b = self.client.get(self.api + leaf["id"] + "/", {"source": "legacy"}).json()
        self.assertEqual(b["place"], leaf)
        self.assertEqual(self.get(parent="d:dodoma:arusha-city").status_code, 404)
        p = self.get(parent="r:pemba-kusini").json()
        self.assertEqual(p["notice"]["code"], "pemba_parent_dispute")
        self.assertEqual({v["name"] for v in p["places"]}, {"Chake Chake District", "Mkoani District"})

    def test_missing_is_different_from_an_unpublished_level(self):
        actual = self.get(parent="d:dar-es-salaam:ubungo-municipal").json()
        self.assertEqual(actual["coverage"], "missing")
        for level in ("village", "mtaa", "locality", "shehia"):
            reply = self.get(type=level).json()
            self.assertEqual((reply["total"], reply["coverage"]), (0, "not_published"))
        self.assertEqual(self.get(type="ward-area", q="no_such_place").json()["coverage"], None)

    def test_sources_are_explicit_and_not_machine_imports(self):
        result = self.client.get("/api/v3/sources/").json()
        self.assertEqual(result["defaultSource"], "tanzania")
        current = next(s for s in result["sources"] if s["id"] == "legacy")
        self.assertEqual(current["id"], "legacy")
        self.assertEqual(current["status"], "historical")
        self.assertIsNone(current["effectiveDate"])
        self.assertTrue(any(ref["url"] == "https://napa.mawasiliano.go.tz/" for ref in result["referenceLinks"]))
        self.assertEqual(self.get(source="2026").status_code, 404)
        unqualified = self.client.get(self.api).json()
        self.assertEqual((unqualified["source"], unqualified["total"]), ("tanzania", 31))
        self.assertEqual([p["zone"] for p in unqualified["places"]], ["mainland"]*26 + ["zanzibar"]*5)
        self.assertEqual(self.client.get(self.api, {"zone": "zanzibar"}).json()["total"], 5)
        self.assertEqual(self.client.get(self.api, {"zone": "mainland"}).json()["total"], 26)
        self.assertEqual(self.client.get(self.api, {"zone": "other"}).status_code, 400)
        page = self.client.get(self.api, {"limit": 2}).json()
        self.assertEqual(self.client.get(self.api, {"limit": 2, "zone": "mainland", "cursor": page["next"]}).status_code, 400)

    def test_national_hierarchy(self):
        def query(**args):
            return self.client.get(self.api, args).json()
        self.assertEqual(indexes()["tanzania"].source["counts"],
                         {"region": 31, "district": 150, "ward": 3956, "wadi": 110, "shehia": 388})
        dar = query(parent="r:dar-es-salaam")
        self.assertEqual({p["name"]: query(parent=p["id"])["total"] for p in dar["places"]},
                         {"Kinondoni": 20, "Ilala": 36, "Temeke": 23, "Kigamboni": 9, "Ubungo": 14})
        self.assertEqual(query(parent="d:dar-es-salaam:kinondoni", q="Kunduchi")["total"], 1)
        self.assertEqual(query(parent="d:dar-es-salaam:kinondoni", q="Ubungo")["total"], 0)
        self.assertEqual(query(parent="d:arusha:arusha", q="Baraa")["total"], 1)
        self.assertEqual(query(parent="d:mbeya:mbeya", q="Tembela")["total"], 2)
        self.assertEqual(self.client.get(self.api, {"parent": "r:arusha", "zone": "zanzibar"}).status_code, 400)
        island = query(q="Kilimahewa Bondeni", zone="zanzibar")["places"][0]
        self.assertEqual([p["type"] for p in query(parent=island["parentId"])["path"]], ["region", "district", "wadi"])

    def test_queries_are_bounded_accepted_gets_only_and_exact_filter_cursor_scoping(self):
        self.assertEqual(self.get(q="q"*81).status_code, 400)
        self.assertEqual(self.get(type="district").json()["total"], 173)
        self.assertEqual(self.get(type="invalid").status_code, 400)
        self.assertEqual(self.client.get(self.api + "?q=a&q=b").status_code, 400)
        self.assertEqual(self.client.post(self.api).status_code, 405)
        a = self.get(type="ward-area", limit=2).json()
        self.assertEqual(a["total"], 2847)
        self.assertEqual(self.get(type="ward-area", limit=2, q="arusha", cursor=a["next"]).status_code, 400)
        self.assertEqual(self.get(type="ward-area", limit=2, cursor=a["next"]).headers["Access-Control-Allow-Origin"], "*")

    def test_import_validation_blocks_unresolved_and_cross_zone_parents(self):
        live = indexes()["legacy"]
        region = live.items["r:arusha"]
        original = live.items["d:arusha:arusha-city"]
        with self.assertRaises(ValueError):
            Index(live.source, [region, {**original, "parentId": "r:wrong"}])
        with self.assertRaises(ValueError):
            Index(live.source, [region, {**original, "zone": "zanzibar"}])
        with self.assertRaises(ValueError):
            Index(live.source, [region, original, original])

    def test_zanzibar_2025_is_separate_and_its_notice_totals_reconcile(self):
        result = self.client.get("/api/v3/sources/").json()["sources"]
        source = next(item for item in result if item["id"] == "zanzibar-election-2025")
        self.assertEqual(source["status"], "electoral")
        self.assertEqual(source["published"], "2025-07-09")
        self.assertIsNone(source["effectiveDate"])
        self.assertEqual(source["coverage"]["mainland"], "not_published")
        for kind, expected in {"region": 5, "district": 11, "wadi": 110, "shehia": 388}.items():
            self.assertEqual(self.get(source=source["id"], type=kind).json()["total"], expected)
        self.assertEqual(self.get(source=source["id"], type="village").json()["coverage"], "not_published")
        self.assertEqual(self.get(type="shehia").json()["coverage"], "not_published")

    def test_zanzibar_shehia_trace_has_gazette_page_and_scoped_wadi(self):
        source = "zanzibar-election-2025"
        a = self.get(source=source, type="shehia", q="Kilimahewa Bondeni").json()
        self.assertEqual(a["total"], 1)
        row = a["places"][0]
        self.assertGreater(row["sourcePage"], 1)
        self.assertEqual(row["parentName"], "Kilimahewa")
        detail = self.client.get(self.api + row["id"] + "/", {"source": source}).json()
        path = detail["path"]
        self.assertEqual([p["type"] for p in path], ["region", "district", "wadi", "shehia"])
        self.assertEqual(path[-2]["constituency"].casefold(), "amani")
        self.assertEqual(self.get(source=source, parent=path[-2]["id"], type="shehia").json()["total"], 2)
        self.assertEqual(self.client.get(self.api + row["id"] + "/", {"source": "legacy"}).status_code, 404)
        self.assertEqual(self.client.get(self.api + row["id"] + "/").status_code, 200)
        self.assertEqual(self.get(source=source, parent="d:arusha:arusha-city").status_code, 404)
