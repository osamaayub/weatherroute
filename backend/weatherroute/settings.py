import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


BASE_DIR = Path(__file__).resolve().parent.parent
IS_VERCEL = os.environ.get("VERCEL") == "1"
DEBUG = os.environ.get(
    "DJANGO_DEBUG",
    "False" if IS_VERCEL else "True",
).lower() in {"1", "true", "yes"}

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")
if not SECRET_KEY:
    if not DEBUG:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY before running with DEBUG disabled.")
    SECRET_KEY = "weatherroute-local-development-only"

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "[::1]"]
for host_variable in ("VERCEL_URL", "VERCEL_PROJECT_PRODUCTION_URL"):
    host = os.environ.get(host_variable)
    if host and host not in ALLOWED_HOSTS:
        ALLOWED_HOSTS.append(host)
ALLOWED_HOSTS.extend(
    host.strip()
    for host in os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
    if host.strip() and host.strip() not in ALLOWED_HOSTS
)
ROOT_URLCONF = "weatherroute.urls"
WSGI_APPLICATION = "weatherroute.wsgi.application"
INSTALLED_APPS = ["api.apps.ApiConfig"]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
]
TEMPLATES = []
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"
APPEND_SLASH = True
