from django.http import Http404
from django.utils.deprecation import MiddlewareMixin

from .helpers import is_enabled, is_registered


class AppAccessMiddleware(MiddlewareMixin):
    """
    Restrict access to disabled Djangospice applications.

    Application availability is checked on every request
    to ensure immediate activation and deactivation.
    """

    def process_view(
        self,
        request,
        view_func,
        view_args,
        view_kwargs,
    ):

        resolver_match = request.resolver_match

        if resolver_match is None:
            return None

        app_names = resolver_match.app_names

        if not app_names:
            return None

        for app_label in app_names:

            if not is_registered(app_label):
                continue

            if not is_enabled(app_label):
                raise Http404("Application not available.")

        return None