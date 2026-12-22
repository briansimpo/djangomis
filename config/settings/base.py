
"""Base settings to build other settings files upon."""

from pathlib import Path

import environ

from djangospice.discovery import packages

from .apps import APPS


BASE_DIR = Path(__file__).resolve(strict=True).parent.parent.parent
APPS_DIR = BASE_DIR / "apps"

env = environ.Env()

READ_DOT_ENV_FILE = env.bool("DJANGO_READ_DOT_ENV_FILE", default=True)

if READ_DOT_ENV_FILE:
    env.read_env(str(BASE_DIR / ".env"))


# GENERAL
# ------------------------------------------------------------------------------

APP_NAME = env("DJANGO_APP_NAME", default=BASE_DIR.name)

TIME_ZONE = env("TIME_ZONE", default="UTC")
LANGUAGE_CODE = env("LANGUAGE_CODE", default="en-us")

USE_I18N = True
USE_TZ = True

LOCALE_PATHS = [
    str(BASE_DIR / "locale"),
]


# DATABASE
# ------------------------------------------------------------------------------

DATABASES = {
    "default": {
        "ENGINE": env("DATABASE_ENGINE", default="django.db.backends.postgresql"),
        "HOST": env("DATABASE_HOST", default="localhost"),
        "PORT": env("DATABASE_PORT", default=5432),
        "NAME": env("DATABASE_NAME", default=BASE_DIR.name),
        "USER": env("DATABASE_USER", default="postgres"),
        "PASSWORD": env("DATABASE_PASSWORD", default="postgres"),
        "ATOMIC_REQUESTS": True,
    }
}


# URLS
# ------------------------------------------------------------------------------

ROOT_URLCONF = "config.routes"

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# APPLICATIONS
# ------------------------------------------------------------------------------

INSTALLED_APPS = list(dict.fromkeys([
    *APPS,
    *packages(project_dir=BASE_DIR),
]))

HAS_APP = lambda app: app in INSTALLED_APPS


# MIGRATIONS
# ------------------------------------------------------------------------------

MIGRATION_MODULES = {
    "sites": "contrib.sites.migrations",
}

if HAS_APP("django.contrib.sites"):
    SITE_ID = 1


# AUTHENTICATION
# ------------------------------------------------------------------------------

AUTH_USER_MODEL = env("DJANGO_AUTH_USER_MODEL", default="users.User")

AUTHENTICATION_BACKENDS = [
    "allauth.account.auth_backends.AuthenticationBackend",
    "django.contrib.auth.backends.ModelBackend",
]

if HAS_APP("oauth2_provider"):
    AUTHENTICATION_BACKENDS.insert(
        0, "oauth2_provider.backends.OAuth2Backend",
    )

SUPERUSER_EMAIL = env("SUPERUSER_EMAIL", default="admin@site.com")

SUPERUSER_PASSWORD = env("SUPERUSER_PASSWORD", default="")


# PASSWORDS
# ------------------------------------------------------------------------------

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.BCryptSHA256PasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth.password_validation."
            "NumericPasswordValidator"
        ),
    },
]


# MIDDLEWARE
# ------------------------------------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware", 
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.locale.LocaleMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware", 
    "allauth.account.middleware.AccountMiddleware",
    "errors.middleware.ErrorHandlerMiddleware",
]


# STATIC FILES
# ------------------------------------------------------------------------------

STATIC_ROOT = str(BASE_DIR / "staticfiles")
STATIC_URL = "/static/"

STATICFILES_DIRS = [
    str(BASE_DIR / "static"),
    str(BASE_DIR / "assets"),
]

STATICFILES_FINDERS = [
    "django.contrib.staticfiles.finders.FileSystemFinder",
    "django.contrib.staticfiles.finders.AppDirectoriesFinder",
]

REWRITE_STATIC_URLS = True


# MEDIA FILES
# ------------------------------------------------------------------------------

MEDIA_ROOT = str(BASE_DIR / "media")
MEDIA_URL = "/media/"


# TEMPLATES
# ------------------------------------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [
            str(BASE_DIR / "templates"),
        ],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.template.context_processors.i18n",
                "django.template.context_processors.media",
                "django.template.context_processors.static",
                "django.template.context_processors.tz",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

FORM_RENDERER = "django.forms.renderers.TemplatesSetting"

CRISPY_ALLOWED_TEMPLATE_PACKS = "tailwind"
CRISPY_TEMPLATE_PACK = "tailwind"

FIXTURE_DIRS = str(APPS_DIR / "fixtures")


# SECURITY
# ------------------------------------------------------------------------------

SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
X_FRAME_OPTIONS = "DENY"


# EMAIL
# ------------------------------------------------------------------------------

EMAIL_BACKEND = env("DJANGO_EMAIL_BACKEND", default="django.core.mail.backends.smtp.EmailBackend")

EMAIL_TIMEOUT = 10

DEFAULT_FROM_EMAIL = env("DJANGO_DEFAULT_FROM_EMAIL", default=f"{APP_NAME} <noreply@example.com>")

SERVER_EMAIL = env("DJANGO_SERVER_EMAIL", default=DEFAULT_FROM_EMAIL)

