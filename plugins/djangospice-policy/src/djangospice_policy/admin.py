
from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Condition, Policy, PolicyComponent


@admin.register(Policy)
class PolicyAdmin(ModelAdmin):
    list_display = (
        "label",
        "name",
        "is_enabled",
    )

    list_filter = (
        "is_enabled",
    )

    search_fields = (
        "name",
        "label",
        "description",
    )

    readonly_fields = (
        "name",
        "label",
        "description",
    )

    list_editable = (
        "is_enabled",
    )

    ordering = (
        "name",
    )

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Condition)
class ConditionAdmin(ModelAdmin):
    list_display = (
        "label",
        "name",
        "configurable",
        "is_enabled",
    )

    list_filter = (
        "configurable",
        "is_enabled",
    )

    search_fields = (
        "name",
        "label",
        "description",
    )

    readonly_fields = (
        "name",
        "label",
        "description",
        "configurable",
    )

    list_editable = (
        "is_enabled",
    )

    ordering = (
        "name",
    )

    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))

        if obj and not obj.configurable:
            readonly.append("is_enabled")

        return tuple(readonly)

    def get_queryset(self, request):
        return super().get_queryset(request)

    def save_model(self, request, obj, form, change):
        if not obj.configurable:
            obj.is_enabled = True

        super().save_model(request, obj, form, change)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(PolicyComponent)
class PolicyComponentAdmin(ModelAdmin):
    list_display = (
        "policy",
        "type",
        "get_component_label",
        "position",
        "is_enabled",
    )

    list_filter = (
        "type",
        "is_enabled",
        "policy",
    )

    search_fields = (
        "policy__name",
        "condition__name",
        "referenced_policy__name",
    )

    readonly_fields = (
        "policy",
        "type",
        "condition",
        "referenced_policy",
        "position",
    )

    list_editable = (
        "is_enabled",
    )

    list_select_related = (
        "policy",
        "condition",
        "referenced_policy",
    )

    ordering = (
        "policy__name",
        "position",
    )

    @admin.display(description="Component")
    def get_component_label(self, obj):
        if obj.condition_id:
            return obj.condition.label

        if obj.referenced_policy_id:
            return obj.referenced_policy.label

        return "-"
    

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
