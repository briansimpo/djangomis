
class PolicyError(Exception):
    """Base exception for the Policy application."""


class PolicyNotRegistered(PolicyError):
    """Raised when a Policy definition is not registered."""


class PolicyAlreadyRegistered(PolicyError):
    """Raised when a different Policy uses an existing name."""


class PolicyDisabled(PolicyError):
    def __init__(self, policy):
        self.policy = policy
        super().__init__(
            f"Policy '{policy.label}' is disabled."
        )


class PolicyNotSatisfied(PolicyError):
    def __init__(self, policy, result):
        self.policy = policy
        self.result = result

        super().__init__(
            f"Policy '{policy.label}' was not satisfied."
        )

class ConditionError(PolicyError):
    """Base exception for condition-related errors."""


class ConfigurationError(ConditionError):
    """Raised when a condition tree is incorrectly configured."""


class EvaluationError(ConditionError):
    """Raised when a condition cannot be evaluated."""

    def __init__(self, condition, original=None):
        self.condition = condition
        self.original = original

        message = f"Evaluation failed for condition: {condition}"

        if original is not None:
            message = f"{message}. {original}"

        super().__init__(message)


class ConditionCycleError(ConfigurationError):
    """Raised when a recursive condition dependency is detected."""


class MaximumEvaluationDepthExceeded(ConfigurationError):
    """Raised when the configured nesting depth is exceeded."""


class MaximumConditionCountExceeded(ConfigurationError):
    """Raised when an evaluation exceeds its condition limit."""

