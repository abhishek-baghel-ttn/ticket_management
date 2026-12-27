"""Custom DRF exception handler for consistent API error responses."""

import logging
from typing import Any

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger(__name__)


def custom_exception_handler(
    exc: Exception,
    context: dict[str, Any],
) -> Response | None:
    """Return consistent error response format for all API exceptions."""
    response = drf_exception_handler(exc, context)

    if response is not None:
        response.data = {
            "success": False,
            "errors": response.data,
        }
        return response

    logger.exception("Unhandled API error: %s", exc)
    return Response(
        {
            "success": False,
            "errors": {"detail": "An unexpected error occurred."},
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
