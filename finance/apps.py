from django.apps import AppConfig


class FinanceConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'finance'

    def ready(self):
        # Run only in dev server (not in migrations or tests)
        import os
        if os.environ.get("RUN_MAIN", None):  # Prevent double execution in autoreload
            from finance.utils import run_seed
            run_seed()
