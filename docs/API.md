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

## Run locally and verify

    python -m venv .venv
    python -m pip install -r requirements.txt
    python manage.py check
    python manage.py test
    python manage.py runserver 127.0.0.1:8000

Use Python 3.12 and activate your virtual environment before installing. Visit /explore/. Verify both languages, an Arusha City ward, an unavailable ward relationship and endpoint copying. Test a shared URL on a clean tab and slower data on mobile. Keep public HTML short and place raw data/developer controls one level deeper.

## Release process

Preserve the raw snapshot and compatibility checks when changing application behavior. Do not replace the data until its collection date, coverage, source, reuse permission and differences are reviewed. Add explicit mappings backed by evidence rather than deriving them from similar names. Preview on the existing project, verify the browser and legacy clients, then promote the verified deployment. Preserve the preceding deployment as a rollback target.

No database is needed at runtime. Django serves versioned read-only indexes; the legacy tracked development database and admin route are not shipped in the app. The public project does not need private platform settings to run.
