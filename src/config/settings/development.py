"""Development settings."""

from .base import *  # noqa: F403

DEBUG = True

ALLOWED_HOSTS = ["localhost", "127.0.0.1", "0.0.0.0"]

# Serve static assets directly from STATICFILES_DIRS (no collectstatic in dev/Docker)
WHITENOISE_USE_FINDERS = True

# Email — console backend for local development
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# Disable HTTPS-only settings in development
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
