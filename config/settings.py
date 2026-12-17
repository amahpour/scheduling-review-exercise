"""Settings for the exercise app. Nothing here is meant for production."""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Exercise settings only. Nothing here is a real secret.
SECRET_KEY = "exercise-only-not-a-secret"
DEBUG = True
ALLOWED_HOSTS = ["*"]

# DRF needs Django's auth and content types. The app itself is `scheduling`.
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "scheduling",
]

MIDDLEWARE = [
    "django.middleware.common.CommonMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

# A local SQLite file next to manage.py.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Times are stored in UTC. Each job also records the time zone where it happens.
USE_TZ = True
TIME_ZONE = "UTC"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Emails are printed to the console instead of being sent.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = "scheduling@example.com"

# The app's own address, for building absolute links.
SITE_URL = "http://localhost:8000"

# JSON responses only, and no login: every endpoint is open.
REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_AUTHENTICATION_CLASSES": [],
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
}
