"""Project-level exception handling middleware."""

from .handlers import handle_exception


class ErrorHandlerMiddleware:
    """Handle uncaught view exceptions through the project handler."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_exception(self, request, exception):
        return handle_exception(request, exception)