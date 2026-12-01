from djangospice.package import AppConfig

class AccountsConfig(AppConfig):
    name = "apps.accounts"
    verbose_name = "My Account"
    
namespace = AccountsConfig.namespace
