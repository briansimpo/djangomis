from djangospice.table import Table

from apps.org_setup.models import OrgUnit

class OrgUnitTable(Table):

    class Meta:
        model = OrgUnit
        fields = ["code", "name", "type", "parent", "level"]