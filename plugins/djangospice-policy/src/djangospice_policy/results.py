
from dataclasses import dataclass, field
from typing import Optional, Tuple

from .constants import EvaluationStatus, DefinitionType


@dataclass(frozen=True)
class EvaluationResult:
    """
    Result of evaluating a Condition or Policy.

    Policy results can contain nested component results.
    """

    name: str
    label: str
    type: str
    status: str

    message: str = ""

    children: Tuple["EvaluationResult", ...] = field(
        default_factory=tuple
    )

    @property
    def passed(self) -> Optional[bool]:
        if self.is_passed:
            return True

        if self.is_failed:
            return False

        return None

    @property
    def is_passed(self):
        return self.status == EvaluationStatus.PASSED

    @property
    def is_failed(self):
        return self.status == EvaluationStatus.FAILED

    @property
    def is_skipped(self):
        return self.status == EvaluationStatus.SKIPPED

    @property
    def is_error(self):
        return self.status == EvaluationStatus.ERROR

    @property
    def has_children(self):
        return bool(self.children)

    @classmethod
    def success(cls, name, label, type, message="", children=()):
        return cls(
            name=name,
            label=label,
            type=type,
            status=EvaluationStatus.PASSED,
            message=message,
            children=tuple(children),
        )

    @classmethod
    def failure(cls, name, label, type, message="", children=()):
        return cls(
            name=name,
            label=label,
            type=type,
            status=EvaluationStatus.FAILED,
            message=message,
            children=tuple(children),
        )

    @classmethod
    def skip(cls, name, label, type, message=""):
        return cls(
            name=name,
            label=label,
            type=type,
            status=EvaluationStatus.SKIPPED,
            message=message,
        )

    @classmethod
    def error_result(cls, name, label, type, message=""):
        return cls(
            name=name,
            label=label,
            type=type,
            status=EvaluationStatus.ERROR,
            message=message,
        )


@dataclass(frozen=True)
class PolicyResult(EvaluationResult):
    """
    Result specifically representing a Policy evaluation.
    """

    type: str = field(
        default=DefinitionType.POLICY,
        init=False,
    )


@dataclass(frozen=True)
class ConditionResult(EvaluationResult):
    """
    Result specifically representing a Condition evaluation.
    """

    type: str = field(
        default=DefinitionType.CONDITION,
        init=False,
    )
