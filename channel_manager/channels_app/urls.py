"""URL routing for channels_app."""

from django.urls import path

from channels_app.views.health import health_check
from channels_app.views.home import home

app_name = "channels_app"

urlpatterns = [
    path("", home, name="home"),
    path("health/", health_check, name="health"),
]
