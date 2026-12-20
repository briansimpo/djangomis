from django import forms
from djangospice.forms import ModelForm
from djangospice.forms.fields import LookupChoiceField
from djangospice.forms.inline import Inline

from .models.orgunits import OrgUnit, OrgUnitType


class OrgUnitForm(ModelForm):
    class Meta:
        model = OrgUnit
        fields = ["code", "name", "type",  "parent"]
        widgets = {
            "parent": forms.HiddenInput(),
        }


class OrgUnitTypeForm(ModelForm):
    class Meta:
        model = OrgUnitType
        fields = ["code", "name"]
        inlines = [
            Inline(relation="org_unit", form=OrgUnitForm)
        ]


class MoveOrgUnitForm(forms.Form):

    parent = LookupChoiceField(
        queryset=OrgUnit.objects.none(),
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