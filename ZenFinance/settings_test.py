# zenfinance/settings_test.py
from .settings import *  # start from your normal settings

# Keep this list minimal—only what your app needs.
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django_htmx",
    "finance",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

# Create tables from models for your app(s) without migrations.
MIGRATION_MODULES = {
    "finance": None,
    # add other local apps here if needed
}

# Fast, in-memory DB
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": ":memory:",
    }
}

# Make tests faster
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]