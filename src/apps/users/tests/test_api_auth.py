"""Tests for JWT authentication API."""

import pytest
from rest_framework import status


@pytest.mark.integration
@pytest.mark.django_db
def test_token_obtain_with_valid_credentials(api_client, requestor_user) -> None:
    """Valid email and password return access and refresh tokens."""
    response = api_client.post(
        "/api/v1/auth/token/",
        {"email": "requestor@test.com", "password": "testpass123"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert "access" in response.data
    assert "refresh" in response.data


@pytest.mark.integration
@pytest.mark.django_db
def test_token_obtain_with_invalid_credentials(api_client, requestor_user) -> None:
    """Invalid credentials return 401."""
    response = api_client.post(
        "/api/v1/auth/token/",
        {"email": "requestor@test.com", "password": "wrong-password"},
        format="json",
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.data["success"] is False


@pytest.mark.integration
@pytest.mark.django_db
def test_token_refresh(api_client, requestor_user) -> None:
    """A valid refresh token returns a new access token."""
    obtain_response = api_client.post(
        "/api/v1/auth/token/",
        {"email": "requestor@test.com", "password": "testpass123"},
        format="json",
    )
    refresh_response = api_client.post(
        "/api/v1/auth/token/refresh/",
        {"refresh": obtain_response.data["refresh"]},
        format="json",
    )
    assert refresh_response.status_code == status.HTTP_200_OK
    assert "access" in refresh_response.data
