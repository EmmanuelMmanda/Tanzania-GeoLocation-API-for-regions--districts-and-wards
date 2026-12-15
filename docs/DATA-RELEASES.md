# Updating place data

A data update is a new release, not an edit to records that integrations may have stored. The active query uses the latest reviewed source identifier. Archived names are available only when a caller selects an archive or explicitly requests the original v1/v2 API.

## Zanzibar election 2025

The [9 July 2025 notice, No. 7366, Notice 71](https://archive.gazettes.africa/archive/tz-znz/2025/tz-znz-government-gazette-dated-2025-07-09-no-7366.pdf#page=2) is the basis; the [Zanzibar government chart](https://www.arkuusmz.go.tz/storage/uploads/document_files/MAJIMBO%20WADI%20NA%20SHEHIA%202025-1_1760958402.pdf) independently corroborates the names. The extract covers Gazette pages 926–936 (PDF pages 2–12). It preserves electoral wadi, with constituency as an electoral cross-reference. It is not a legal claim about current nationwide boundaries or subsequent changes.

A second reviewer checked the spellings and reconciled each district subtotal: five regions, eleven districts, 110 electoral wadi, 50 constituencies and 388 shehia. Only place-name and relationship facts are in the repository. The [Zanzibar Copyright Act, section 5](https://www.wipo.int/wipolex/en/legislation/details/11121) is the basis for excluding protected material from the extract; no official chart, document layout, postcode or geometry is redistributed.

To rebuild this issue, start with a verified JSON object containing a `rows` array. Each element has `region`, `district`, `constituency`, `wadi`, `shehia`, and integer `pdfPage`. Feed only requests for the same dated notice to its importer:

```sh
python tools/import_zanzibar_notice_71.py notice-71-facts.json geodataapi/data/releases.json
python manage.py check
python manage.py test
```

The current normalized rows and source metadata are committed in `geodataapi/data/releases.json`, so builds never depend on a PDF site or network fetch.

## Releasing a newer source

1. Verify the actual effective and publication dates, publisher, reuse terms, covered areas and administrative types. A postal list, election roll, old census, or current aggregate of administrative counts is not interchangeable with the current source for voter units or a row-level administrative register.
2. Document exclusions and parent semantics. Normalize identifiers from the source keys, not name similarity. Compare additions, changes and retirements against the previous compatible source. Keep unresolved names out of the new source, and state why in its coverage.
3. Add the new source metadata and independently checked records to the manifest with another stable source ID. Keep release-specific data separate; do not combine electoral wadi with civic kata under one identifier. Before changing the active source, update both the browser and server default, check date and scope display, and run source-isolation tests. An absent active source must not trigger historical fallback.
4. Verify the exact preview: representative paths, duplicate labels, API and browser pagination, source attribution, legacy contract, and mobile desktop parity. Release on the existing deployment. Keep the preceding deployment available for rollback.

## Mainland coverage

The [NBS geo-catalog](https://microdata.nbs.go.tz/index.php/catalog/49) identifies public census geography through ADM3 and an application process for lower levels. The [TAMISEMI counts](https://tamisemi.go.tz/region-history) help validate a future extract but do not provide place names, identifiers or an effective date. Obtain a current official export or explicit authorized terms for a named dataset with identifiable parents before publishing verified Mainland villages or mitaa. Do not substitute NaPA place descriptions or postcode localities for these administrative types.
