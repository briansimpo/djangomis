from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Organization, OrgUnit, OrgUnitType


@admin.register(Organization)
class OrganizationAdmin(ModelAdmin):
    list_display = ["name", "short_name", "email", "phone", "country"]
    list_filter = ["country", "currency", "language"]
    search_fields = ["name", "short_name", "legal_name", "email", "registration_number"]
    
    fieldsets = (
        ("Identity", {
            "fields": ("name", "short_name", "legal_name", "established_date", "is_active")
        }),
        ("Branding Assets", {
            "fields": ("logo", "favicon"),
            "description": "Upload corporate identity visuals."
        }),
        ("Regulatory Registration", {
            "fields": ("registration_number", "tax_number")
        }),
        ("Contact channels", {
            "fields": ("email", "phone", "website", "primary_url", "email_domain", "support_email")
        }),
        ("Localization", {
            "fields": ("country", "currency", "language", "timezone", "date_format", "number_format")
        }),
        ("Extensibility", {
            "fields": ("description", "metadata"),
            "classes": ("collapse",)
        }),
    )


@admin.register(OrgUnitType)
class OrgUnitTypeAdmin(ModelAdmin):
    list_display = (
        "name",
        "code",
        "level",
    )
    list_display_links = (
        "name",
    )
    list_filter = (
        "level",
    )
    search_fields = (
        "name",
        "code",
    )
    ordering = (
        "level",
        "name",
    )
    list_per_page = 50


@admin.register(OrgUnit)
class OrgUnitAdmin(ModelAdmin):
    list_display = (
        "code",
        "name",
        "type",
        "parent",
        "level",
    )
    list_display_links = (
        "code",
        "name",
    )
    list_filter = (
        "type",
        "level",
    )
    search_fields = (
        "code",
        "name",
    )
    ordering = (
        "type",
        "level",
        "name",
    )
    autocomplete_fields = (
        "type",
        "parent",
    )
    readonly_fields = (
        "level",
    )
    list_select_related = (
        "type",
        "parent",
    )
    list_per_page = 50

    fieldsets = (
        (
            None,
            {
                "fields": (
                    "code",
                    "name",
                    "type",
                    "parent",
                ),
            },
        ),
        (
            "Hierarchy",
            {
                "fields": (
                    "level",
                ),
            },
        ),
        (
            "Metadata",
            {
                "classes": ("collapse",),
                "fields": (
                    "metadata",
                ),
            },
        ),
    )

