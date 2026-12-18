from djangospice.live import LiveComponent, component, post
from djangospice.live.props import LiveInteger
from djangospice.utils import get_template_name
from apps.home.apps import namespace


@component
class Counter(LiveComponent):
    template_name = get_template_name("components/counter.html", namespace)

    count = LiveInteger(0)
    
    @post
    def increment(self):
        self.count += 1

    @post
    def decrement(self):
        self.count -= 1

    @post
    def reset(self):
        self.count = 0