EMAIL_SUBJECT_PREFIX = env("DJANGO_EMAIL_SUBJECT_PREFIX", default=f"[{APP_NAME}]")


# ADMIN
# ------------------------------------------------------------------------------

ADMINS = [
    (APP_NAME, env("DJANGO_ADMIN_EMAIL", default="admin@example.com")),
]

MANAGERS = ADMINS

DJANGO_ADMIN_FORCE_ALLAUTH = env.bool("DJANGO_ADMIN_FORCE_ALLAUTH", default=False)


# LOGGING
# ------------------------------------------------------------------------------

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": (
                "%(levelname)s %(asctime)s %(module)s "
                "%(process)d %(thread)d %(message)s"
            ),
        },
    },
    "handlers": {
        "console": {
            "level": "DEBUG",
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
    },
    "root": {
        "level": "INFO",
        "handlers": ["console"],
    },
}


# REDIS
# ------------------------------------------------------------------------------

REDIS_URL = env("REDIS_URL", default="redis://localhost:6379/0")


# CELERY
# ------------------------------------------------------------------------------

CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = CELERY_BROKER_URL
CELERY_TASK_DEFAULT_QUEUE = "celery"

CELERY_RESULT_EXTENDED = True
CELERY_RESULT_BACKEND_ALWAYS_RETRY = True
CELERY_RESULT_BACKEND_MAX_RETRIES = 10

CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"

CELERY_TASK_TIME_LIMIT = 72000
CELERY_TASK_SOFT_TIME_LIMIT = 72000

CELERY_WORKER_SEND_TASK_EVENTS = True
CELERY_TASK_SEND_SENT_EVENT = True

CELERY_BEAT_SCHEDULER = "django_celery_beat.schedulers:DatabaseScheduler"

if USE_TZ:
    CELERY_TIMEZONE = TIME_ZONE


# DJANGO ALLAUTH
# ------------------------------------------------------------------------------
LOGIN_REDIRECT_URL = env("LOGIN_REDIRECT_URL", default="home")
ACCOUNT_ALLOW_REGISTRATION = env.bool("ACCOUNT_ALLOW_REGISTRATION", default=True)

ACCOUNT_AUTHENTICATED_LOGIN_REDIRECTS = True
ACCOUNT_EMAIL_NOTIFICATIONS = True

ACCOUNT_LOGIN_METHODS = {"email"}
ACCOUNT_SIGNUP_FIELDS = [
    "email*",
    "password1*",
    "password2*",
]

ACCOUNT_USER_MODEL_USERNAME_FIELD = None
ACCOUNT_EMAIL_VERIFICATION = env("ACCOUNT_EMAIL_VERIFICATION", default="mandatory")
ACCOUNT_CHANGE_EMAIL = False

ACCOUNT_ADAPTER = "djangospice.auth.adapters.UserAccountAdapter"
SOCIALACCOUNT_ADAPTER = "djangospice.auth.adapters.SocialAccountAdapter"

ACCOUNT_FORMS = {
    "signup": "djangospice.auth.forms.SignupForm",
    "login": "djangospice.auth.forms.LoginForm",
    "reset_password": "djangospice.auth.forms.ResetPasswordForm",
    "reauthenticate": "djangospice.auth.forms.ReauthenticateForm",
    "request_login_code": "djangospice.auth.forms.RequestLoginCodeForm",
}

SOCIALACCOUNT_FORMS = {
    "signup": "djangospice.auth.forms.SocialSignupForm",
}


# DJANGO ADMIN UNFOLD UI
# ------------------------------------------------------------------------------

UNFOLD = {
    "SITE_TITLE": APP_NAME,
    "SITE_HEADER": APP_NAME,
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "SHOW_BACK_BUTTON": False,
}


# CHANNELS
# ------------------------------------------------------------------------------

CHANNEL_LAYERS = {
    "default": {
        "BACKEND": "channels_redis.core.RedisChannelLayer",
        "CONFIG": {
            "hosts": [
                {
                    "address": env(
                        "CHANNEL_REDIS_URL",
                        default="redis://127.0.0.1:6379/1",
                    ),
                    "socket_timeout": None,
                    "socket_connect_timeout": 5,
                },
            ],
            "capacity": 1500,
            "expiry": 60,
        },
    },
}



# CAPTCHA SETTINGS
# ------------------------------------------------------------------------------
CAPTCHA_ENABLED = env.bool("CAPTCHA_ENABLED", default=False)
CAPTCHA_KIT = {
    "DEFAULT": env("CAPTCHA_PROVIDER", default="turnstile"),

    "PROVIDERS": {
        "turnstile": {
            "SITE_KEY": env("TURNSTILE_SITE_KEY", default=""),
            "SECRET_KEY": env("TURNSTILE_SECRET_KEY", default=""),
            "TIMEOUT": 5,
        },

        "hcaptcha": {
            "SITE_KEY": env("HCAPTCHA_SITE_KEY", default=""),
            "SECRET_KEY": env("HCAPTCHA_SECRET_KEY", default=""),
        },
    },
}

# THIRD-PARTY APPLICATION SETTINGS
# ------------------------------------------------------------------------------
