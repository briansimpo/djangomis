from djangospice.package import AppConfig


class CalendarConfig(AppConfig):
    register_app = True


    
namespace = CalendarConfig.namespace