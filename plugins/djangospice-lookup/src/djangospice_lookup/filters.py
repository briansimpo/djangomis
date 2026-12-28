import django_filters

from django.db import models

from .fields import LookupChoiceField, LookupMultipleChoiceField


class LookupChoiceFilter(django_filters.ModelChoiceFilter):
    field_class = LookupChoiceField


class LookupMultipleChoiceFilter(django_filters.ModelMultipleChoiceFilter):
    field_class = LookupMultipleChoiceField


class FilterSet(django_filters.FilterSet):

    @classmethod
    def filter_for_lookup(cls, field, lookup_type):

        filter_class, params = super().filter_for_lookup(
            field,
            lookup_type,
        )

        if isinstance(field, models.ManyToManyField):
            filter_class = LookupMultipleChoiceFilter

        elif isinstance(
            field,
            (models.ForeignKey, models.OneToOneField),
        ):
            filter_class = LookupChoiceFilter

        return filter_class, params