from abc import ABC
from typing import ClassVar, Tuple, Type

from slugify import slugify
from django.utils.text import camel_case_to_spaces

from djangospice.core.formatting import snake_case
from djangospice.container import injector

from .context import Context
from .constants import DefinitionType, Match


class Definition(ABC):
    """
    Base class for registered Policy and Condition definitions.
    """

    type: ClassVar[str] = None

    name: ClassVar[str] = None
    label: ClassVar[str] = None
    description: ClassVar[str] = ""
    configurable: ClassVar[bool] = False

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        if cls.__dict__.get("name") is None:
            cls.name = cls._resolve_name()

        if cls.__dict__.get("label") is None:
            cls.label = cls._resolve_label()

    @classmethod
    def _class_name(cls):
        return cls.__name__

    @classmethod
    def _resolve_label(cls):
        return camel_case_to_spaces(
            cls._class_name()
        ).title()

    @classmethod
    def _resolve_name(cls):
        return slugify(
            snake_case(cls._class_name()),
            separator="_",
        )

    def evaluate(self, context: Context):
        raise NotImplementedError(
            f"{self.__class__.__name__} must implement evaluate()."
        )


class Condition(Definition):
    """
    Atomic evaluatable condition.
    """

    type: ClassVar[str] = DefinitionType.CONDITION


class Policy(Definition):
    """
    An evaluatable Policy that may be atomic or composite.
    """

    type: ClassVar[str] = DefinitionType.POLICY

    match: ClassVar[str] = Match.ALL
    components: ClassVar[Tuple[Type[Definition], ...]] = ()

    def get_context(self):
        return Context()

    def get_components(self, context=None):
        """
        Instantiate declared components using the global injector.
        """
        context = context or self.get_context()

        return injector.instantiate_many(
            self.components,
            context=context,
        )