# Tanzania Geo-Data

[**Tafuta eneo**](https://tzgeodata.vercel.app/explore/) · [Vyanzo vya data](https://tzgeodata.vercel.app/api/v3/sources/) · [Kata za Kinondoni](https://tzgeodata.vercel.app/explore/?parent=d:dar-es-salaam:kinondoni)

Chagua mkoa kati ya mikoa 31 ya Tanzania, kisha chagua wilaya. Tafuta kata, wadi au shehia kwa jina, nakili ombi la API au pakua kichagua eneo kwa fomu yako.

**English:** Find a region, district or ward, then share the location or reuse the picker. Use the language switch in the explorer. It can help standardize sign-up forms, define service areas, and group reports by place without maintaining separate lists.

## Data coverage

- **Tanzania Bara:** 26 regions, 139 districts and 3,956 wards, with council names from the [National Bureau of Statistics, 2022 Population and Housing Census](https://www.nbs.go.tz/statistics/topic/gis).
- **Zanzibar:** 5 regions, 11 districts, 110 electoral wadi and 388 shehia from [Notice 71, 9 July 2025](https://archive.gazettes.africa/archive/tz-znz/2025/tz-znz-government-gazette-dated-2025-07-09-no-7366.pdf#page=2).
- These are names and relationships, not boundaries or official codes. Mainland villages and mitaa are not included.

## For developers

Use the **API** panel to see JSON for the selected query and copy its URL or cURL command. Open **Vyanzo / Sources** to download the HTML picker for forms using v3.

The existing name-based v1 routes are unchanged. The parent-scoped v2 API remains available. Use the [v3 query API](https://tzgeodata.vercel.app/api/v3/places/) for filtering, pagination and source identifiers. Read the [API and maintenance guide](docs/API.md) for stable paths, hierarchy, validation, and release checks.
