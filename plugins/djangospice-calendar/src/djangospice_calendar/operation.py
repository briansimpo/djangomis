from django.utils import timezone
from djangospice.core.serializable import Serializable

from .helpers import get_operation_app_label


class Operation(Serializable):
    name = None
    label = None
    description = None

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

        if cls.name is None:
            raise TypeError(
                f"{cls.__name__} must define a name."
            )

    def __init__(self, calendar_period=None):
        self.calendar_period = calendar_period

    @property
    def calendar(self):
        if self.calendar_period is None:
            return None

        return self.calendar_period.calendar

    @property
    def app_label(self):
        return get_operation_app_label(self.__class__)

    def get_event(self):
        from .models import CalendarEvent

        return CalendarEvent.objects.get(
            app_label=self.app_label,
            name=self.name,
        )

    def get_schedules(self):
        from .models import CalendarSchedule

        schedules = CalendarSchedule.objects.filter(
            event=self.get_event(),
            calendar=self.calendar,
            is_active=True,
        )

        if self.calendar_period is not None:
            schedules = schedules.filter(
                period=self.calendar_period,
            )
        else:
            schedules = schedules.filter(
                period__isnull=True,
            )

        return schedules

    def is_activated(self):
        return self.get_schedules().exists()

    def is_valid(self):
        now = timezone.now()

        return self.get_schedules().filter(
            starts_at__lte=now,
            ends_at__gt=now,
        ).exists()

    def can_perform(self):
        return self.is_activated() and self.is_valid()