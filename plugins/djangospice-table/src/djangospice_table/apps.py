from djangospice.package import AppConfig


class DjangospiceTable(AppConfig):
    discover_sources = True
    name = "djangospice_table"
    label = "djangospice_table"
    verbose_name = "Djangospice Table"


namespace = DjangospiceTable.namespace