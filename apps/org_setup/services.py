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
        """
        Create closure records for a newly created organizational unit.
        """

        if OrgUnitClosure.objects.filter(
            descendant_id=unit.pk
        ).exists():
            raise ValueError(
                "Closure records already exist for this unit."
            )

        parent_paths = []

        if unit.parent_id:
            parent = OrgUnit.objects.select_for_update().get(
                pk=unit.parent_id
            )

            parent_paths = list(
                OrgUnitClosure.objects.filter(
                    descendant_id=parent.pk
                ).values_list("ancestor_id", "depth")
            )

            if not any(
                ancestor_id == parent.pk and depth == 0
                for ancestor_id, depth in parent_paths
            ):
                raise ValueError(
                    "Parent has an invalid closure hierarchy. "
                    "Rebuild the closure table first."
                )

        records = [
            OrgUnitClosure(
                ancestor_id=unit.pk,
                descendant_id=unit.pk,
                depth=0,
            )
        ]

        records.extend([
            OrgUnitClosure(
                ancestor_id=ancestor_id,
                descendant_id=unit.pk,
                depth=depth + 1,
            )
            for ancestor_id, depth in parent_paths
        ])

        OrgUnitClosure.objects.bulk_create(records)

    @classmethod
    @transaction.atomic
    def move_node(
        cls,
        unit: OrgUnit,
        new_parent: OrgUnit | None,
    ) -> None:
        """
        Move an organizational unit and its entire subtree.
        """

        unit = OrgUnit.objects.select_for_update().get(
            pk=unit.pk
        )

        new_parent_id = getattr(new_parent, "pk", None)

        if unit.parent_id == new_parent_id:
            return

        # Lock the new parent.
        if new_parent_id:
            new_parent = OrgUnit.objects.select_for_update().get(
                pk=new_parent_id
            )

        # Retrieve the complete subtree, including the unit.
        subtree_paths = list(
            OrgUnitClosure.objects.filter(
                ancestor_id=unit.pk
            ).values_list("descendant_id", "depth")
        )

        if not subtree_paths or not any(
            descendant_id == unit.pk and depth == 0
            for descendant_id, depth in subtree_paths
        ):
            raise ValueError(
                f"Invalid closure hierarchy for unit '{unit.name}'. "
                "Its self-referencing closure record is missing."
            )

        subtree_ids = {
            descendant_id
            for descendant_id, _ in subtree_paths
        }

        # Prevent circular relationships.
        if new_parent_id in subtree_ids:
            raise ValueError(
                "Cannot move a unit beneath itself or its descendants."
            )

        # Lock the entire subtree.
        list(
            OrgUnit.objects.select_for_update()
            .filter(pk__in=subtree_ids)
            .values_list("pk", flat=True)
        )

        # Capture the new parent's ancestor paths.
        parent_paths = []

        if new_parent_id:
            parent_paths = list(
                OrgUnitClosure.objects.filter(
                    descendant_id=new_parent_id
                ).values_list("ancestor_id", "depth")
            )

            if not any(
                ancestor_id == new_parent_id and depth == 0
                for ancestor_id, depth in parent_paths
            ):
                raise ValueError(
                    f"Invalid closure hierarchy for new parent "
                    f"'{new_parent.name}'."
                )

        # Calculate the new level of the moved unit.
        # Root level is 0, hence parent_level = -1.
        parent_level = (
            new_parent.level if new_parent_id else -1
        )

        # Remove old external ancestor relationships.
        # Internal subtree relationships remain untouched.
        OrgUnitClosure.objects.filter(
            descendant_id__in=subtree_ids
        ).exclude(
            ancestor_id__in=subtree_ids
        ).delete()

        # Update adjacency relationship.
        # QuerySet.update deliberately bypasses OrgUnit.save().
        OrgUnit.objects.filter(
            pk=unit.pk
        ).update(
            parent_id=new_parent_id
        )

        # Recreate relationships from the new parent.
        if new_parent_id:
            new_paths = [
                OrgUnitClosure(
                    ancestor_id=ancestor_id,
                    descendant_id=descendant_id,
                    depth=parent_depth + 1 + relative_depth,
                )
                for ancestor_id, parent_depth in parent_paths
                for descendant_id, relative_depth in subtree_paths
            ]

            OrgUnitClosure.objects.bulk_create(new_paths)

        # Recalculate levels for the entire subtree.
        levels = [
            When(
                pk=descendant_id,
                then=Value(
                    parent_level + 1 + relative_depth
                ),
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
        """
        Delete a leaf organizational unit.
        """

        unit = OrgUnit.objects.select_for_update().get(
            pk=unit.pk
        )

        # Lock and check children.
        children_exist = (
            OrgUnit.objects.select_for_update()
            .filter(parent_id=unit.pk)
            .exists()
        )

        if children_exist:
            raise ValueError(
                "Cannot delete an organizational unit with children."
            )

        # Remove all closure relationships involving this unit.
        OrgUnitClosure.objects.filter(
            models.Q(ancestor_id=unit.pk)
            | models.Q(descendant_id=unit.pk)
        ).delete()

        unit.delete()

    @classmethod
    @transaction.atomic
    def rebuild_closure(cls) -> int:
        """
        Reconstruct the entire closure table from parent relationships.

        Also recalculates organizational levels.

        Returns the number of closure records created.
        """

        # Lock all units to prevent concurrent hierarchy mutations
        # while rebuilding.
        units = list(
            OrgUnit.objects.select_for_update().order_by("pk")
        )

        unit_map = {
            unit.pk: unit
            for unit in units
        }

        # Build adjacency relationships.
        children = {unit.pk: [] for unit in units}

        for unit in units:
            if unit.parent_id:
                if unit.parent_id not in unit_map:
                    raise ValueError(
                        f"Missing parent for unit '{unit.name}'."
                    )

                children[unit.parent_id].append(unit.pk)

        closure_records = []
        levels = {}

        # Traverse the hierarchy from each root.
        roots = [
            unit.pk
            for unit in units
            if unit.parent_id is None
        ]

        visited = set()

        def traverse(unit_id, level, ancestors):
            if unit_id in ancestors:
                raise ValueError(
                    "Circular organizational hierarchy detected."
                )

            if unit_id in visited:
                raise ValueError(
                    "Organizational unit appears more than once "
                    "in the hierarchy."
                )

            visited.add(unit_id)
            levels[unit_id] = level

            # Self-reference.
            closure_records.append(
                OrgUnitClosure(
                    ancestor_id=unit_id,
                    descendant_id=unit_id,
                    depth=0,
                )
            )

            # Ancestor relationships.
            for ancestor_id, ancestor_depth in ancestors:
                closure_records.append(
                    OrgUnitClosure(
                        ancestor_id=ancestor_id,
                        descendant_id=unit_id,
                        depth=ancestor_depth + 1,
                    )
                )

            new_ancestors = [
                (ancestor_id, depth)
                for ancestor_id, depth in ancestors
            ]

            new_ancestors.append((unit_id, 0))

            for child_id in children[unit_id]:
                traverse(
                    child_id,
                    level + 1,
                    new_ancestors,
                )

        for root_id in roots:
            traverse(root_id, 0, [])

        # Detect disconnected components, which indicate cycles.
        if len(visited) != len(units):
            raise ValueError(
                "Invalid organizational hierarchy detected. "
                "Some units are disconnected from a root, "
                "possibly because of circular parent relationships."
            )

        # Replace closure records.
        OrgUnitClosure.objects.all().delete()

        OrgUnitClosure.objects.bulk_create(
            closure_records,
            batch_size=1000,
        )

        # Recalculate all levels.
        for unit in units:
            unit.level = levels[unit.pk]

        OrgUnit.objects.bulk_update(
            units,
            ["level"],
            batch_size=1000,
        )

        return len(closure_records)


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
    def update_unit(cls, unit: OrgUnit, *, code: str, name: str, unit_type, parent: OrgUnit | None = None, metadata: dict | None = None ) -> OrgUnit:

        OrgUnitClosureService.move_node(unit, parent)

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

        OrgUnitClosureService.move_node(unit, new_parent)

        return unit

    # ---------------------------------------------------------
    # DELETE
    # ---------------------------------------------------------

    @classmethod
    @transaction.atomic
    def delete_unit(cls, unit: OrgUnit) -> None:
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
