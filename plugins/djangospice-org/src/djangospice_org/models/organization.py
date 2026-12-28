from django.db import models
from django_countries.fields import CountryField
from djangospice.db.models import Model
from djangospice.core.formatting import normalize
from .mixin import LogoMixin


class Organization(Model, LogoMixin):

    code = models.CharField(max_length=30)
    name = models.CharField("Name", max_length=255)
    short_name = models.CharField("Short Name", max_length=100, blank=True, null=True)
    legal_name = models.CharField("Legal Name", max_length=255, blank=True, null=True)

    description = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    objectives = models.TextField(blank=True)

    # Registration
    registration_number = models.CharField("Registration Number", max_length=100, blank=True, null=True)
    tax_number = models.CharField("Tax Number", max_length=100, blank=True, null=True)

    # Contact
    email = models.EmailField("Email Address", blank=True, null=True)
    phone = models.CharField("Phone Number", max_length=50, blank=True, null=True)
    website = models.URLField("Website", blank=True, null=True)
    
    primary_url = models.URLField("Primary URL", blank=True, null=True, help_text="Primary portal URL.")
    email_domain = models.CharField("Email Domain", max_length=100, blank=True, null=True, help_text="Email domain for organization users.")
    support_email = models.EmailField("Support Email", blank=True, null=True, help_text="Support or helpdesk email.")

    # Localization
    country = CountryField("Country", blank=True, null=True)
    currency = models.CharField("Currency", max_length=10, default="MWK")
    language = models.CharField("Language", max_length=10, default="en")
    timezone = models.CharField("Timezone", max_length=100, default="Africa/Blantyre")

    date_format = models.CharField("Date Format", max_length=50, default="Y-m-d")
    number_format = models.CharField("Number Format", max_length=50, default="1,234.56")

    established_date = models.DateField("Established Date", blank=True, null=True)
    is_active = models.BooleanField("Is Active", default=True)

    primary_color = models.CharField(max_length=20, blank=True)
    secondary_color = models.CharField(max_length=20, blank=True)
    accent_color = models.CharField(max_length=20, blank=True)

    metadata = models.JSONField(default=dict, blank=True)


    class Meta:
        verbose_name = "Organization"
        verbose_name_plural = "Organizations"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["code"],
                name="uniq_organization_code",
            )
        ]

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        self.name = normalize(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name

    @property
    def is_active(self):
        return self.status == self.Status.ACTIVE