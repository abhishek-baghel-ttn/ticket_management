"""Tickets application — ticket lifecycle and management."""

from django.apps import AppConfig


class TicketsConfig(AppConfig):
    """Configuration for the tickets app."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.tickets"
    label = "tickets"
