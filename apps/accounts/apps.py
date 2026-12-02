from djangospice.package import AppConfig

class AccountsConfig(AppConfig):
    prefix_urls = False
    namespace_urls = False
    
namespace = AccountsConfig.namespace
