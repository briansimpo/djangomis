from djangospice.package import AppConfig


class DjangospiceLookup(AppConfig):
    discover_sources = True
    name = "djangospice_lookup"
    label = "djangospice_lookup"
    verbose_name = "Djangospice Lookup"


namespace = DjangospiceLookup.namespace