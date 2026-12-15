# Tanzania Geo-Data

[**Tafuta eneo**](https://tzgeodata.vercel.app/explore/) · [Vyanzo vya data](https://tzgeodata.vercel.app/api/v3/sources/) · [Shehia za Zanzibar (2025)](https://tzgeodata.vercel.app/explore/?source=zanzibar-election-2025)

Chuja jedwali la maeneo kwa jina au ngazi. Fungua eneo mama, nakili ombi la API, au pakua kichagua eneo kwa fomu yako.

**English:** Find a region, district or ward, then share the location or reuse the picker. Use the language switch in the explorer. It can help standardize sign-up forms, define service areas, and group reports by place without maintaining separate lists.

## Data coverage

- **Tanzania:** The legacy project snapshot was published on 7 April 2023. The collection date is unverified, and Mainland village and mtaa coverage is not supplied. Unverified parent links are withheld.
- **Zanzibar:** A separate [July 2025 electoral release](https://tzgeodata.vercel.app/explore/?source=zanzibar-election-2025) provides 388 shehia and 110 wadi across 11 districts. It does not replace the administrative dataset.
- Both lists show place names and recorded relationships, not boundaries, addresses or official codes. See the [NBS administrative reports](https://www.nbs.go.tz/statistics/subtopic/administrative-reports) for authoritative census references.

## For developers

Use the **API** panel to see JSON for the selected query and copy its URL or cURL command. Open **Vyanzo / Sources** to download the HTML picker for forms using v2.

The existing name-based v1 routes are unchanged. The parent-scoped v2 API remains available. Use the [v3 query API](https://tzgeodata.vercel.app/api/v3/places/) for filtering, pagination and source identifiers. Read the [API and maintenance guide](docs/API.md) for stable paths, hierarchy, validation, and release checks.
