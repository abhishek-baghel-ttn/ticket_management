"""Template context for global UI settings."""

from django.conf import settings


def assistant_app(request: object) -> dict[str, str]:
    """Expose the React assistant URL for navbar links."""
    del request
    return {"assistant_app_url": settings.ASSISTANT_APP_URL}
