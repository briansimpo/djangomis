from djangospice.events import EventListener, listen


@listen("org_unit.updated")
class UpdateListener(EventListener):

    def handle(self, event, *args, **kwargs):
        print("Hello World!")