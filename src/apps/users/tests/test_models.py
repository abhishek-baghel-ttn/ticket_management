"""Tests for the custom User model."""

import pytest
from django.db import IntegrityError

from apps.users.models import User


@pytest.mark.django_db
def test_user_creation_with_role() -> None:
    """Users can be created with a valid role."""
    user = User.objects.create_user(
        email="new@test.com",
        name="New User",
        password="testpass123",
        role=User.Role.AGENT,
    )

    assert user.email == "new@test.com"
    assert user.role == User.Role.AGENT
    assert user.is_agent is True
    assert user.is_requestor is False
    assert user.is_admin is False


@pytest.mark.django_db
def test_email_must_be_unique() -> None:
    """Duplicate emails are rejected."""
    User.objects.create_user(
        email="dup@test.com",
        name="First",
        password="testpass123",
        role=User.Role.REQUESTOR,
    )

    with pytest.raises(IntegrityError):
        User.objects.create_user(
            email="dup@test.com",
            name="Second",
            password="testpass123",
            role=User.Role.REQUESTOR,
        )


@pytest.mark.django_db
def test_role_helper_properties(admin_user: User) -> None:
    """Role helper properties reflect the stored role."""
    assert admin_user.is_admin is True
    assert admin_user.is_agent is False
    assert admin_user.is_requestor is False
