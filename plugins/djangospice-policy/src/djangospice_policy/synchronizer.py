from dataclasses import dataclass, field

from django.db import transaction

from .constants import DefinitionType
from .definitions import Policy, Condition
from .exceptions import (
    ConfigurationError,
    MaximumEvaluationDepthExceeded,
)
from .models import (
    Policy as PolicyRecord,
    Condition as ConditionRecord,
    PolicyComponent as ComponentRecord,
)


DEFAULT_MAX_DEPTH = 30


@dataclass
class DefinitionRegistry:
    policies: dict = field(default_factory=dict)
    conditions: dict = field(default_factory=dict)

    def get_policies(self):
        return list(self.policies.values())

    def get_conditions(self):
        return list(self.conditions.values())

    def get_policy_count(self):
        return len(self.policies)

    def get_condition_count(self):
        return len(self.conditions)

    def get_total(self):
        return self.get_policy_count() + self.get_condition_count()


class PolicySynchronizer:
    """
    Synchronizes Python Policy definitions with the database.

    Python definitions control:
        - Definition existence
        - Names, labels and descriptions
        - Policy composition
        - Component ordering

    Database configuration controls:
        - Policy activation
        - Configurable Condition activation
        - Component activation
    """

    def __init__(self, max_depth=DEFAULT_MAX_DEPTH):
        self.max_depth = max_depth

    @transaction.atomic
    def synchronize_policies(self, policies):
        """
        Synchronize all supplied root Policies and their dependencies.

        Definitions not reachable from the supplied roots are removed.
        """
        registry = self._discover(policies)

        self._synchronize_registry(registry)
        self._prune_registry(registry)

        return registry

    @transaction.atomic
    def synchronize_policy(self, policy):
        """
        Synchronize one Policy and all its nested definitions.

        Does not prune unrelated definitions.
        """
        registry = self._discover([policy])

        self._synchronize_registry(registry)

        return PolicyRecord.objects.get(name=policy.name)

    # ---------------------------------------------------------
    # Discovery
    # ---------------------------------------------------------

    def _discover(self, policies):
        registry = DefinitionRegistry()

        for policy in policies:
            self._discover_policy(
                policy=policy,
                registry=registry,
                stack=[],
                depth=1,
            )

        return registry

    def _discover_policy(self, policy, registry, stack, depth):
        if not isinstance(policy, type) or not issubclass(policy, Policy):
            raise TypeError("Expected a Policy class.")

        if depth > self.max_depth:
            raise MaximumEvaluationDepthExceeded()

        if policy.name in stack:
            raise ConfigurationError(
                "Circular Policy dependency detected: "
                f"{' -> '.join(stack + [policy.name])}"
            )

        existing = registry.policies.get(policy.name)

        if existing is not None:
            if existing is not policy:
                raise ConfigurationError(
                    f"Multiple Policy definitions use the name "
                    f"'{policy.name}'."
                )
            return

        registry.policies[policy.name] = policy

        components = tuple(policy.components or ())

        self._validate_components(policy, components)

        for definition in components:
            if issubclass(definition, Condition):
                self._register_condition(definition, registry)
            else:
                self._discover_policy(
                    policy=definition,
                    registry=registry,
                    stack=stack + [policy.name],
                    depth=depth + 1,
                )

    @staticmethod
    def _register_condition(definition, registry):
        existing = registry.conditions.get(definition.name)

        if existing is not None and existing is not definition:
            raise ConfigurationError(
                f"Multiple Condition definitions use the name "
                f"'{definition.name}'."
            )

        registry.conditions[definition.name] = definition

    # ---------------------------------------------------------
    # Synchronization
    # ---------------------------------------------------------

    def _synchronize_registry(self, registry):
        for definition in registry.get_policies():
            self._synchronize_policy_record(definition)

        for definition in registry.get_conditions():
            self._synchronize_condition_record(definition)

        for definition in registry.get_policies():
            self._synchronize_policy_components(definition)

    @staticmethod
    def _synchronize_policy_record(definition):
        record, _ = PolicyRecord.objects.get_or_create(
            name=definition.name,
            defaults={
                "label": definition.label,
                "description": definition.description,
            },
        )

        fields = []

        if record.label != definition.label:
            record.label = definition.label
            fields.append("label")

        if record.description != definition.description:
            record.description = definition.description
            fields.append("description")

        if fields:
            record.save(update_fields=fields)

        return record

    @staticmethod
    def _synchronize_condition_record(definition):
        record, _ = ConditionRecord.objects.get_or_create(
            name=definition.name,
            defaults={
                "label": definition.label,
                "description": definition.description,
                "configurable": definition.configurable,
            },
        )

        fields = []

        if record.label != definition.label:
            record.label = definition.label
            fields.append("label")

        if record.description != definition.description:
            record.description = definition.description
            fields.append("description")

        if record.configurable != definition.configurable:
            record.configurable = definition.configurable
            fields.append("configurable")

        # Non-configurable Conditions cannot be disabled.
        if not definition.configurable and not record.is_enabled:
            record.is_enabled = True
            fields.append("is_enabled")

        if fields:
            record.save(update_fields=fields)

        return record

    # ---------------------------------------------------------
    # Component synchronization
    # ---------------------------------------------------------

    def _synchronize_policy_components(self, definition):
        policy_record = PolicyRecord.objects.get(
            name=definition.name
        )

        components = tuple(definition.components or ())
        synchronized_ids = []

        for position, component_definition in enumerate(components):
            if issubclass(component_definition, Condition):
                component = self._synchronize_condition_component(
                    policy_record,
                    component_definition,
                    position,
                )
            else:
                component = self._synchronize_nested_policy_component(
                    policy_record,
                    component_definition,
                    position,
                )

            synchronized_ids.append(component.pk)

        policy_record.components.exclude(
            pk__in=synchronized_ids
        ).delete()

    @staticmethod
    def _synchronize_condition_component(
        policy_record,
        definition,
        position,
    ):
        condition_record = ConditionRecord.objects.get(
            name=definition.name
        )

        component, _ = ComponentRecord.objects.get_or_create(
            policy=policy_record,
            type=DefinitionType.CONDITION,
            condition=condition_record,
            defaults={
                "referenced_policy": None,
                "position": position,
            },
        )

        PolicySynchronizer._update_position(component, position)

        return component

    @staticmethod
    def _synchronize_nested_policy_component(
        policy_record,
        definition,
        position,
    ):
        nested_record = PolicyRecord.objects.get(
            name=definition.name
        )

        component, _ = ComponentRecord.objects.get_or_create(
            policy=policy_record,
            type=DefinitionType.POLICY,
            referenced_policy=nested_record,
            defaults={
                "condition": None,
                "position": position,
            },
        )

        PolicySynchronizer._update_position(component, position)

        return component

    @staticmethod
    def _update_position(component, position):
        if component.position != position:
            component.position = position
            component.save(update_fields=["position"])

    # ---------------------------------------------------------
    # Pruning
    # ---------------------------------------------------------

    @staticmethod
    def _prune_registry(registry):
        policy_names = tuple(registry.policies)
        condition_names = tuple(registry.conditions)

        ComponentRecord.objects.exclude(
            policy__name__in=policy_names
        ).delete()

        ComponentRecord.objects.filter(
            condition__isnull=False
        ).exclude(
            condition__name__in=condition_names
        ).delete()

        ComponentRecord.objects.filter(
            referenced_policy__isnull=False
        ).exclude(
            referenced_policy__name__in=policy_names
        ).delete()

        PolicyRecord.objects.exclude(
            name__in=policy_names
        ).delete()

        ConditionRecord.objects.exclude(
            name__in=condition_names
        ).delete()

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    @staticmethod
    def _validate_components(policy, components):
        seen = set()

        for definition in components:
            if not isinstance(definition, type):
                raise ConfigurationError(
                    f"Invalid component in Policy '{policy.name}'. "
                    f"Expected a definition class, got "
                    f"'{type(definition).__name__}'."
                )

            if not issubclass(definition, (Condition, Policy)):
                raise ConfigurationError(
                    f"Invalid component in Policy '{policy.name}'. "
                    f"Expected Condition or Policy, got "
                    f"'{definition.__name__}'."
                )

            identity = (definition.type, definition.name)

            if identity in seen:
                raise ConfigurationError(
                    f"Policy '{policy.name}' contains duplicate "
                    f"component '{definition.name}'."
                )

            seen.add(identity)


synchronizer = PolicySynchronizer()


def synchronize_policies(policies):
    return synchronizer.synchronize_policies(policies)


def synchronize_policy(policy):
    return synchronizer.synchronize_policy(policy)
