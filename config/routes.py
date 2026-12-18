"""Project URL configuration."""

from importlib.util import find_spec

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.urls import include, path
from django.conf.urls.i18n import i18n_patterns

from djangospice.urls import  api_urlpatterns, http_urlpatterns
from djangospice.utils import get_admin_app_title



# ADMIN
# ------------------------------------------------------------------------------

admin.site.site_title = get_admin_app_title()
admin.site.site_header = get_admin_app_title()
admin.site.index_title = get_admin_app_title()


# URLS
# ------------------------------------------------------------------------------

urlpatterns = static(
    settings.MEDIA_URL,
    document_root=settings.MEDIA_ROOT,
)

urlpatterns += [
    *api_urlpatterns(),
]

urlpatterns += i18n_patterns(
    path(settings.ADMIN_URL, admin.site.urls),
    path("accounts/", include("allauth.urls")),
    *http_urlpatterns(),
)


# DEVELOPMENT
# ------------------------------------------------------------------------------

if settings.DEBUG:
    urlpatterns += staticfiles_urlpatterns()

    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.STATIC_ROOT,
    )

    if find_spec("django_browser_reload"):
        urlpatterns += [
            path(
                "__reload__/",
                include("django_browser_reload.urls"),
            ),
        ]
