from django.urls import path
from .apps import namespace
from .views import WorkspaceView

app_name = namespace


urlpatterns = [
    path("", WorkspaceView.as_view(), name="workspace"),
]