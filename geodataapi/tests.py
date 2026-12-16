from django.test import SimpleTestCase
from .catalog import catalog
from .views import LEGACY_ROOT


class API(SimpleTestCase):
    def test_legacy_root_accepts_json_even_when_wildcard(self):
        for accept in ('application/json', '*/*', 'text/html;q=0, application/json'):
            response = self.client.get('/', HTTP_ACCEPT=accept)
            self.assertEqual(response.json(), LEGACY_ROOT)
            self.assertIn('Accept', response['Vary'])

    def test_browser_html_can_use_stable_explore_path(self):
        for path in ('/', '/explore/'):
            r = self.client.get(path, HTTP_ACCEPT='text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8')
            self.assertContains(r, 'Tafuta eneo')
            self.assertNotContains(r, 'Zanzibar pekee')
            self.assertIn("script-src 'self'", r['Content-Security-Policy'])
        self.assertEqual(self.client.get('/admin/').status_code, 404)

    def test_legacy_full_lists_match_original_rows_and_order(self):
        for url, field, values, field_source in (
            ('regions', 'regions', catalog()[0], 'region'),
            ('districts', 'districts', catalog()[1], 'District'),
            ('wards', 'wards', catalog()[2], 'Ward'),
        ):
            response = self.client.get('/api/v1/' + url + '/')
            self.assertEqual(response.json(), {field: [row[field_source] for row in values]})
            self.assertEqual(response['Access-Control-Allow-Origin'], '*')

    def test_legacy_filtered_order_and_substring_are_unchanged(self):
        r = self.client.get('/api/v1/regions/Arusha/districts/')
        self.assertEqual(r.json(), {'districts': [d['District'] for d in catalog()[1] if d['region'] == 'Arusha Region']})
        r = self.client.get('/api/v1/districts/Arusha/wards/')
        self.assertEqual(r.json(), {'wards': [w['Ward'] for w in catalog()[2] if 'arusha' in w['District'].lower()]})
        self.assertEqual(self.client.get('/api/v1/regions/unknown/districts/').json(), {'districts': []})
        self.assertEqual(self.client.post('/api/v1/wards/').status_code, 405)

    def test_v2_has_parent_scope_and_real_wards(self):
        base = '/api/v2/regions/'
        regions = self.client.get(base).json()
        districts = self.client.get(base + 'arusha/districts/').json()
        wards = self.client.get(base + 'arusha/districts/arusha-city/wards/').json()
        self.assertEqual(regions['version'], wards['version'])
        self.assertEqual(districts['region'], {'id': 'arusha', 'name': 'Arusha'})
        self.assertIn('Baraa', wards['wards'])
        self.assertEqual(wards['district']['wardsCount'], len(wards['wards']))
        self.assertEqual(self.client.get(base + 'dodoma/districts/arusha-city/wards/').status_code, 404)
        r = self.client.get(base + 'not-a-region/districts/')
        self.assertEqual((r.status_code, r.json()), (404, {'error': 'not_found'}))

    def test_v2_leaves_ambiguous_and_missing_wards_unlinked(self):
        base = '/api/v2/regions/'
        ambiguous = self.client.get(base + 'mbeya/districts/mbeya-district/wards/').json()
        missing = self.client.get(base + 'dar-es-salaam/districts/ubungo-municipal/wards/').json()
        self.assertEqual((ambiguous['status'], ambiguous['wards']), ('ambiguous', []))
        self.assertEqual((missing['status'], missing['wards']), ('missing', []))

    def test_metadata_provenance_is_explicit(self):
        metadata = self.client.get('/api/v2/metadata/').json()
        self.assertEqual(metadata['sourceRepositoryDate'], '2023-04-07')
        self.assertIsNone(metadata['surveyDate'])
        self.assertFalse(metadata['official'])
        counts = metadata['counts']
        self.assertEqual(tuple(counts[k] for k in ('regionRows', 'districtRows', 'wardRows')), (31, 176, 3644))
        self.assertGreater(counts['exactLinkedWardRows'], 0)
        self.assertLess(counts['exactLinkedWardRows'], counts['wardRows'])
        self.assertEqual(counts['ambiguousDistrictLabels'], 1)

    def test_v2_json_cache_and_cross_origin_read(self):
        url = '/api/v2/regions/'
        r = self.client.get(url, HTTP_ORIGIN='https://not-the-same.invalid')
        self.assertEqual(r['Access-Control-Allow-Origin'], '*')
        self.assertIn('s-maxage=3600', r['Cache-Control'])
        self.assertEqual(self.client.get(url, HTTP_IF_NONE_MATCH=r['ETag']).status_code, 304)
        self.assertEqual(self.client.head(url).status_code, 200)
        self.assertEqual(self.client.post(url).status_code, 405)

    def test_site_download_is_real_and_served_as_attachment(self):
        r = self.client.get('/geo-assets/location-picker.html')
        self.assertIn('attachment', r['Content-Disposition'])
        source = b''.join(r.streaming_content)
        self.assertIn(b"https://tzgeodata.vercel.app/api/v3/places/", source)
        self.assertIn(b'new AbortController()', source)

    def test_dar_and_all_five_zanzibar_regions_resolve_without_guessing(self):
        base = '/api/v2/regions/'
        ids = ('dar-es-salaam','pemba-kaskazini','pemba-kusini','unguja-kaskazini','unguja-kusini','unguja-mjini-magharibi')
        for region in ids:
            with self.subTest(region=region):
                r = self.client.get(base + region + '/districts/')
                self.assertEqual(r.status_code, 200)
                self.assertEqual(r.json()['region']['id'], region)
        self.assertIn('ilala-municipal', {d['id'] for d in self.client.get(base + 'dar-es-salaam/districts/').json()['districts']})
        self.assertEqual(self.client.get('/api/v1/regions/Dar%20es%20Salaam/districts/').json(), {'districts': []})

    def test_two_pemba_parent_conflicts_are_withheld_with_reference(self):
        base = '/api/v2/regions/'
        south = self.client.get(base + 'pemba-kusini/districts/').json()
        north = self.client.get(base + 'pemba-kaskazini/districts/').json()
        self.assertEqual({d['id'] for d in south['districts']}, {'chake-chake-district','mkoani-district'})
        self.assertEqual(north['districts'], [])
        self.assertEqual(south['notice']['code'], 'pemba_parent_dispute')
        self.assertEqual(south['notice'], north['notice'])
        self.assertIn('nbs.go.tz', south['notice']['sourceUrl'])
        for district in ('wete-district','micheweni-district'):
            blocked = self.client.get(base + 'pemba-kusini/districts/' + district + '/wards/')
            self.assertEqual((blocked.status_code, blocked.json()['error']), (409, 'disputed_parent'))
        self.assertEqual(self.client.get('/api/v2/metadata/').json()['counts']['withheldDistrictLinks'], 2)
