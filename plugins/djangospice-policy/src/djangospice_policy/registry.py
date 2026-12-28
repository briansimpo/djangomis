from collections.abc import Iterator

from .definitions import Policy
from .exceptions import (
    PolicyAlreadyRegistered,
    PolicyNotRegistered,
)


class PolicyRegistry:
    """
    Central registry of developer-defined Policy classes.

    The registry stores classes, not instances.
    """

    def __init__(self):
        self.policies = {}

    def register(self, policy_class: type[Policy]):
        if not isinstance(policy_class, type):
            raise TypeError("A Policy registration must be a class.")

        if not issubclass(policy_class, Policy):
            raise TypeError(
                f"{policy_class.__name__} must inherit from Policy."
            )

        name = policy_class.name

        if not isinstance(name, str) or not name.strip():
            raise ValueError(
                f"{policy_class.__name__} must define a valid name."
            )

        existing = self.policies.get(name)

        if existing is not None:
            if existing is policy_class:
                return policy_class

            raise PolicyAlreadyRegistered(
                f"A different Policy is already registered "
                f"with the name '{name}'."
            )

        self.policies[name] = policy_class
        return policy_class

    def unregister(self, policy):
        name = (
            policy.name
            if isinstance(policy, type) and issubclass(policy, Policy)
            else policy
        )

        if name not in self.policies:
            raise PolicyNotRegistered(
                f"Policy '{name}' is not registered."
            )

        del self.policies[name]

    def get(self, name):
        try:
            return self.policies[name]
        except KeyError:
            raise PolicyNotRegistered(
                f"Policy '{name}' is not registered."
            ) from None

    def contains(self, name):
        return name in self.policies

    def all(self):
        return tuple(self.policies.values())

    def names(self):
        return tuple(self.policies.keys())

    def clear(self):
        self.policies.clear()

    def __contains__(self, name):
        return self.contains(name)

    def __iter__(self) -> Iterator[type[Policy]]:
        return iter(self.policies.values())

    def __len__(self):
        return len(self.policies)


registry = PolicyRegistry()