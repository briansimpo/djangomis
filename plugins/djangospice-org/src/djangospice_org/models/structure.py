from django.db import models

from djangospice.db.models import Model, Option

from .querysets import OrgUnitManager


class OrgUnitType(Option):
    level = models.PositiveIntegerField(default=0)
    allow_children = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Organization Unit Type"
        verbose_name_plural = "Organization Unit Types"
        ordering = ["level", "name"]


class OrgUnit(Model):

    code = models.CharField(max_length=30, unique=True)
    name = models.CharField(max_length=255)

    type = models.ForeignKey(
        OrgUnitType,
        on_delete=models.SET_NULL,
        related_name="org_units",
        null=True,
        blank=True,
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.PROTECT,
        related_name="children",
        null=True,
        blank=True,
    )

    level = models.PositiveIntegerField(default=0)

    metadata = models.JSONField(
        default=dict,
        blank=True,
    )
    
    objects = OrgUnitManager()
    

    class Meta:
        verbose_name = "Organization Unit"
        verbose_name_plural = "Organization Units"
        ordering = ["level", "name"]
        indexes = [
            models.Index(fields=["parent"]),
            models.Index(fields=["type"]),
        ]

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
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
        on_delete=models.CASCADE,
        related_name="ancestor_links",
    )

    descendant = models.ForeignKey(
       OrgUnit,
        on_delete=models.CASCADE,
        related_name="descendant_links",
    )

    depth = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Organization Unit Closure"
        verbose_name_plural = "Organization Unit Closures"

        constraints = [
            models.UniqueConstraint(
                fields=["ancestor", "descendant"],
                name="unique_org_closure_pair",
            ),
            models.CheckConstraint(
                condition=models.Q(depth__gte=0),
                name="org_closure_nonnegative_depth",
            ),
        ]

        indexes = [
            models.Index(fields=["ancestor", "depth"]),
            models.Index(fields=["descendant", "depth"]),
        ]

    def __str__(self):
        return f"{self.ancestor} → {self.descendant} ({self.depth})"