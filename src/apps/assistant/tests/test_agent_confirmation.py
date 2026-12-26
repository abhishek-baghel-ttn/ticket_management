"""Agent confirmation flow with mocked MCP and tool-calling LLM."""

from unittest.mock import MagicMock, patch

import pytest

from apps.assistant.llm_tool_calling import LlmToolTurn, ToolCall
from apps.assistant.services import chat_turn
from apps.users.models import User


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
    client.generate.return_value = "Ticket created successfully."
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


@pytest.mark.django_db
@patch("apps.assistant.agent.write_prepare.run_ticket_tool")
def test_create_ticket_sets_pending_confirmation(
    mock_tool: MagicMock,
    agent_user: User,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    mock_tool.return_value = {"ok": True, "data": {"results": []}}
    mock_tool_calling_client.generate_turn.return_value = LlmToolTurn(
        text="I'll create that ticket for you.",
        tool_calls=[
            ToolCall(
                name="create_ticket",
                args={
                    "title": "Printer jam",
                    "description": "Paper stuck",
                    "priority": "medium",
                },
            )
        ],
    )

    result = chat_turn(
        agent_user,
        message='Create a ticket titled "Printer jam" with medium priority',
        access_token="fake-jwt",
    )

    assert result.requires_confirmation is True
    assert result.pending_action is not None
    assert result.pending_action["tool"] == "create_ticket"
    result.conversation.refresh_from_db()
    assert result.conversation.pending_action["tool"] == "create_ticket"


@pytest.mark.django_db
def test_confirm_pending_executes_tool(
    agent_user: User,
    mock_llm: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    from apps.assistant.services import conversation_create
    from apps.assistant.tests.conftest import _FakeMcpSession

    conversation = conversation_create(agent_user, title="Confirm test")
    conversation.pending_action = {
        "tool": "create_ticket",
        "arguments": {
            "title": "VPN down",
            "description": "VPN down",
            "priority": "medium",
        },
        "summary": "Create?",
    }
    conversation.save(update_fields=["pending_action"])

    mcp: _FakeMcpSession = fake_mcp_stdio  # type: ignore[assignment]

    result = chat_turn(
        agent_user,
        message="",
        conversation_id=conversation.pk,
        access_token="fake-jwt",
        confirm_pending=True,
    )

    conversation.refresh_from_db()
    assert conversation.pending_action is None
    assert result.requires_confirmation is False
    assert any(call[0] == "create_ticket" for call in mcp.calls)


@pytest.mark.django_db
@patch("apps.assistant.agent.write_prepare.run_ticket_tool")
def test_new_message_blocked_while_pending(
    mock_tool: MagicMock,
    agent_user: User,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    mock_tool.return_value = {"ok": True, "data": {"results": []}}
    mock_tool_calling_client.generate_turn.return_value = LlmToolTurn(
        text="Confirm create?",
        tool_calls=[
            ToolCall(
                name="create_ticket",
                args={
                    "title": "Printer jam",
                    "description": "",
                    "priority": "medium",
                },
            )
        ],
    )

    first = chat_turn(
        agent_user,
        message='Create a ticket titled "Printer jam"',
        access_token="fake-jwt",
    )
    assert first.requires_confirmation is True

    second = chat_turn(
        agent_user,
        message="What is the SLA policy?",
        conversation_id=first.conversation.pk,
        access_token="fake-jwt",
    )
    assert second.requires_confirmation is True
    assert "pending action" in second.assistant_message.content.lower()
    assert second.conversation.pending_action is not None


@pytest.mark.django_db
@patch("apps.assistant.agent.write_prepare.run_ticket_tool")
def test_close_open_ticket_blocked_before_confirmation(
    mock_tool: MagicMock,
    agent_user: User,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    def side_effect(
        _token: str,
        tool: str,
        _arguments: dict,
        **_: object,
    ) -> dict:
        if tool == "get_ticket_details":
            return {"ok": True, "data": {"id": 14, "status": "open", "title": "Test"}}
        return {"ok": True, "data": {}}

    mock_tool.side_effect = side_effect
    mock_tool_calling_client.generate_turn.return_value = LlmToolTurn(
        text="I'll check closing that ticket.",
        tool_calls=[
            ToolCall(
                name="update_ticket_status",
                args={"ticket_id": 14, "status": "closed"},
            )
        ],
    )

    result = chat_turn(
        agent_user,
        message="Close ticket #14",
        access_token="fake-jwt",
    )

    assert result.requires_confirmation is False
    body = result.assistant_message.content.lower()
    assert "open" in body
    assert "cannot" in body or "allowed" in body
