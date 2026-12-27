"""Environment configuration for the MCP ticket server."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class McpServerConfig:
    """Runtime settings for HTTP calls to DRF."""

    api_base_url: str
    access_token: str


def load_config() -> McpServerConfig:
    """Load config from environment (set by the assistant host process)."""
    base = os.environ.get("TICKET_API_BASE_URL", "http://localhost:8002/api/v1")
    token = os.environ.get("ASSISTANT_USER_JWT", "").strip()
    if not token:
        msg = "ASSISTANT_USER_JWT is not set; cannot call the ticket API."
        raise RuntimeError(msg)
    return McpServerConfig(
        api_base_url=base.rstrip("/"),
        access_token=token,
    )
