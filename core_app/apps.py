from django.apps import AppConfig

class CoreAppConfig(AppConfig):
    """Application configuration for the core app."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'core_app'

    def ready(self):
        import core_app.signals
