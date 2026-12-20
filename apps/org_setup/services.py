from django.db import models, transaction
from django.db.models import (
    Case, 
    When, 
    Value, 
    IntegerField, 
    OuterRef,
    QuerySet,
    Subquery,
)
from .models import OrgUnit, OrgUnitClosure



class OrgUnitClosureService:

    @classmethod
    @transaction.atomic
    def create_node(cls, unit: OrgUnit) -> None:

        OrgUnitClosure.objects.create(
            ancestor=unit,
            descendant=unit,
            depth=0,
        )

        if not unit.parent_id:
            return

        parent_paths = OrgUnitClosure.objects.filter(
            descendant_id=unit.parent_id
        )

        OrgUnitClosure.objects.bulk_create([
            OrgUnitClosure(
                ancestor=path.ancestor,
                descendant=unit,
                depth=path.depth + 1,
            )
            for path in parent_paths
        ])

    @classmethod
    @transaction.atomic
    def move_node(cls, unit: OrgUnit, new_parent: OrgUnit | None) -> None:

        if unit.parent_id == getattr(new_parent, "pk", None):
            return

        subtree_paths = list(
            OrgUnitClosure.objects.filter(
                ancestor=unit
            ).values_list("descendant_id", "depth")
        )

        if not subtree_paths or unit.pk not in {
            pk for pk, _ in subtree_paths
        }:
            raise ValueError("Invalid organizational closure hierarchy.")

        subtree_ids = {pk for pk, _ in subtree_paths}

        if new_parent and new_parent.pk in subtree_ids:
            raise ValueError(
                "Cannot move an organizational unit beneath itself "
                "or one of its descendants."
            )

        # Lock subtree records.
        list(
            OrgUnit.objects.select_for_update()
            .filter(pk__in=subtree_ids)
            .values_list("pk", flat=True)
        )

        # Remove external ancestor paths only.
        OrgUnitClosure.objects.filter(
            descendant_id__in=subtree_ids
        ).exclude(
            ancestor_id__in=subtree_ids
        ).delete()

        # Update the adjacency relationship.
        unit.parent = new_parent
        unit.save()

        # Rebuild paths from the new parent.
        if new_parent:

            parent_paths = list(
                OrgUnitClosure.objects.filter(
                    descendant=new_parent
                ).values_list("ancestor_id", "depth")
            )

            OrgUnitClosure.objects.bulk_create([
                OrgUnitClosure(
                    ancestor_id=ancestor_id,
                    descendant_id=descendant_id,
                    depth=parent_depth + 1 + relative_depth,
                )
                for ancestor_id, parent_depth in parent_paths
                for descendant_id, relative_depth in subtree_paths
            ])

        # Recalculate the entire subtree in one SQL update.
        levels = [
            When(
                pk=descendant_id,
                then=Value(unit.level + relative_depth),
            )
            for descendant_id, relative_depth in subtree_paths
        ]

        OrgUnit.objects.filter(
            pk__in=subtree_ids
        ).update(
            level=Case(
                *levels,
                output_field=IntegerField(),
            )
        )

    @classmethod
    @transaction.atomic
    def delete_node(cls, unit: OrgUnit) -> None:

        if OrgUnit.objects.filter(parent=unit).exists():
            raise ValueError(
                "Cannot delete an organizational unit with children."
            )

        OrgUnitClosure.objects.filter(
            models.Q(ancestor=unit)
            | models.Q(descendant=unit)
        ).delete()

        unit.delete()



class OrgUnitService:

    # ---------------------------------------------------------
    # CREATE
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # UPDATE
    # ---------------------------------------------------------

    @classmethod
    @transaction.atomic
    def update_unit(cls, unit: OrgUnit, *, code: str, name: str, unit_type, parent: OrgUnit | None, metadata: dict | None = None ) -> OrgUnit:

        unit = OrgUnit.objects.select_for_update().get(
            pk=unit.pk
        )

        new_parent_id = getattr(parent, "pk", None)

        if unit.parent_id != new_parent_id:
            OrgUnitClosureService.move_node(
                unit,
                parent,
            )

        unit.code = code
        unit.name = name
        unit.type = unit_type
        unit.metadata = metadata or {}

        unit.save()

        return unit

    # ---------------------------------------------------------
    # MOVE
    # ---------------------------------------------------------

    @classmethod
    @transaction.atomic
    def move_unit(cls, unit: OrgUnit, new_parent: OrgUnit | None) -> OrgUnit:

        unit = OrgUnit.objects.select_for_update().get(
            pk=unit.pk
        )

        OrgUnitClosureService.move_node(
            unit,
            new_parent,
        )

        return unit

    # ---------------------------------------------------------
    # DELETE
    # ---------------------------------------------------------

    @classmethod
    @transaction.atomic
    def delete_unit(cls, unit: OrgUnit) -> None:

        unit = OrgUnit.objects.select_for_update().get(
            pk=unit.pk
        )

        OrgUnitClosureService.delete_node(unit)

    # ---------------------------------------------------------
    # CHILDREN
    # ---------------------------------------------------------

    @classmethod
    def get_children(cls, unit: OrgUnit) -> QuerySet[OrgUnit]:
        """
        Returns immediate children of an organizational unit.

        Closure depth = 1.
        """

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

    # ---------------------------------------------------------
    # DESCENDANTS
    # ---------------------------------------------------------

    @classmethod
    def get_descendants(cls, unit: OrgUnit, include_self: bool = False) -> QuerySet[OrgUnit]:
        """
        Returns all descendants of an organizational unit.

        Ordered by hierarchy depth, then name.
        """

        paths = OrgUnitClosure.objects.filter(
            ancestor=unit,
        )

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

    # ---------------------------------------------------------
    # ANCESTORS
    # ---------------------------------------------------------

    @classmethod
    def get_ancestors(cls, unit: OrgUnit, include_self: bool = False) -> QuerySet[OrgUnit]:
        """
        Returns all ancestors of an organizational unit.

        Ordered from root to immediate parent.
        """

        paths = OrgUnitClosure.objects.filter(
            descendant=unit,
        )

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

    # ---------------------------------------------------------
    # SUBTREE
    # ---------------------------------------------------------

    @classmethod
    def get_subtree(cls, unit: OrgUnit) -> QuerySet[OrgUnit]:
        """
        Returns the selected unit and all its descendants.

        The selected unit is included at depth 0.
        """

        return cls.get_descendants(
            unit,
            include_self=True,
        )

    # ---------------------------------------------------------
    # DESCENDANT CHECK
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # ROOT
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # TREE BUILDER
    # ---------------------------------------------------------

    @classmethod
    def build_tree(cls, queryset: QuerySet[OrgUnit] | None = None, search: str = "") -> list[OrgUnit]:
        """
        Builds a nested organizational tree.

        Adds transient attributes to each unit:

            tree_children
            tree_match
            tree_visible
            tree_open

        Search matches are retained together with their ancestors.
        """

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
