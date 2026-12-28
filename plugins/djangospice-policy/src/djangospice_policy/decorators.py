from .registry import registry
from .definitions import Policy


def register_policy(policy_class: type[Policy]):
    return registry.register(policy_class)

