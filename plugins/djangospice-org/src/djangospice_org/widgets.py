from djangospice.exec import Button
from djangospice.widget import widget, post
from djangospice_table.widget import TableWidget
from djangospice_table.decorators import row_action, bulk_action

from .models.structure import OrgUnit
    

@widget
class OrgUnitTable(TableWidget):  
    model = OrgUnit
    fields = ("code", "name", "type", "parent", "level")
    filter_fields = ("type", "parent")
    search_fields = ("code", "name")

    login_required = True
    staff_required = True

    # row_actions = (
    #     Button(
    #         name="add_unit",
    #         label="Add Unit",
    #         icon="fa-solid fa-plus",
    #         order=1,
    #         callback="add_unit",
    #         params={"parent_id": "{id}"},
    #     ),

    #     Button(
    #         name="edit_unit",
    #         label="Edit Unit",
    #         icon="fa-solid fa-pen",
    #         order=2,
    #         callback="edit_unit",
    #         params={"id": "{id}"},
    #     ),

    #     Button(
    #         name="delete_unit",
    #         label="Delete Unit",
    #         icon="fa-solid fa-trash",
    #         order=3,
    #         style="danger",
    #         is_danger=True,
    #         callback="delete_unit",
    #         params={"id": "{id}"},
    #         hx_confirm="Delete this organizational unit?",
    #     )

    # )

    # bulk_actions = (
    #     Button(
    #         name="delete_all",
    #         label="Delete Selected",
    #         icon="fa-solid fa-trash",
    #         style="danger",
    #         is_danger=True,
    #         callback="delete_selected",
    #     ),
    # )


    # @row_action(params={"id": "{id}"})
    # def add_unit(self):
    #     selected_id = self.get_value("parent_id")
    #     return self.response(selected_id)

    # @row_action(params={"id": "{id}"})
    # def edit_unit(self):
    #     selected_id = self.get_selected_row()
    #     return self.response(selected_id)

    # @row_action(params={"id": "{id}"})
    # def delete_unit(self):
    #     selected_id = self.get_selected_row()
    #     return self.response(selected_id)

    # @bulk_action
    # def delete_selected(self):
    #     selected_ids = self.get_selected_rows()
    #     return self.response(selected_ids)
        