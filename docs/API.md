# API and maintenance

The public API is read-only. No API key or signup is required. JSON responses permit simple cross-origin reads without credentials.

| Path | Result |
| --- | --- |
| GET /api/v2/regions/ | Region IDs and display names |
| GET /api/v2/regions/{region}/districts/ | Districts in the selected region, including ward coverage status |
| GET /api/v2/regions/{region}/districts/{district}/wards/ | Ward names in the selected region and district, with status |
| GET /api/v2/metadata/ | Data version, exact source commit, provenance and counts |

Use IDs returned by the feed. They identify labels in this recorded snapshot, not official identifiers. Unknown v2 parents return 404 with a JSON error. A valid district with insufficient evidence returns an empty list with status "missing" or "ambiguous." Do not treat either as a district known to have no wards. The version identifies both the underlying snapshot and the linking policy; clients can record it with selections. Labels in the source's Ward field are not asserted to be a current official shehia classification.

The historical files place Wete and Micheweni under Pemba Kusini. The [joint NBS/OCGS profile, p. 62](https://www.nbs.go.tz/uploads/statistics/documents/en-1778320754-54.%20Kaskazini%20Pemba%20Region%20Basic%20Demographic%20and%20Socio-Economic%20Profile.pdf#page=62) places both councils in Kaskazini Pemba. V2 withholds those two historical parent relationships and reports the discrepancy for both regions. It does not reassign the ward rows; a direct request for the disputed parent route returns 409 with the source. The five v1 payloads are unaffected.

The five legacy v1 routes and their ordered response arrays are retained, including their existing substring/name matching behavior. The root preserves its legacy JSON response when HTML is not preferred, while /explore/ always renders the explorer. V1 is for existing consumers; use v2 for explicit parent scope and data quality states.

## V3 query API

| Path | Result |
| --- | --- |
| GET /api/v3/sources/ | Available data releases, dates, reuse terms, coverage and separate official references |
| GET /api/v3/places/ | Query page with scoped records, breadcrumbs and cursors |
| GET /api/v3/places/{id}/ | One record with parents and any coverage notice |

Examples: [verified Zanzibar regions](https://tzgeodata.vercel.app/api/v3/places/), [archive search for Baraa](https://tzgeodata.vercel.app/api/v3/places/?source=legacy&q=Baraa), or [archive districts of Dar es Salaam](https://tzgeodata.vercel.app/api/v3/places/?source=legacy&parent=r%3Adar-es-salaam). Default v3 queries use the latest verified published list. Only explicit `source=legacy` queries return archive rows; there is no fallback. Use source and parent IDs returned by the API. Use q for names or IDs (up to 80 characters). Type accepts region, district, council, ward, wadi (electoral), shehia, ward-area (ward/shehia grouping), village, mtaa or locality (village/mtaa grouping). Parent lists direct children only. An unscoped typed or named query searches the selected release; no parameters starts at its regions.

Limit defaults to 25 and is bounded to 100. Use next/previous cursor values alongside the exact same filters, limit and source. A cursor expires when the data version or query changes. An unpublished level is distinct from a registered level with no matching place; inspect coverage in the response. A place ID identifies the selected release, not a verified current statutory identifier.

[Zanzibar · Election 2025](https://tzgeodata.vercel.app/explore/?source=zanzibar-election-2025) is separate from the historical project records. The [9 July 2025 Gazette, No. 7366, Notice 71](https://archive.gazettes.africa/archive/tz-znz/2025/tz-znz-government-gazette-dated-2025-07-09-no-7366.pdf#page=2) lists 388 shehia, 110 electoral wadi, 50 constituencies, 11 districts and 5 regions. Query `?source=zanzibar-election-2025&type=shehia&q=Kilimahewa`. Drill from region to district to wadi to shehia. The constituency is a cross-reference, not another administrative tier. Shehia records specify a PDF page (`sourcePage`); only facts were imported, not source artwork, document or boundary data. IDs belong to Geo-Data, not the publisher. This source is not a 2026 administrative registry.

The explicit v3 archive (`source=legacy`) is a names-only view of the already-published project snapshot. It does not pretend to supply verified current villages, mitaa or every Zanzibar shehia. General reference links to NBS, TCRA and NaPA are not data imports. The official NBS 2022 geography catalogue provides public data through level ADM3; its lower levels require a formal request. For a future data release, require the official or correctly licensed machine-readable input, its actual coverage/effective date, reuse terms, explicit parent identifiers, an independently reviewed delta, and stable IDs. The import index fails on broken parent chains or duplicate IDs. Do not join sources by similar names.

## Run locally and verify

    python -m venv .venv
    python -m pip install -r requirements.txt
    python manage.py check
    python manage.py test
    python manage.py runserver 127.0.0.1:8000

Use Python 3.12 and activate your virtual environment before installing. Visit /explore/. Verify both languages, an Arusha City ward, an unavailable ward relationship and endpoint copying. Test a shared URL on a clean tab and slower data on mobile. The compact console makes the table and API visible together; provenance and downloads are the secondary surface.

## Release process

Preserve the raw snapshot and compatibility checks when changing application behavior. Do not replace the data until its collection date, coverage, source, reuse permission and differences are reviewed. Follow the [data release procedure](DATA-RELEASES.md). Add explicit mappings backed by evidence rather than deriving them from similar names. Preview on the existing project, verify the browser and legacy clients, then promote the verified deployment. Preserve the preceding deployment as a rollback target.

No database is needed at runtime. Django serves versioned read-only indexes; the legacy tracked development database and admin route are not shipped in the app. The public project does not need private platform settings to run.
