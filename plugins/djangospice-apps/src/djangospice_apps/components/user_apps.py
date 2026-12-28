from djangospice.live import LiveComponent, component, post
from djangospice.live.props import LiveModels
from djangospice.utils import get_template_name

from djangospice_apps.access import AppAccess
from djangospice_apps.apps import namespace


@component
class UserApps(LiveComponent):
    template_name = get_template_name("components/user_apps.html", namespace)

    apps = LiveModels()

    def mount(self):
        self.apps = AppAccess(self.user).all()

    @post
    def search(self, query:str = None):
        self.apps = AppAccess(self.user).search(query)
