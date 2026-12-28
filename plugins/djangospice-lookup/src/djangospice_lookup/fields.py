from django import forms

from .widget import LookupWidget


class LookupChoiceField(forms.ModelChoiceField):
    widget = LookupWidget

    def __init__(
        self,
        queryset=None,
        *,
        model=None,
        placeholder="Select...",
        search_placeholder="Search...",
        depends_on=None,
        **kwargs,
    ):
        # Remove django-filter-specific arguments.
        kwargs.pop("null_label", None)
        kwargs.pop("null_value", None)

        widget = kwargs.pop("widget", None)

        if widget is None:
            widget = LookupWidget(
                queryset=queryset,
                model=model,
                placeholder=placeholder,
                search_placeholder=search_placeholder,
                depends_on=depends_on,
            )

        queryset=(
            queryset
            if queryset is not None
            else model._default_manager.all()
        )

        super().__init__(
            queryset=queryset,
            widget=widget,
            **kwargs,
        )


class LookupMultipleChoiceField(forms.ModelMultipleChoiceField):
    widget = LookupWidget

    def __init__(
        self,
        queryset=None,
        *,
        model=None,
        placeholder="Select...",
        search_placeholder="Search...",
        depends_on=None,
        **kwargs,
    ):
        kwargs.pop("null_label", None)
        kwargs.pop("null_value", None)
        kwargs.pop("empty_label", None)
        
        widget = kwargs.pop("widget", None)

        if widget is None:
            widget = LookupWidget(
                queryset=queryset,
                model=model,
                placeholder=placeholder,
                search_placeholder=search_placeholder,
                depends_on=depends_on,
                multi_select=True,
            )

        queryset=(
            queryset
            if queryset is not None
            else model._default_manager.all()
        )

        super().__init__(
            queryset=queryset,
            widget=widget,
            **kwargs,
        )

