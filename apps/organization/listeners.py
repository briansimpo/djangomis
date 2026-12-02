from djangospice.events import EventListener, listen
from djangospice.queues import ShouldQueue


@listen("org_unit.updated")
class UpdateListener(EventListener, ShouldQueue):

    def handle(self, event, *args, **kwargs):
        print("Hello World!")