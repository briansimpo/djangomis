from djangospice.package import AppConfig


class DjangospiceCalendar(AppConfig):
    discover_sources = True
    name = "djangospice_calendar"
    label = "djangospice_calendar"
    verbose_name = "Djangospice Calendar"

    def ready(self):
        self.load_module("operations")


namespace = DjangospiceCalendar.namespace