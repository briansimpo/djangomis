from .exceptions import PolicyNotSatisfied
from .results import EvaluationResult


class PolicyFacade:
    """
    Public facade for the Djangospice Policy framework.
    """

    @staticmethod
    def evaluate(policy, *args, context=None, **kwargs ) -> EvaluationResult:
        """
        Evaluate a Policy and return its EvaluationResult.
        """
        from .engine import engine

        return engine.evaluate(
            policy, 
            *args, 
            context=context, 
            **kwargs
        )

    @classmethod
    def check(cls, policy, *args, context=None, **kwargs) -> bool:
        """
        Evaluate a Policy and return whether it passes.
        """
        result = cls.evaluate(
            policy,
            *args,
            context=context,
            **kwargs,
        )

        return result.is_passed

    @classmethod
    def require(cls, policy, *args, context=None, **kwargs) -> EvaluationResult:
        """
        Require a Policy to pass.

        Returns EvaluationResult on success.
        Raises PolicyNotSatisfied on failure.
        """
        result = cls.evaluate(
            policy,
            *args,
            context=context,
            **kwargs,
        )

        if not result.is_passed:
            raise PolicyNotSatisfied(
                policy=policy,
                result=result,
            )

        return result


policy = PolicyFacade()