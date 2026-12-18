from djangospice.live import LiveComponent, component, post
from djangospice.live.props import LiveModels
from djangospice.utils import get_template_name
from djangospice.apps.access import AppAccess

from apps.home.apps import namespace


@component
class Apps(LiveComponent):
    template_name = get_template_name("components/apps.html", namespace)

    apps = LiveModels()

    def get_apps(self):
        return AppAccess(self.user).all()

    def initialize(self):
        self.apps = self.get_apps()

    @post
    def search(self, query:str = None):
        apps = self.get_apps()

        if query:
            apps = apps.filter(name__icontains=query)

        self.apps = apps
