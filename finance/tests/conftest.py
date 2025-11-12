# conftest.py
def pytest_configure():
    from django.conf import settings

    # disable migrations only for the `finance` app
    settings.MIGRATION_MODULES = {"finance": None}

    # alternatively disable for all non-django apps:
    # settings.MIGRATION_MODULES = {
    #     app.split('.')[-1]: None
    #     for app in settings.INSTALLED_APPS
    #     if not app.startswith("django.")
    # }