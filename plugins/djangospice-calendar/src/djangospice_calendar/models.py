from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q
from django.utils import timezone

from djangospice.db.models import Model
from djangospice_org.models import OrgUnit


class Calendar(Model):
    unit = models.ForeignKey(OrgUnit, on_delete=models.CASCADE, related_name="calendars")
    code = models.SlugField(max_length=100, unique=True)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    timezone = models.CharField(
        max_length=64,
        default="Africa/Blantyre",
    )

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("name",)

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()

        try:
            ZoneInfo(self.timezone)
        except (ZoneInfoNotFoundError, TypeError):
            raise ValidationError({
                "timezone": "Enter a valid IANA timezone."
            })


class CalendarPeriod(Model):
    calendar = models.ForeignKey(
        Calendar,
        on_delete=models.CASCADE,
        related_name="periods",
    )

    code = models.SlugField(max_length=100)
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    starts_on = models.DateField()
    ends_on = models.DateField()

    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("starts_on", "name")
        constraints = [
            models.UniqueConstraint(
                fields=("calendar", "code"),
                name="unique_calendar_period_code",
            ),
            models.CheckConstraint(
                condition=Q(ends_on__gte=F("starts_on")),
                name="calendar_period_valid_dates",
            ),
        ]
        indexes = [
            models.Index(
                fields=("calendar", "starts_on", "ends_on"),
                name="calendar_period_dates_idx",
            ),
        ]

    def __str__(self):
        return self.name

    def clean(self):
        super().clean()

        if self.starts_on and self.ends_on:
            if self.ends_on < self.starts_on:
                raise ValidationError({
                    "ends_on": "End date cannot precede start date."
                })


class CalendarEvent(Model):
    app_label = models.CharField(max_length=100)
    name = models.CharField(max_length=150)
    label = models.CharField(max_length=150)
    description = models.TextField(blank=True)


    class Meta:
        ordering = ("app_label", "label")
        constraints = [
            models.UniqueConstraint(
                fields=("app_label", "name"),
                name="unique_calendar_event",
            ),
        ]
        indexes = [
            models.Index(
                fields=("app_label", "name"),
                name="calendar_event_lookup_idx",
            ),
        ]

    def __str__(self):
        return self.label


class CalendarSchedule(Model):
    calendar = models.ForeignKey(
        Calendar,
        on_delete=models.CASCADE,
        related_name="schedules",
    )

    event = models.ForeignKey(
        CalendarEvent,
        on_delete=models.CASCADE,
        related_name="schedules",
    )

    period = models.ForeignKey(
        CalendarPeriod,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schedules",
    )

    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField()

    is_all_day = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ("starts_at",)
        constraints = [
            models.CheckConstraint(
                condition=Q(ends_at__gt=F("starts_at")),
                name="calendar_schedule_valid_dates",
            ),
        ]
        indexes = [
            models.Index(
                fields=("calendar", "starts_at", "ends_at"),
                name="calendar_schedule_dates_idx",
            ),
            models.Index(
                fields=("event", "starts_at"),
                name="calendar_schedule_event_idx",
            ),
        ]

    def __str__(self):
        return f"{self.event} - {self.starts_at}"

    def clean(self):
        super().clean()

        if self.starts_at and self.ends_at:
            if self.ends_at <= self.starts_at:
                raise ValidationError({
                    "ends_at": "End date must be after start date."
                })

        if not self.calendar_id:
            return

        if self.period_id:
            if self.period.calendar_id != self.calendar_id:
                raise ValidationError({
                    "period": "The period must belong to the selected calendar."
                })

            if not self.period.is_active:
                raise ValidationError({
                    "period": "The selected period is inactive."
                })

        if settings.USE_TZ:
            for field_name in ("starts_at", "ends_at"):
                value = getattr(self, field_name)

                if value and not timezone.is_aware(value):
                    raise ValidationError({
                        field_name: "A timezone-aware datetime is required."
                    })

        if self.period_id and self.starts_at and self.ends_at:
            try:
                calendar_tz = ZoneInfo(self.calendar.timezone)

                start_date = timezone.localtime(
                    self.starts_at, calendar_tz
                ).date()

                end_date = timezone.localtime(
                    self.ends_at, calendar_tz
                ).date()

            except (ZoneInfoNotFoundError, ValueError):
                raise ValidationError(
                    "The calendar timezone or schedule datetime is invalid."
                )

            if start_date < self.period.starts_on:
                raise ValidationError({
                    "starts_at": "Schedule starts before its calendar period."
                })

            if end_date > self.period.ends_on:
                raise ValidationError({
                    "ends_at": "Schedule ends after its calendar period."
                })

