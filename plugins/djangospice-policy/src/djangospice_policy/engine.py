
from djangospice.container import injector

from .constants import DefinitionType, EvaluationStatus, Match
from .context import Context
from .definitions import Condition, Policy
from .exceptions import (
    ConfigurationError,
    PolicyDisabled,
)
from .models import PolicyComponent
from .results import PolicyResult, ConditionResult


class PolicyEngine:
    """
    Evaluates registered Policies and their components.

    Python definitions control business logic and composition.
    Database records control administrative activation.
    """

    def evaluate(self, policy, *args, context=None, **kwargs):
        """
        Evaluate a Policy class or instance.

        Constructor arguments are accepted when a Policy class
        is supplied. The evaluation context is shared by all
        components in the evaluation tree.
        """

        if isinstance(policy, type):
            if not issubclass(policy, Policy):
                raise TypeError("Expected a Policy class.")

            policy = policy(*args, **kwargs)

        elif args or kwargs:
            raise TypeError(
                "Constructor arguments can only be supplied "
                "when passing a Policy class."
            )

        if not isinstance(policy, Policy):
            raise TypeError(
                "Expected a Policy instance or class."
            )

        if context is None:
            context = policy.get_context()

        if not isinstance(context, Context):
            raise TypeError(
                "context must be a Context instance."
            )

        from .synchronizer import synchronize_policy

        policy_record = synchronize_policy(type(policy))

        if not policy_record.is_enabled:
            raise PolicyDisabled(
                f"Policy '{policy.name}' is disabled."
            )

        return self._evaluate_policy(
            policy,
            policy_record,
            context,
        )

    def _evaluate_policy(self, policy, policy_record, context):
        definitions = tuple(policy.components or ())

        # A Policy without components is atomic.
        if not definitions:
            return self._evaluate_atomic_policy(
                policy,
                context,
            )

        component_records = self._get_component_records(
            policy_record
        )

        results = []

        for definition_class in definitions:
            self._validate_component_class(definition_class)

            key = (
                definition_class.type,
                definition_class.name,
            )

            record = component_records.get(key)

            if record is None:
                raise ConfigurationError(
                    f"Component '{definition_class.name}' "
                    f"is not configured under Policy '{policy.name}'."
                )

            if not record.is_enabled:
                results.append(
                    self._skipped_result(
                        definition_class,
                        "Component disabled in this Policy.",
                    )
                )
                continue

            # Instantiate only after checking component activation.
            component = injector.instantiate(
                definition_class,
                context=context,
            )

            if isinstance(component, Condition):
                result = self._evaluate_condition(
                    component,
                    record,
                    context,
                )

            elif isinstance(component, Policy):
                result = self._evaluate_nested_policy(
                    component,
                    record,
                    context,
                )

            else:
                raise ConfigurationError(
                    f"Unsupported component: {definition_class!r}."
                )

            results.append(result)

            if (
                policy.match == Match.ALL
                and result.status == EvaluationStatus.FAILED
            ):
                return self._policy_result(
                    policy,
                    False,
                    results,
                )

            if (
                policy.match == Match.ANY
                and result.status == EvaluationStatus.PASSED
            ):
                return self._policy_result(
                    policy,
                    True,
                    results,
                )

        active_results = [
            result
            for result in results
            if result.status != EvaluationStatus.SKIPPED
        ]

        # Fail closed when every component was skipped.
        if not active_results:
            return self._policy_result(
                policy,
                False,
                results,
            )

        passed = (
            all(
                result.status == EvaluationStatus.PASSED
                for result in active_results
            )
            if policy.match == Match.ALL
            else any(
                result.status == EvaluationStatus.PASSED
                for result in active_results
            )
        )

        return self._policy_result(
            policy,
            passed,
            results,
        )

    def _evaluate_atomic_policy(self, policy, context):
        passed = bool(policy.evaluate(context))

        return self._policy_result(
            policy,
            passed,
            (),
        )

    def _evaluate_condition(self, condition, component_record, context ):
        condition_record = component_record.condition

        if condition_record is None:
            raise ConfigurationError(
                f"Condition '{condition.name}' has no database configuration."
            )

        if condition_record.configurable != condition.configurable:
            raise ConfigurationError(
                f"Configuration mismatch for Condition '{condition.name}'."
            )

        if (
            condition.configurable
            and not condition_record.is_enabled
        ):
            return self._skipped_result(
                type(condition),
                "Condition globally disabled.",
            )

        passed = bool(condition.evaluate(context))

        return ConditionResult(
            name=condition.name,
            label=condition_record.label or condition.label,
            status=(
                EvaluationStatus.PASSED
                if passed
                else EvaluationStatus.FAILED
            ),
        )

    def _evaluate_nested_policy(self, policy, component_record, context):
        referenced = component_record.referenced_policy

        if referenced is None:
            raise ConfigurationError(
                f"Nested Policy '{policy.name}' has no database reference."
            )

        if referenced.name != policy.name:
            raise ConfigurationError(
                f"Nested Policy reference mismatch: expected "
                f"'{policy.name}', found '{referenced.name}'."
            )

        # Nested Policies inherit their parent's evaluation.
        # Their standalone is_enabled flag does not apply here.
        return self._evaluate_policy(
            policy,
            referenced,
            context,
        )

    @staticmethod
    def _validate_component_class(definition_class):
        if not isinstance(definition_class, type):
            raise ConfigurationError(
                f"Policy components must be classes: "
                f"{definition_class!r}."
            )

        if not issubclass(definition_class, (Condition, Policy)):
            raise ConfigurationError(
                f"Unsupported component class: "
                f"{definition_class!r}."
            )

    @staticmethod
    def _get_component_records(policy_record):
        records = (
            PolicyComponent.objects
            .filter(policy=policy_record)
            .select_related(
                "condition",
                "referenced_policy",
            )
        )

        result = {}

        for record in records:
            if record.type == DefinitionType.CONDITION:
                if record.condition is None:
                    raise ConfigurationError(
                        "Condition component has no Condition reference."
                    )

                key = (
                    DefinitionType.CONDITION,
                    record.condition.name,
                )

            elif record.type == DefinitionType.POLICY:
                if record.referenced_policy is None:
                    raise ConfigurationError(
                        "Policy component has no Policy reference."
                    )

                key = (
                    DefinitionType.POLICY,
                    record.referenced_policy.name,
                )

            else:
                raise ConfigurationError(
                    f"Unsupported component type: {record.type}."
                )

            if key in result:
                raise ConfigurationError(
                    f"Duplicate component configuration: {key[1]}."
                )

            result[key] = record

        return result

    @staticmethod
    def _skipped_result(definition, message):
        result_class = (
            ConditionResult
            if issubclass(definition, Condition)
            else PolicyResult
        )

        return result_class(
            name=definition.name,
            label=definition.label,
            status=EvaluationStatus.SKIPPED,
            message=message,
        )

    @staticmethod
    def _policy_result(policy, passed, children):
        return PolicyResult(
            name=policy.name,
            label=policy.label,
            status=(
                EvaluationStatus.PASSED
                if passed
                else EvaluationStatus.FAILED
            ),
            children=tuple(children),
        )


engine = PolicyEngine()
