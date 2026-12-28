from djangospice.package import AppConfig

class DjangospiceApps(AppConfig):
    discover_sources = True
    name = "djangospice_apps"
    label = "djangospice_apps"
    verbose_name = "Djangospice Apps"

    def ready(self):
        import djangospice_apps.signals
        self.middleware(
            "djangospice_apps.middleware.AppAccessMiddleware"
        )



namespace = DjangospiceApps.namespace