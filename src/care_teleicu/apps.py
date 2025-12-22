from django.apps import AppConfig
from django.utils.translation import gettext_lazy as _

PLUGIN_NAME = "care_teleicu"


class CareTeleicuConfig(AppConfig):
    name = PLUGIN_NAME
    verbose_name = _("Care teleicu")

    def ready(self):
        import care_teleicu.signals  # noqa F401
