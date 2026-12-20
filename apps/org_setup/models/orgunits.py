
from django.db import models

from djangospice.db.models import Model, Option
from djangospice.core.formatting import normalize

from apps.org_setup.managers import OrgUnitManager


class OrgUnitType(Option):
    level = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Org Unit Type"
        verbose_name_plural = "Org Unit Types"
        ordering = ["level"]


class OrgUnit(Model):
    code = models.CharField(max_length=20)
    name = models.CharField(max_length=255)

    type = models.ForeignKey(
        OrgUnitType,
        on_delete=models.SET_NULL,
        related_name="org_units",
        blank=True,
        null=True,
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        related_name="children",
        blank=True,
        null=True,
    )

    level = models.PositiveIntegerField(default=0)

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )

    objects = OrgUnitManager()

    class Meta:
        verbose_name = "Org Unit"
        verbose_name_plural = "Org Units"
        ordering = ["level", "name"]
        constraints = [
            models.UniqueConstraint(
                fields=["code", "type", "level"],
                name="uniq_org_unit_code",
            )
        ]
        indexes = [
            models.Index(fields=["parent", "level"]),
            models.Index(fields=["type", "level"]),
        ]

    def save(self, *args, **kwargs):
        self.code = self.code.upper()
        self.name = normalize(self.name)

        self.level = (
            type(self).objects.values_list(
                "level", flat=True
            ).get(pk=self.parent_id) + 1
            if self.parent_id
            else 0
        )

        super().save(*args, **kwargs)

    def get_ancestors(self):
        ancestors = []
        parent = self.parent

        while parent:
            ancestors.append(parent)
            parent = parent.parent

        return reversed(ancestors)

    def __str__(self):
        return self.name


class OrgUnitClosure(Model):
    ancestor = models.ForeignKey(
        OrgUnit,
        related_name="ancestor_links",
        on_delete=models.CASCADE,
    )

    descendant = models.ForeignKey(
        OrgUnit,
        related_name="descendant_links",
        on_delete=models.CASCADE,
    )

    depth = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Org Unit Closure"
        verbose_name_plural = "Org Unit Closures"

        constraints = [
            models.UniqueConstraint(
                fields=["ancestor", "descendant"],
                name="unique_org_closure_pair",
            )
        ]

        indexes = [
            models.Index(fields=["ancestor"]),
            models.Index(fields=["descendant"]),
        ]

    def __str__(self):
        return (
            f"{self.ancestor} → {self.descendant} "
            f"(depth={self.depth})"
        )
