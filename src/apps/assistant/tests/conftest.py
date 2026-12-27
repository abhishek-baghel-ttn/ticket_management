"""Register the `assistant` marker on all tests in this package."""

from pathlib import Path
from typing import Any
from unittest.mock import MagicMock

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.assistant.llm_tool_calling import (
    set_tool_calling_client,
)
from apps.users.models import User


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Tag assistant app tests for `pytest -m assistant`."""
    package_root = Path(__file__).resolve().parent
    for item in items:
        try:
            item.path.relative_to(package_root)
        except ValueError:
            continue
        item.add_marker(pytest.mark.assistant)


class _FakeMcpSession:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def mcp_tools(self) -> list[object]:
        return []

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        self.calls.append((name, arguments))
        return {"ok": True, "data": {"id": 99, "title": "Test", "status": "open"}}


@pytest.fixture
def fake_mcp_stdio(monkeypatch: pytest.MonkeyPatch) -> _FakeMcpSession:
    """Bypass real MCP subprocess; capture tool calls in tests."""
    fake = _FakeMcpSession()

    async def _run_with_mcp_session(
        _access_token: str,
        callback: Any,
    ) -> Any:
        return await callback(fake)

    monkeypatch.setattr(
        "apps.assistant.agent.tool_loop._mcp_session_run",
        _run_with_mcp_session,
    )
    monkeypatch.setattr(
        "apps.assistant.mcp_stdio.release_db_connections_before_mcp",
        lambda: None,
    )
    return fake


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def requestor_user(db: None) -> User:
    return User.objects.create_user(
        email="requestor@example.com",
        password="changeme123",
        name="Emily Carter",
        role=User.Role.REQUESTOR,
    )


@pytest.fixture
def assistant_api_client(
    api_client: APIClient,
    requestor_user: User,
) -> APIClient:
    """Authenticated client with Bearer JWT (same as React chat)."""
    access = str(RefreshToken.for_user(requestor_user).access_token)
    api_client.force_authenticate(user=requestor_user)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")
    return api_client


@pytest.fixture
def agent_user(db: None) -> User:
    return User.objects.create_user(
        email="agent@example.com",
        password="changeme123",
        name="Agent User",
        role=User.Role.REQUESTOR,
    )


@pytest.fixture
def mock_llm() -> MagicMock:
    from apps.assistant.llm import set_llm_client

    client = MagicMock()
    client.generate.return_value = "Grounded policy answer."
    set_llm_client(client)
    yield client
    set_llm_client(None)


@pytest.fixture
def indexed_chroma(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeCollection:
        def count(self) -> int:
            return 3

    monkeypatch.setattr(
        "apps.assistant.agent.runner.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.agent.runner.get_collection",
        lambda _client: FakeCollection(),
    )
    monkeypatch.setattr(
        "apps.assistant.agent.rag_path.retrieve",
        lambda _q: [],
    )


@pytest.fixture
def mock_tool_calling_client() -> MagicMock:
    client = MagicMock()
    set_tool_calling_client(client)
    yield client
    set_tool_calling_client(None)
