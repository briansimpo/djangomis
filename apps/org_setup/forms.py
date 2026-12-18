from djangospice.forms import ModelForm
from djangospice.forms.inline import Inline

from .models.orgunits import OrgUnit, OrgUnitType


class OrgUnitForm(ModelForm):
    class Meta:
        model = OrgUnit
        fields = ["code", "name", "type",  "parent"]


class OrgUnitTypeForm(ModelForm):
    class Meta:
        model = OrgUnitType
        fields = ["code", "name"]
        inlines = [
            Inline(relation="org_unit", form=OrgUnitForm)
        ]
