
from .operation import Operation


def register_operation(operation_class: type[Operation]):
    """
    Register an Operation definition.
    """
    from .registry import operation_registry
    return operation_registry.register(operation_class)