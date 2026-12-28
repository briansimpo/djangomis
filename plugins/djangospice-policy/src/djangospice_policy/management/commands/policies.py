
from django.core.management.base import BaseCommand

from djangospice.package.module import Module

from djangospice_policy.registry import registry
from djangospice_policy.synchronizer import synchronize_policies


class Command(BaseCommand):
    help = "Synchronize registered Policy definitions with the database."

    def handle(self, *args, **options):
        # Discover policies.py modules from installed applications.
        Module.discover("policies")

        policies = registry.all()

        if not policies:
            self.stdout.write(
                self.style.WARNING(
                    "No policies have been registered."
                )
            )
            return

        self.stdout.write("Synchronizing Policy definitions...")

        result = synchronize_policies(policies)

        self.stdout.write(
        self.style.SUCCESS(
            f"Successfully synchronized {result.get_total()} definitions "
            f"({result.get_policy_count()} policies, "
            f"{result.get_condition_count()} conditions)."
        )
)
