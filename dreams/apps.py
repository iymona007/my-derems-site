from django.apps import AppConfig


class DreamsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'dreams'
    verbose_name = 'Orzular'

    def ready(self):
        from . import checks, signals  # noqa: F401
