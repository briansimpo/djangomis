"""Test settings."""

from .base import *


# GENERAL
# ------------------------------------------------------------------------------

DEBUG = False

SECRET_KEY = "djangospice-test-secret-key"

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
    "testserver",
]


# DATABASE
# ------------------------------------------------------------------------------

DATABASES["default"] = {
    **DATABASES["default"],
    "ATOMIC_REQUESTS": False,
    "CONN_MAX_AGE": 0,
}


# PASSWORDS
# ------------------------------------------------------------------------------

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.MD5PasswordHasher",
]


# EMAIL
# ------------------------------------------------------------------------------

EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"


# CACHES
# ------------------------------------------------------------------------------

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "djangospice-test",
    },
}


# SECURITY
# ------------------------------------------------------------------------------

SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False


# CELERY
# ------------------------------------------------------------------------------

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True


# PASSWORD RESET
# ------------------------------------------------------------------------------

PASSWORD_RESET_TIMEOUT = 3600


# LOGGING
# ------------------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
        },
    },
    "root": {
        "level": "WARNING",
        "handlers": ["console"],
    },
}

