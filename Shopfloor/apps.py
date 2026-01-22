"""App config for Shopfloor Django app."""

from django.apps import AppConfig

class ShopfloorConfig(AppConfig):
    """AppConfig for Shopfloor app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "Shopfloor"

    def ready(self):
        from .views.Operator.Camera.camera import start_socket_once
        start_socket_once()
