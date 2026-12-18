"""API settings and integrations."""

import importlib.util

from .base import APP_NAME


# Django REST Framework
# ------------------------------------------------------------------------------

REST_FRAMEWORK = {
    "DEFAULT_METADATA_CLASS": "djangospice.api.metadata.Metadata",

    "DEFAULT_FILTER_BACKENDS": [
        "django_filters.rest_framework.DjangoFilterBackend",
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
}

if importlib.util.find_spec("rest_framework_simplejwt"):
    REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"] = (
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    )

if importlib.util.find_spec("drf_spectacular"):
    REST_FRAMEWORK["DEFAULT_SCHEMA_CLASS"] = (
        "drf_spectacular.openapi.AutoSchema"
    )


# CORS
# ------------------------------------------------------------------------------

if importlib.util.find_spec("corsheaders"):

    CORS_URLS_REGEX = r"^/api/.*$"
    CORS_ALLOW_CREDENTIALS = True

    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ]


# API Documentation
# ------------------------------------------------------------------------------

if importlib.util.find_spec("drf_spectacular"):

    SPECTACULAR_SETTINGS = {
        "TITLE": APP_NAME,
        "DESCRIPTION": (
            f"Auto-generated OpenAPI schema for {APP_NAME}."
        ),
        "VERSION": "1.0.0",
        "SERVE_INCLUDE_SCHEMA": False,
        "COMPONENT_SPLIT_REQUEST": True,
        "SCHEMA_PATH_PREFIX": "/api/",
        "SERVE_PERMISSIONS": [
            "rest_framework.permissions.AllowAny",
        ],
        "SERVE_AUTHENTICATION": [],
        "SWAGGER_UI_SETTINGS": {
            "deepLinking": True,
            "persistAuthorization": True,
        },
        "SWAGGER_UI_DIST": "SIDECAR",
        "REDOC_DIST": "SIDECAR",
    }