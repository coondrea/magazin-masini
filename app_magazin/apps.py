from django.apps import AppConfig


class AppMagazinConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'app_magazin'

    def ready(self):
        from . import signals
        return super().ready()