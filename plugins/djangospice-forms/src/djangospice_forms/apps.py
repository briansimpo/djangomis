from djangospice.package import AppConfig


class DjangospiceForms(AppConfig):
    discover_sources = True
    name = "djangospice_forms"
    label = "djangospice_forms"
    verbose_name = "Djangospice Forms"


namespace = DjangospiceForms.namespace