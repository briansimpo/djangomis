from django.urls import path
from .apps import namespace
from .views import HomeView, IndexView

app_name = namespace


urlpatterns = [
    path("", IndexView.as_view(), name="index"),
    path("home", HomeView.as_view(), name="home"),
]