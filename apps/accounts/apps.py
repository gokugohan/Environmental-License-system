from django.apps import AppConfig


class AccountsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.accounts'
    verbose_name = 'Accounts & Access'

    def ready(self):
        # Register signal handlers (user_type <-> Group sync)
        from . import signals  # noqa: F401
