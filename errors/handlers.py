"""Project-level exception handlers."""

import logging

from django.conf import settings
from django.http import Http404, JsonResponse
from django.shortcuts import render
from django.core.exceptions import PermissionDenied
from django.views.defaults import (
    page_not_found,
    permission_denied,
    server_error,
)

logger = logging.getLogger(__name__)


def handle_exception(request, exception):
    """Handle uncaught exceptions raised during request processing."""

    if isinstance(exception, Http404):
        return page_not_found(request, exception)

    if isinstance(exception, PermissionDenied):
        return permission_denied(request, exception)

    logger.exception(
        "Unhandled exception during request processing.",
        exc_info=(
            type(exception),
            exception,
            exception.__traceback__,
        ),
    )

    if settings.DEBUG:
        return None

    if request.path.startswith("/api/"):
        return JsonResponse(
            {
                "detail": "An unexpected error occurred.",
            },
            status=500,
        )

    return server_error(request)