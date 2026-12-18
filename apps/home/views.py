from django.views.generic import TemplateView

from djangospice.utils import get_template_name


class IndexView(TemplateView):
    template_name = get_template_name("home/index.html")



class HomeView(TemplateView):
    template_name = get_template_name("home/home.html")


