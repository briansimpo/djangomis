from django.apps import apps
from djangospice.package.helpers import is_djangospice
from .models import AppInstance


def is_registered(app_label: str):
    try:
        config = apps.get_app_config(app_label)
    except LookupError:
        return False
    
    return getattr(config, "register_app", False) is True
    

def is_enabled(app_label: str) -> bool:
    """
    Check application availability directly from the database.
    """

    try:
        config = apps.get_app_config(app_label)
    except LookupError:
        return False

    if not is_djangospice(config):
        return True

    return AppInstance.objects.filter(
        app_label=app_label,
        enabled=True,
    ).exists()