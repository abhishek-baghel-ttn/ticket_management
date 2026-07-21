"""Tests for custom API exception handler."""

import pytest
from rest_framework import status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.test import APIRequestFactory

from config.exceptions import custom_exception_handler


@pytest.mark.django_db
def test_validation_error_wrapped_in_consistent_format() -> None:
    """DRF validation errors are wrapped with success=false."""
    request = APIRequestFactory().get("/")
    exc = ValidationError({"title": ["This field is required."]})
    response = custom_exception_handler(exc, {"request": request, "view": None})
    assert response is not None
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["success"] is False
    assert "title" in response.data["errors"]


@pytest.mark.django_db
def test_not_found_wrapped_in_consistent_format() -> None:
    """DRF not-found errors use the consistent error envelope."""
    request = APIRequestFactory().get("/")
    exc = NotFound("Ticket not found.")
    response = custom_exception_handler(exc, {"request": request, "view": None})
    assert response is not None
    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.data["success"] is False
    assert "detail" in response.data["errors"]
