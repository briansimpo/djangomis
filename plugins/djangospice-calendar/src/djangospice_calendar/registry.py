
from django.core.exceptions import ImproperlyConfigured

from .helpers import get_operation_app_label
from .operation import Operation


class OperationRegistry:
    """
    Registry of developer-defined operations.
    """

    def __init__(self):
        self.operations = {}

    def register(self, operation_class):
        if not issubclass(operation_class, Operation):
            raise ImproperlyConfigured(
                "Registered operations must inherit from Operation."
            )

        app_label = get_operation_app_label(operation_class)
        key = (app_label, operation_class.name)

        existing = self.operations.get(key)

        if existing is not None and existing is not operation_class:
            raise ImproperlyConfigured(
                f"Operation '{app_label}.{operation_class.name}' "
                "is already registered."
            )

        self.operations[key] = operation_class

        return operation_class

    def get(self, app_label, name):
        return self.operations.get((app_label, name))

    def get_all(self):
        return tuple(self.operations.values())

    def get_definitions(self):
        return tuple(
            {
                "app_label": app_label,
                "name": operation_class.name,
                "label": operation_class.label or operation_class.name,
                "description": operation_class.description or "",
                "operation_class": operation_class,
            }
            for (app_label, _), operation_class
            in self.operations.items()
        )

    def clear(self):
        self.operations.clear()

    def __len__(self):
        return len(self.operations)


operation_registry = OperationRegistry()

