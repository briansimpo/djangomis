from djangospice_policy import Condition, Policy, register_policy


class IsStudent(Condition):

    def evaluate(self, context):
        return True


class HasPaidFees(Condition):

    configurable = True

    def evaluate(self, context):
        return True


@register_policy
class RegistrationPolicy(Policy):

    components = (
        IsStudent,
        HasPaidFees
    )

