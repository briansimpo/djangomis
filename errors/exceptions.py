"""Project-level exception definitions."""


class DjangospiceError(Exception):
    """Base exception for project-level errors."""

    default_message = "An application error occurred."

    def __init__(self, message=None):
        self.message = message or self.default_message
        super().__init__(self.message)


class ConfigurationError(DjangospiceError):
    """Raised when project configuration is invalid."""

    default_message = "The application configuration is invalid."


class ServiceError(DjangospiceError):
    """Raised when an application service fails."""

    default_message = "The requested service could not be completed."


class IntegrationError(DjangospiceError):
    """Raised when an external integration fails."""

    default_message = "An external integration failed."