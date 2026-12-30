from djangospice.widget import widget
from djangospice.utils import safe_reverse

from djangospice_table.widget import TableWidget
from djangospice_table.decorators import row_action

from .models.structure import OrgUnit
from .apps import namespace


@widget
class OrgUnitTable(TableWidget):  
    model = OrgUnit
    fields = ("code", "name", "type", "parent", "level")
    filter_fields = ("type", "parent")
    search_fields = ("code", "name")

    login_required = True
    staff_required = True


    def get_row_url(self):
        return safe_reverse(
            view_name="unit_edit",
            app_name=namespace,
            placeholder=True,
        )
            
    @row_action(
        label="Add Unit",
        icon="fa-solid fa-plus",
        order=1,
    )
    def add_unit(self):
        selected_id = self.get_selected_row()
        url = safe_reverse(view_name="unit_edit", app_name=namespace, args=[selected_id])
        return self.navigate_to(url)

    @row_action(
        label="Edit Unit",
        icon="fa-solid fa-pen",
        order=2,
        on_click="document.getElementById('org-form-modal').showModal()"
    )
    def edit_unit(self):
        selected_id = self.get_selected_row()
        url = safe_reverse(view_name="unit_edit", app_name=namespace, args=[selected_id])
        return self.navigate_to(url, target="#org-form-container")

    @row_action(
        label="Delete Unit",
        icon="fa-solid fa-trash",
        order=3,
        style="danger",
        is_danger=True,
        confirm="Delete this organizational unit?",
    )
    def delete_unit(self):
        selected_id = self.get_selected_row()
        return self.response(selected_id)
    
