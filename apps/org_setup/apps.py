from djangospice.package import AppConfig


class OrgSetupConfig(AppConfig):
    register_app = True


namespace = OrgSetupConfig.namespace