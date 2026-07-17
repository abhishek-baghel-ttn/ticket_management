"""Root pytest configuration."""

import pytest


@pytest.fixture
def api_client():
    """Return a DRF API client for integration tests."""
    from rest_framework.test import APIClient

    return APIClient()


@pytest.fixture
def requestor_user(db):
    """Return a requestor user."""
    from apps.users.models import User

    return User.objects.create_user(
        email="requestor@test.com",
        name="Test Requestor",
        password="testpass123",
        role=User.Role.REQUESTOR,
    )


@pytest.fixture
def agent_user(db):
    """Return an agent user."""
    from apps.users.models import User

    return User.objects.create_user(
        email="agent@test.com",
        name="Test Agent",
        password="testpass123",
        role=User.Role.AGENT,
    )


@pytest.fixture
def admin_user(db):
    """Return an admin user."""
    from apps.users.models import User

    return User.objects.create_user(
        email="admin@test.com",
        name="Test Admin",
        password="testpass123",
        role=User.Role.ADMIN,
        is_staff=True,
    )


@pytest.fixture
def auth_client(api_client, requestor_user):
    """Return an API client authenticated as the requestor."""
    api_client.force_authenticate(user=requestor_user)
    return api_client
