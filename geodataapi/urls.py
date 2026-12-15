from django.urls import path
from . import views as v
from . import query_views as q

urlpatterns = [
    path("", v.index),
    path("explore/", v.explore),
    path("geo-assets/<str:name>", v.asset),
    path("api/v1/regions/", v.all_regions),
    path("api/v1/districts/", v.all_districts),
    path("api/v1/wards/", v.all_wards),
    path("api/v1/regions/<str:region>/districts/", v.districts_by_name),
    path("api/v1/districts/<str:district>/wards/", v.wards_by_name),
    path("api/v2/regions/", v.v2_regions),
    path("api/v2/regions/<slug:region>/districts/", v.v2_districts),
    path("api/v2/regions/<slug:region>/districts/<slug:district>/wards/", v.v2_wards),
    path("api/v2/metadata/", v.metadata),
    path("api/v3/sources/", q.source_list),
    path("api/v3/places/", q.place_list),
    path("api/v3/places/<str:place_id>/", q.place_detail),
]
