from djangospice.package import AppConfig


class UsersConfig(AppConfig):
    name = "apps.users"
    app_key = "app.users"
    app_name = "Users"


namespace = UsersConfig.namespace
