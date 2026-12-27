"""Assistant application configuration."""

from django.apps import AppConfig


class AssistantConfig(AppConfig):
    """Configuration for the AI assistant app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.assistant"
    label = "assistant"
