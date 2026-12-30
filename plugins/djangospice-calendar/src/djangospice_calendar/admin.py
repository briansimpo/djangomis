from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import (
    Calendar,
    CalendarPeriod,
    CalendarEvent,
    CalendarSchedule,
)


@admin.register(Calendar)
class CalendarAdmin(ModelAdmin):
    list_display = (
        "name",
        "code",
        "unit",
        "timezone",
        "is_active",
    )
    list_filter = ("is_active", "timezone")
    search_fields = ("name", "code", "unit__name")
    ordering = ("unit", "name")


@admin.register(CalendarPeriod)
class CalendarPeriodAdmin(ModelAdmin):
    list_display = (
        "name",
        "code",
        "calendar",
        "starts_on",
        "ends_on",
        "is_active",
    )
    list_filter = ("calendar", "is_active")
    search_fields = (
        "name",
        "code",
        "calendar__name",
    )
    ordering = ("calendar", "starts_on")
    autocomplete_fields = ("calendar",)
    date_hierarchy = "starts_on"


@admin.register(CalendarEvent)
class CalendarEventAdmin(ModelAdmin):
    list_display = (
        "label",
        "name",
        "app_label",
    )
    list_filter = ("app_label",)
    search_fields = (
        "label",
        "name",
        "app_label",
    )
    ordering = ("app_label", "label")

    readonly_fields = (
        "app_label",
        "name",
        "label",
        "description",
    )

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class CalendarScheduleAdmin(ModelAdmin):
    list_display = (
        "event",
        "calendar",
        "period",
        "starts_at",
        "ends_at",
        "is_all_day",
        "is_active",
    )
    list_filter = (
        "calendar",
        "event__app_label",
        "is_all_day",
        "is_active",
    )
    search_fields = (
        "event__name",
        "event__label",
        "calendar__name",
        "period__name",
    )
    autocomplete_fields = (
        "event",
        "calendar",
        "period",
    )
    date_hierarchy = "starts_at"


@admin.register(CalendarSchedule)
class CalendarScheduleRegistration(CalendarScheduleAdmin):
    pass

