from djangospice.package import AppConfig


class DjangospiceOrg(AppConfig):
    register_app = True
    discover_sources = True
    
    name = "djangospice_org"
    label = "djangospice_org"
    verbose_name = "Organization"
    app_url = "organization"


namespace = DjangospiceOrg.namespace