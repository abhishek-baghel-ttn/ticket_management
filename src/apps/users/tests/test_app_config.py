"""Placeholder test to verify pytest-django wiring."""

import pytest


@pytest.mark.django_db
def test_users_app_is_installed() -> None:
    """Confirm the users app is registered in Django."""
    from django.apps import apps

    assert apps.is_installed("apps.users")
