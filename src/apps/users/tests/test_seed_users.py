"""Tests for the seed_users management command."""

from io import StringIO

import pytest
from django.core.management import call_command

from apps.users.models import User


@pytest.mark.django_db
def test_seed_users_creates_seed_accounts() -> None:
    """seed_users creates requestors, agent, and admin accounts."""
    out = StringIO()
    call_command("seed_users", stdout=out)

    assert User.objects.count() == 5
    assert User.objects.filter(role=User.Role.REQUESTOR).count() == 3
    assert User.objects.filter(
        email="requestor@example.com",
        role=User.Role.REQUESTOR,
    ).exists()
    assert User.objects.filter(email="agent@example.com", role=User.Role.AGENT).exists()
    assert User.objects.filter(email="admin@example.com", role=User.Role.ADMIN).exists()


@pytest.mark.django_db
def test_fixture_load_preserves_agent_admin_primary_keys() -> None:
    """Empty DB: loaddata keeps pk 2/3 for agent and admin; new requestors use 4/5."""
    call_command("seed_users", verbosity=0)

    assert User.objects.get(pk=2).email == "agent@example.com"
    assert User.objects.get(pk=3).email == "admin@example.com"
    assert User.objects.get(pk=4).email == "priya.sharma@example.com"
    assert User.objects.get(pk=5).email == "james.lee@example.com"


@pytest.mark.django_db
def test_seed_users_is_idempotent() -> None:
    """Running seed_users multiple times keeps the user count stable."""
    call_command("seed_users", verbosity=0)
    call_command("seed_users", verbosity=0)

    assert User.objects.count() == 5
