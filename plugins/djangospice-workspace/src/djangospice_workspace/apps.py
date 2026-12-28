from djangospice.package import AppConfig


class DjangospiceWorkspace(AppConfig):
    namespace_urls = False
    discover_sources = True
    
    name = "djangospice_workspace"
    label = "djangospice_workspace"
    verbose_name = "Workspace"
    url_prefix = "workspace"


namespace = DjangospiceWorkspace.namespace