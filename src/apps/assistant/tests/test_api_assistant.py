"""API tests for assistant foundation (Phase 0)."""

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.users.models import User


@pytest.fixture
def api_client() -> APIClient:
    """Unauthenticated API client."""
    return APIClient()


@pytest.fixture
def requestor_user(db: None) -> User:
    """Requestor user for assistant API tests."""
    return User.objects.create_user(
        email="requestor@example.com",
        password="changeme123",
        name="Emily Carter",
        role=User.Role.REQUESTOR,
    )


@pytest.mark.django_db
def test_assistant_status_requires_auth(api_client: APIClient) -> None:
    """Unauthenticated calls are rejected."""
    url = reverse("assistant-status")
    response = api_client.get(url)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_assistant_status_ok_with_jwt(
    api_client: APIClient,
    requestor_user: User,
) -> None:
    """Authenticated user can reach assistant status."""
    api_client.force_authenticate(user=requestor_user)
    url = reverse("assistant-status")
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    assert response.data["success"] is True
    assert response.data["data"]["status"] == "ready"
    assert response.data["data"]["user_name"] == requestor_user.name
    assert response.data["data"]["user_email"] == requestor_user.email


@pytest.mark.django_db
def test_conversation_create_and_list(
    api_client: APIClient,
    requestor_user: User,
) -> None:
    """User can create and list their conversations."""
    api_client.force_authenticate(user=requestor_user)
    create_url = reverse("assistant-conversations-list")
    create_resp = api_client.post(create_url, {"title": "Login issue"}, format="json")
    assert create_resp.status_code == status.HTTP_201_CREATED
    list_resp = api_client.get(create_url)
    assert list_resp.status_code == status.HTTP_200_OK
    assert len(list_resp.data["data"]) == 1
    assert list_resp.data["data"][0]["title"] == "Login issue"
