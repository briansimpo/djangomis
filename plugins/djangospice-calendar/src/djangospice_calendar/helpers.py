from django.apps import apps

def get_operation_app_label(operation_class):
    app_config = apps.get_containing_app_config(
        operation_class.__module__
    )

    if app_config is None:
        raise LookupError(
            f"Cannot determine app_label for "
            f"{operation_class.__name__}."
        )

    return app_config.label