"""Placeholder test to verify pytest-django wiring."""

import pytest


@pytest.mark.django_db
def test_tickets_app_is_installed() -> None:
    """Confirm the tickets app is registered in Django."""
    from django.apps import apps

    assert apps.is_installed("apps.tickets")
