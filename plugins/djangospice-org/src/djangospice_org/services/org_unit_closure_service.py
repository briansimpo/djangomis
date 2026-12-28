from django.db import models, transaction
from django.db.models import Case, When, Value, IntegerField
from djangospice_org.models import OrgUnit, OrgUnitClosure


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
    def move_node(cls, unit: OrgUnit, new_parent: OrgUnit | None) -> None:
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
