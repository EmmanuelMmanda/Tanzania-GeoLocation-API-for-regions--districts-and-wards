# Tanzania Geo-Data

[**Tafuta eneo**](https://tzgeodata.vercel.app/explore/) · [Chanzo na toleo la data](https://tzgeodata.vercel.app/api/v2/metadata/)

Chagua mkoa, wilaya na kata. Nakili kiungo cha eneo au pakua kichagua eneo kwa fomu yako.

**English:** Find a region, district or ward, then share the location or reuse the picker. Use the language switch in the explorer. It can help standardize sign-up forms, define service areas, and group reports by place without maintaining separate lists.

## Data coverage

This is the original project snapshot recorded on 7 April 2023, not a current official register. The collection date and original reuse terms have not been verified. The API serves names and documented relationships, not boundaries, coordinates or street addresses. Where the source lacks a unique match, v2 marks the ward relationship missing or ambiguous rather than guessing. See the [NBS administrative reports](https://www.nbs.go.tz/statistics/subtopic/administrative-reports) for the separately published 2022 census reference; its records have not been silently imported.

## For developers

Open **Kwa watengenezaji / For developers** on the explorer for the selected endpoint, a JSON preview and copyable requests. Download the self-contained HTML example to add linked fields to a form.

The existing name-based v1 routes are unchanged. For new work, use the parent-scoped v2 API. Start at [regions](https://tzgeodata.vercel.app/api/v2/regions/). Read the [API and maintenance guide](docs/API.md) for stable paths, hierarchy, validation, and release checks.
