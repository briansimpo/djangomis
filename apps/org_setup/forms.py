from django import forms
from djangospice.forms import ModelForm
from djangospice.forms.inline import Inline

from .models.orgunits import OrgUnit, OrgUnitType


class OrgUnitForm(ModelForm):
    class Meta:
        model = OrgUnit
        fields = ["code", "name", "type",  "parent"]

    def __init__(self, *args, **kwargs):

        super().__init__(*args, **kwargs)

        queryset = OrgUnit.objects.select_related("type").all()

        if self.instance.pk:

            excluded = {self.instance.pk}
            frontier = {self.instance.pk}

            while frontier:

                children = set(
                    OrgUnit.objects.filter(
                        parent_id__in=frontier
                    ).values_list("pk", flat=True)
                )

                children -= excluded

                excluded.update(children)
                frontier = children

            queryset = queryset.exclude(pk__in=excluded)

        self.fields["parent"].queryset = queryset

    def clean_parent(self):

        parent = self.cleaned_data.get("parent")

        if not parent or not self.instance.pk:
            return parent

        if parent.pk == self.instance.pk:
            raise forms.ValidationError(
                "An organizational unit cannot be its own parent."
            )

        return parent


class OrgUnitTypeForm(ModelForm):
    class Meta:
        model = OrgUnitType
        fields = ["code", "name"]
        inlines = [
            Inline(relation="org_unit", form=OrgUnitForm)
        ]
