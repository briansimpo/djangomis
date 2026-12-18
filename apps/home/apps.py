from djangospice.package import AppConfig


class HomeConfig(AppConfig):
    prefix_urls = False
    namespace_urls = False
    

namespace = HomeConfig.namespace
