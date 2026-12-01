from djangospice.package import AppConfig


class OrganizationConfig(AppConfig):
    register_app = True


namespace = OrganizationConfig.namespace