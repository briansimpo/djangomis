from django.conf import settings
from allauth.account.models import EmailAddress

from .models import User


class SuperUser:

    def __init__(self) -> None:
        self.email = getattr(settings, "SUPERUSER_EMAIL", "")
        self.password = getattr(settings, "SUPERUSER_PASSWORD", "")

    def exists(self):
        return User.objects.filter(email=self.email).exists()

    def create(self):
        if not self.email:
            raise ValueError("SUPERUSER_EMAIL is not configured.")

        if not self.password:
            raise ValueError("SUPERUSER_PASSWORD is not configured.")

        user = User(
            email=self.email,
            first_name="Joe",
            last_name="Doe",
            username="admin",
            is_staff=True,
            is_superuser=True,
        )

        user.set_password(self.password)
        user.save()

        EmailAddress.objects.get_or_create(
            user=user,
            email=self.email,
            defaults={
                "primary": True,
                "verified": True,
            },
        )

        return user