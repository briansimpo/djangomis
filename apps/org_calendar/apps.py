from djangospice.package import AppConfig


class OrgCalendarConfig(AppConfig):
    register_app = True


    
namespace = OrgCalendarConfig.namespace