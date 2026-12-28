from django.views.generic import TemplateView

from djangospice.utils import get_template_name
from djangospice_workspace.apps import namespace


class WorkspaceView(TemplateView):
    template_name = get_template_name("workspace.html", namespace)


