from django.db import models

from djangospice.db.models import Config
from .organization import Organization


class OrgConfig(Config):
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name="configurations",
    )

    class Meta:
        verbose_name = "Organization Configuration"
        verbose_name_plural = "Organization Configurations"
        constraints = [
            models.UniqueConstraint(
                fields=["organization", "name"],
                name="uniq_organization_config",
            )
        ]
        indexes = [
            models.Index(fields=["organization", "group"]),
        ]