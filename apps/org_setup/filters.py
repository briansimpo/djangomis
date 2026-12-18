from djangospice.filters import FilterSet
from .models import OrgUnit


class OrgUnitFilter(FilterSet):
    
    class Meta:
        model = OrgUnit
        fields = ["type", "parent"]  
