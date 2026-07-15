"""Tests for the seed_users management command."""

from io import StringIO

import pytest
from django.core.management import call_command

from apps.users.models import User


@pytest.mark.django_db
def test_seed_users_creates_three_users() -> None:
    """seed_users creates requestor, agent, and admin accounts."""
    out = StringIO()
    call_command("seed_users", stdout=out)

    assert User.objects.count() == 3
    assert User.objects.filter(
        email="requestor@example.com",
        role=User.Role.REQUESTOR,
    ).exists()
    assert User.objects.filter(email="agent@example.com", role=User.Role.AGENT).exists()
    assert User.objects.filter(email="admin@example.com", role=User.Role.ADMIN).exists()


@pytest.mark.django_db
def test_seed_users_is_idempotent() -> None:
    """Running seed_users multiple times keeps the user count stable."""
    call_command("seed_users", verbosity=0)
    call_command("seed_users", verbosity=0)

    assert User.objects.count() == 3
