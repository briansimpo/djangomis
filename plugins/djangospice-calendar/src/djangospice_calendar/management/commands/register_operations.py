from django.core.management import BaseCommand
from djangospice.package.module import Module
from djangospice_calendar.synchronizer import OperationSynchronizer


class Command(BaseCommand):
    help = "Synchronize registered operations with the database."

    def handle(self, *args, **options):
        # Discover operations.py in installed Django applications.
        Module.discover("operations")

        synchronizer = OperationSynchronizer()
        result = synchronizer.sync()

        self.stdout.write(
            self.style.SUCCESS(
                "Operation synchronization completed."
            )
        )

        self.stdout.write(f"Total:   {result['total']}")
        self.stdout.write(
            self.style.SUCCESS(f"Created: {len(result['created'])}")
        )
        self.stdout.write(
            self.style.SUCCESS(f"Updated: {len(result['updated'])}")
        )
        self.stdout.write(
            self.style.WARNING(f"Removed: {len(result['removed'])}")
        )