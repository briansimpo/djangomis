from django.db import transaction
from django.db.models import IntegerField, OuterRef, QuerySet, Subquery
from djangospice_org.models import OrgUnit, OrgUnitClosure

from .org_unit_closure_service import OrgUnitClosureService


class OrgUnitService:


    @classmethod
    @transaction.atomic
    def create_unit(cls, *, code: str, name: str, unit_type, parent: OrgUnit | None = None, metadata: dict | None = None) -> OrgUnit:

        unit = OrgUnit(
            code=code,
            name=name,
            type=unit_type,
            parent=parent,
            metadata=metadata or {},
        )

        unit.save()

        OrgUnitClosureService.create_node(unit)

        return unit

    @classmethod
    @transaction.atomic
    def update_unit(cls, unit: OrgUnit, *, code: str, name: str, unit_type, parent: OrgUnit | None = None, metadata: dict | None = None ) -> OrgUnit:

        OrgUnitClosureService.move_node(unit, parent)

        unit.code = code
        unit.name = name
        unit.type = unit_type
        unit.metadata = metadata or {}

        unit.save()

        return unit

    @classmethod
    @transaction.atomic
    def move_unit(cls, unit: OrgUnit, new_parent: OrgUnit | None) -> OrgUnit:
        OrgUnitClosureService.move_node(unit, new_parent)
        return unit

    @classmethod
    @transaction.atomic
    def delete_unit(cls, unit: OrgUnit) -> None:
        OrgUnitClosureService.delete_node(unit)

    @classmethod
    def get_children(cls, unit: OrgUnit) -> QuerySet[OrgUnit]:

        paths = OrgUnitClosure.objects.filter(
            ancestor=unit,
            depth=1,
        )

        return (
            OrgUnit.objects
            .filter(pk__in=paths.values("descendant_id"))
            .select_related("type", "parent")
            .order_by("name")
        )

    @classmethod
    def get_descendants(cls, unit: OrgUnit, include_self: bool = False) -> QuerySet[OrgUnit]:
        """
        Returns all descendants of an organizational unit.

        Ordered by hierarchy depth, then name.
        """

        paths = OrgUnitClosure.objects.filter(ancestor=unit)

        if not include_self:
            paths = paths.filter(depth__gt=0)

        depth_query = (
            OrgUnitClosure.objects
            .filter(
                ancestor=unit,
                descendant_id=OuterRef("pk"),
            )
            .values("depth")[:1]
        )

        return (
            OrgUnit.objects
            .filter(pk__in=paths.values("descendant_id"))
            .select_related("type", "parent")
            .annotate(
                tree_depth=Subquery(
                    depth_query,
                    output_field=IntegerField(),
                )
            )
            .order_by("tree_depth", "name")
        )

    @classmethod
    def get_ancestors(cls, unit: OrgUnit, include_self: bool = False) -> QuerySet[OrgUnit]:
        """
        Returns all ancestors of an organizational unit.

        Ordered from root to immediate parent.
        """

        paths = OrgUnitClosure.objects.filter(descendant=unit)

        if not include_self:
            paths = paths.filter(depth__gt=0)

        depth_query = (
            OrgUnitClosure.objects
            .filter(
                descendant=unit,
                ancestor_id=OuterRef("pk"),
            )
            .values("depth")[:1]
        )

        return (
            OrgUnit.objects
            .filter(pk__in=paths.values("ancestor_id"))
            .select_related("type", "parent")
            .annotate(
                tree_depth=Subquery(
                    depth_query,
                    output_field=IntegerField(),
                )
            )
            .order_by("-tree_depth", "name")
        )

    @classmethod
    def get_subtree(cls, unit: OrgUnit) -> QuerySet[OrgUnit]:
        return cls.get_descendants(
            unit,
            include_self=True,
        )

    @classmethod
    def is_descendant_of(cls, unit: OrgUnit, ancestor: OrgUnit) -> bool:
        """
        Checks whether unit is a strict descendant of ancestor.
        """

        return OrgUnitClosure.objects.filter(
            ancestor=ancestor,
            descendant=unit,
            depth__gt=0,
        ).exists()

    @classmethod
    def get_root(cls, unit: OrgUnit) -> OrgUnit | None:
        """
        Returns the root organizational unit.
        """

        return (
            OrgUnit.objects
            .filter(
                pk__in=OrgUnitClosure.objects.filter(
                    descendant=unit,
                ).values("ancestor_id")
            )
            .filter(parent__isnull=True)
            .first()
        )

    @classmethod
    def build_tree(cls, queryset: QuerySet[OrgUnit] | None = None, search: str = "") -> list[OrgUnit]:

        units = list(
            (queryset if queryset is not None else OrgUnit.objects.all())
            .select_related("type", "parent")
            .order_by("level", "name")
        )

        nodes = {}

        # Initialize nodes.
        for unit in units:
            unit.tree_children = []
            unit.tree_match = False
            unit.tree_visible = False
            unit.tree_open = False

            nodes[unit.pk] = unit

        roots = []

        # Build adjacency tree.
        for unit in units:
            parent = nodes.get(unit.parent_id)

            if parent:
                parent.tree_children.append(unit)
            else:
                roots.append(unit)

        search = search.strip().casefold()

        # Identify matching nodes.
        for unit in units:
            unit.tree_match = (
                not search
                or search in unit.name.casefold()
                or search in unit.code.casefold()
            )

        # Process descendants before their parents.
        def mark_visibility(unit: OrgUnit) -> bool:

            child_visible = False

            for child in unit.tree_children:
                if mark_visibility(child):
                    child_visible = True

            unit.tree_visible = (
                unit.tree_match or child_visible
            )

            unit.tree_open = (
                unit.parent_id is None
                if not search
                else child_visible
            )

            if search:
                unit.tree_children = [
                    child
                    for child in unit.tree_children
                    if child.tree_visible
                ]

            return unit.tree_visible

        return [
            root
            for root in roots
            if mark_visibility(root)
        ]
