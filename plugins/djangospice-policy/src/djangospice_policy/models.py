
from django.db import models
from django.db.models import Q

from djangospice.db.models import Model

from .constants import DefinitionType


class Policy(Model):
    """
    Registered, evaluatable Policy definition.
    """

    name = models.CharField(max_length=150, unique=True)
    label = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    is_enabled = models.BooleanField(default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Policy"
        verbose_name_plural = "Policies"

    def __str__(self):
        return self.label or self.name


class Condition(Model):
    """
    Registered atomic Condition definition.

    A Condition can be reused by multiple Policies.
    Its activation is global.
    """

    name = models.CharField(max_length=150, unique=True)
    label = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)

    configurable = models.BooleanField(default=False)
    is_enabled = models.BooleanField(default=True)

    class Meta:
        ordering = ("name",)
        verbose_name = "Condition"
        verbose_name_plural = "Conditions"

        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(configurable=True)
                    | Q(is_enabled=True)
                ),
                name="mandatory_condition_must_be_enabled",
            ),
        ]

    def save(self, *args, **kwargs):
        if not self.configurable:
            self.is_enabled = True

        super().save(*args, **kwargs)

    def __str__(self):
        return self.label or self.name


class PolicyComponent(Model):
    """
    Associates a Condition or another Policy with a parent Policy.

    Each component can occur only once within a parent Policy.
    """

    policy = models.ForeignKey(
        Policy,
        on_delete=models.CASCADE,
        related_name="components",
    )

    type = models.CharField(
        max_length=20,
        choices=DefinitionType.choices,
    )

    condition = models.ForeignKey(
        Condition,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="policy_components",
    )

    referenced_policy = models.ForeignKey(
        Policy,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="included_in",
    )

    position = models.PositiveIntegerField(default=0)

    is_enabled = models.BooleanField(default=True)

    class Meta:
        ordering = ("position",)
        verbose_name = "Policy Component"
        verbose_name_plural = "Policy Components"

        constraints = [
            models.CheckConstraint(
                condition=~Q(
                    type=DefinitionType.POLICY,
                    policy=models.F("referenced_policy"),
                ),
                name="policy_cannot_reference_itself",
            ),
            models.CheckConstraint(
                condition=(
                    Q(
                        type=DefinitionType.CONDITION,
                        condition__isnull=False,
                        referenced_policy__isnull=True,
                    )
                    |
                    Q(
                        type=DefinitionType.POLICY,
                        condition__isnull=True,
                        referenced_policy__isnull=False,
                    )
                ),
                name="policy_component_reference_valid",
            ),
            models.UniqueConstraint(
                fields=("policy", "condition"),
                condition=Q(type=DefinitionType.CONDITION),
                name="policy_condition_unique",
            ),
            models.UniqueConstraint(
                fields=("policy", "referenced_policy"),
                condition=Q(type=DefinitionType.POLICY),
                name="policy_nested_policy_unique",
            ),
        ]

        indexes = [
            models.Index(
                fields=("policy", "position"),
                name="policy_component_order_idx",
            ),
        ]

    def __str__(self):
        if self.type == DefinitionType.CONDITION:
            target = self.condition
        else:
            target = self.referenced_policy

        return f"{self.policy.name}: {target}"
