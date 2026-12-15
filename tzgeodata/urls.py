from django.urls import include, path

urlpatterns = [path("", include("geodataapi.urls"))]
