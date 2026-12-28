from djangospice.package import AppConfig


class DjangospicePolicy(AppConfig):

    name = "djangospice_policy"
    label = "djangospice_policy"
    verbose_name = "Djangospice Policy"

    def ready(self):
        return self.load_module("policies")


namespace = DjangospicePolicy.namespace