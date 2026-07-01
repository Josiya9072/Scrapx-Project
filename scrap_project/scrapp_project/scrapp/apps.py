from django.apps import AppConfig


class ScrappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'scrapp'

    def ready(self):
        print("Scrapp app is ready, signals are being loaded...")
        import scrapp.signals  # noqa


