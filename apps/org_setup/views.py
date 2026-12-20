from django.views.generic import View, TemplateView
from djangospice.http.shortcuts import response
from djangospice.utils import get_template_name
from django.shortcuts import get_object_or_404
from djangospice.auth.mixins import StaffLoginRequired
from apps.org_setup.forms import OrgUnitForm, MoveOrgUnitForm
from apps.org_setup.models import OrgUnit
from .services import OrgUnitService
from apps.org_setup.apps import namespace


TREE_TEMPLATE = get_template_name("partials/org_tree.html", namespace)
DETAIL_TEMPLATE = get_template_name("partials/org_unit_detail.html", namespace)
FORM_TEMPLATE = get_template_name("partials/org_unit_form.html", namespace)
MOVE_TEMPLATE = get_template_name("partials/org_unit_move.html", namespace)
DELETE_TEMPLATE = get_template_name("partials/org_unit_delete.html", namespace)
DELETED_TEMPLATE = get_template_name("partials/org_unit_deleted.html", namespace)


class HomeView(StaffLoginRequired, TemplateView):
    template_name = get_template_name("home", namespace)


class OrgListView(StaffLoginRequired, TemplateView):
    template_name = get_template_name("list.html", namespace)


class OrgStructureView(StaffLoginRequired, TemplateView):

    template_name = get_template_name("structure", namespace)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        units = OrgUnitService.build_tree()
        context.update({
            "org_units": units,
            "search": "",
        })

        return context


class OrgUnitView(StaffLoginRequired, View):

    def get_unit(self, pk):
        return get_object_or_404(
            OrgUnit.objects.select_related("type", "parent"),
            pk=pk,
        )

    def render_detail(self, request, unit):
        return (
            response()
            .with_template(DETAIL_TEMPLATE)
            .with_context({"unit": unit})
            .trigger("orgTreeChanged")
            .trigger("closeOrgForm")
        )
        
    def render_form(self, request, form, *, title, submit_label, unit=None):
        return (
            response()
            .with_template(FORM_TEMPLATE)
            .with_context({
                "form": form,
                "unit": unit,
                "title": title,
                "submit_label": submit_label,
            })
        )


class OrgTreeView(StaffLoginRequired, TemplateView):

    template_name = TREE_TEMPLATE

    def get(self, request, *args, **kwargs):

        search = request.GET.get("q", "").strip()

        units = OrgUnitService.build_tree(search=search)

        return (
            response()
            .with_template(self.template_name)
            .with_context({
                "org_units": units,
                "search": search,
            })
        )


class OrgUnitDetailView(OrgUnitView):

    def get(self, request, pk, *args, **kwargs):

        unit = self.get_unit(pk)

        return (
            response()
            .with_template(DETAIL_TEMPLATE)
            .with_context({"unit": unit}) 
        )


class OrgUnitCreateView(OrgUnitView):

    def get_initial(self, request):

        parent_id = request.GET.get("parent_id")

        if not parent_id:
            return {}

        parent = get_object_or_404(
            OrgUnit,
            pk=parent_id,
        )

        return {"parent": parent}

    def get(self, request, *args, **kwargs):

        form = OrgUnitForm(
            initial=self.get_initial(request),
        )

        return self.render_form(
            request,
            form,
            title="Add Organizational Unit",
            submit_label="Create Unit",
        )

    def post(self, request, *args, **kwargs):

        form = OrgUnitForm(request.POST)

        if form.is_valid():

            data = form.cleaned_data

            unit = OrgUnitService.create_unit(
                code=data["code"],
                name=data["name"],
                unit_type=data["type"],
                parent=data.get("parent"),
                metadata=data.get("metadata"),
            )

            return self.render_detail(request, unit)

        return self.render_form(
            request,
            form,
            title="Add Organizational Unit",
            submit_label="Create Unit",
        )


class OrgUnitUpdateView(OrgUnitView):

    def get(self, request, pk, *args, **kwargs):

        unit = self.get_unit(pk)

        form = OrgUnitForm(instance=unit)

        return self.render_form(
            request,
            form,
            unit=unit,
            title="Edit Organizational Unit",
            submit_label="Save Changes",
        )

    def post(self, request, pk, *args, **kwargs):

        unit = self.get_unit(pk)

        try:

            form = OrgUnitForm(
                request.POST,
                instance=unit,
            )

            if form.is_valid():

                data = form.cleaned_data

                unit = OrgUnitService.update_unit(
                    unit,
                    code=data["code"],
                    name=data["name"],
                    unit_type=data["type"],
                    metadata=data.get("metadata"),
                )

                return self.render_detail(request, unit)

            return self.render_form(
                request,
                form,
                unit=unit,
                title="Edit Organizational Unit",
                submit_label="Save Changes",
            )

        except Exception as e:

            return (
                response()
                .with_template(DETAIL_TEMPLATE)
                .with_context({"unit": unit})
                .trigger("closeOrgForm")
                .error(str(e))
            )


class OrgUnitMoveView(OrgUnitView):

    def render_form(self, request, form, *, title, submit_label, unit=None):
        return (
            response()
            .with_template(MOVE_TEMPLATE)
            .with_context({
                "form": form,
                "unit": unit,
                "title": title,
                "submit_label": submit_label,
            })
        )

    def get(self, request, pk, *args, **kwargs):

        unit = self.get_unit(pk)

        form = MoveOrgUnitForm(unit=unit)

        return self.render_form(
            request,
            form,
            unit=unit,
            title="Move Organizational Unit",
            submit_label="Move Unit",
        )

    def post(self, request, pk, *args, **kwargs):

        unit: OrgUnit = self.get_unit(pk)

        try:

            form = MoveOrgUnitForm(
                request.POST,
                unit=unit,
            )

            if form.is_valid():

                new_parent = form.cleaned_data["parent"]

                OrgUnitService.move_unit(
                    unit=unit,
                    new_parent=new_parent,
                )

                unit.refresh_from_db()

                return self.render_detail(request, unit)

            return self.render_form(
                request,
                form,
                unit=unit,
                title="Move Organizational Unit",
                submit_label="Move Unit",
            )

        except Exception as e:

            return (
                response()
                .with_template(DETAIL_TEMPLATE)
                .with_context({"unit": unit})
                .trigger("closeOrgForm")
                .error(str(e))
            )


class OrgUnitDeleteView(OrgUnitView):

    def get(self, request, pk, *args, **kwargs):

        unit = self.get_unit(pk)    
        return ( 
            response()
            .with_template(DELETE_TEMPLATE)
            .with_context({"unit": unit}) 
        )

    def post(self, request, pk, *args, **kwargs):

        try:
            unit = self.get_unit(pk)

            OrgUnitService.delete_unit(unit)

            return ( 
                response()
                .render(DELETED_TEMPLATE)
                .trigger("orgTreeChanged")
                .trigger("closeOrgDelete") 
                .success("Unit deleted successfully")
            )
        except Exception as e:
            return (
                response()
                .with_template(DETAIL_TEMPLATE)
                .with_context({"unit": unit})
                .trigger("closeOrgDelete") 
                .error(str(e))
            )
