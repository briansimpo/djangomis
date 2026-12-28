from django import forms

from djangospice_forms import ModelForm
from djangospice_lookup import LookupChoiceField

from .models import OrgUnit


class OrgUnitForm(ModelForm):
    class Meta:
        model = OrgUnit
        fields = ["code", "name", "type",  "parent"]
        widgets = {
            "parent": forms.HiddenInput(),
        }


class MoveOrgUnitForm(forms.Form):

    parent = LookupChoiceField(
        queryset=OrgUnit.objects.all(),
        required=False,
        empty_label="Select a root position",
        label="Move under",
    )

    def __init__(self, *args, unit, **kwargs):

        super().__init__(*args, **kwargs)

        self.unit = unit

        excluded = {unit.pk}
        frontier = {unit.pk}

        while frontier:

            children = set(
                OrgUnit.objects.filter(
                    parent_id__in=frontier
                ).values_list("pk", flat=True)
            )

            children -= excluded
            excluded.update(children)
            frontier = children

        self.fields["parent"].queryset = (
            OrgUnit.objects
            .select_related("type")
            .exclude(pk__in=excluded)
        )

        if not self.is_bound:
            self.initial["parent"] = unit.parent_id