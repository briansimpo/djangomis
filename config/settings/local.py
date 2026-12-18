"""Local development settings."""

import importlib.util

from .base import *
from .api import *


# GENERAL
# ------------------------------------------------------------------------------

DEBUG = env.bool("DJANGO_DEBUG", default=True)

SECRET_KEY = env("DJANGO_SECRET_KEY", default="django-insecure-local-development-key")

ALLOWED_HOSTS = env.list("DJANGO_ALLOWED_HOSTS", default=["localhost", "127.0.0.1", "0.0.0.0"])

DJANGO_HOST = env("DJANGO_HOST", default="localhost")
DJANGO_PORT = env("DJANGO_PORT", default="8000")

ADMIN_URL = env("DJANGO_ADMIN_URL", default="admin/")


# DJANGO VITE
# ------------------------------------------------------------------------------

DJANGO_VITE = {
    "default": {
        "dev_mode": DEBUG,
    },
}


# EMAIL
# ------------------------------------------------------------------------------

EMAIL_HOST = env("EMAIL_HOST", default="localhost")
EMAIL_PORT = env.int("EMAIL_PORT", default=1025)
EMAIL_USE_TLS = env.bool("EMAIL_USE_TLS", default=False)
EMAIL_HOST_USER = env("EMAIL_HOST_USER", default="")
EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD", default="")


# CACHES
# ------------------------------------------------------------------------------

CACHES = {
    "default": {
        "BACKEND": (
            "django.core.cache.backends.locmem.LocMemCache"
        ),
        "LOCATION": "djangospice-local",
    },
}


# SECURITY
# ------------------------------------------------------------------------------

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False


# DEVELOPMENT APPLICATIONS
# ------------------------------------------------------------------------------

if importlib.util.find_spec("whitenoise"):
    INSTALLED_APPS = [
        "whitenoise.runserver_nostatic",
        *INSTALLED_APPS,
    ]

if importlib.util.find_spec("django_extensions"):
    INSTALLED_APPS = [
        *INSTALLED_APPS,
        "django_extensions",
    ]

