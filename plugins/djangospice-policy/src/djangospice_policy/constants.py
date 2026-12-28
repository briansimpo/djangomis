
from django.db import models

class Match(models.TextChoices):
    ALL = "all", "All"
    ANY = "any", "Any"


class DefinitionType(models.TextChoices):
    POLICY = "policy", "Policy"
    CONDITION = "condition", "Condition"


class EvaluationStatus(models.TextChoices):
    PASSED = "passed", "Passed"
    FAILED = "failed", "Failed"
    SKIPPED = "skipped", "Skipped"
    ERROR = "error", "Error"