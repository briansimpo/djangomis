from django.db import transaction

from .models import CalendarEvent
from .registry import operation_registry


class OperationSynchronizer:
    """
    Synchronizes CalendarEvent records with Python operation definitions.

    Database definitions not present in the registry are deleted.
    """

    def __init__(self, registry=None):
        self.registry = registry or operation_registry

    @transaction.atomic
    def sync(self):
        definitions = self.registry.get_definitions()

        registered = {
            (item["app_label"], item["name"]): item
            for item in definitions
        }

        created = []
        updated = []
        removed = []

        # Create or update registered operations.
        for (app_label, name), definition in registered.items():
            event, was_created = CalendarEvent.objects.update_or_create(
                app_label=app_label,
                name=name,
                defaults={
                    "label": definition["label"],
                    "description": definition["description"],
                },
            )

            if was_created:
                created.append(event)
            else:
                updated.append(event)

        # Remove definitions no longer registered in Python.
        existing = CalendarEvent.objects.all()

        for event in existing.iterator():
            key = (event.app_label, event.name)

            if key not in registered:
                event.delete()
                removed.append(event)

        return {
            "created": created,
            "updated": updated,
            "removed": removed,
            "total": len(registered),
        }