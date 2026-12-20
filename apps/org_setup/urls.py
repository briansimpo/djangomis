from django.urls import path
from .apps import namespace
from . import views


app_name = namespace


urlpatterns = [
    path(
        "",
        views.HomeView.as_view(),
        name="home",
    ),
    path(
        "list/",
        views.OrgListView.as_view(),
        name="org_list",
    ),
    path(
        "structure/",
        views.OrgStructureView.as_view(),
        name="org_structure",
    ),
    path(
        "tree/",
        views.OrgTreeView.as_view(),
        name="org_tree",
    ),
    path(
        "units/add/",
        views.OrgUnitCreateView.as_view(),
        name="unit_add",
    ),
    path(
        "units/<uuid:pk>/",
        views.OrgUnitDetailView.as_view(),
        name="unit_detail",
    ),
    path(
        "units/<uuid:pk>/edit/",
        views.OrgUnitUpdateView.as_view(),
        name="unit_edit",
    ),
    path(
        "units/<uuid:pk>/move/",
        views.OrgUnitMoveView.as_view(),
        name="unit_move",
    ),
    path(
        "units/<uuid:pk>/delete/",
        views.OrgUnitDeleteView.as_view(),
        name="unit_delete",
    ),
]
