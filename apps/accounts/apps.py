from djangospice.package import AppConfig

class AccountsConfig(AppConfig):
    namespace_urls = False
    
namespace = AccountsConfig.namespace
