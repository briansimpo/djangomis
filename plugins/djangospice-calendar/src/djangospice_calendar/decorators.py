
def register_operation(cls):
    """
    Register an Operation definition.
    """
    from .registry import operation_registry
    return operation_registry.register(cls)