from django.core.management.base import BaseCommand

from apps.users.services import SuperUser


class Command(BaseCommand):
    help = "Create the default superuser."

    def handle(self, *args, **kwargs):
        superuser = SuperUser()

        if superuser.exists():
            self.stdout.write(
                self.style.WARNING("Superuser already exists.")
            )
            return

        superuser.create()

        self.stdout.write(
            self.style.SUCCESS("Superuser created successfully.")
        )