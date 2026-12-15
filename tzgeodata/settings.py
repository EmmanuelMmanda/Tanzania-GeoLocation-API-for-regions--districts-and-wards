"""Read-only Tanzania Geo-Data service. No auth, session, or writable DB."""

from os import environ
from secrets import token_urlsafe

SECRET_KEY = environ.get("DJANGO_SECRET_KEY") or token_urlsafe(48)
DEBUG = False
ALLOWED_HOSTS = [".vercel.app", "localhost", "127.0.0.1", "[::1]", "testserver"]
if not environ.get("GITHUB_ACTIONS") and environ.get("VERCEL"):
    ALLOWED_HOSTS.remove("testserver")
INSTALLED_APPS = ["geodataapi"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.http.ConditionalGetMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "tzgeodata.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {},
}]
WSGI_APPLICATION = "tzgeodata.wsgi.application"
LANGUAGE_CODE = "sw"
USE_I18N = False
USE_TZ = True
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
SECURE_HSTS_SECONDS = 31536000
X_FRAME_OPTIONS = "DENY"
