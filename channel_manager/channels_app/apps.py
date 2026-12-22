"""Django application configuration for channels_app."""

from django.apps import AppConfig


class ChannelsAppConfig(AppConfig):
    """Configuration of the channel manager Django application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "channels_app"
