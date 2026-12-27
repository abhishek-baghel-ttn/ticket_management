"""Tool-loop routing: multi-round reads and reply path after MCP tools."""

from unittest.mock import MagicMock, patch

import pytest

from apps.assistant.agent.write_prepare import prepare_write_action
from apps.assistant.llm_tool_calling import LlmToolTurn, ToolCall
from apps.assistant.services import chat_turn
from apps.users.models import User


@pytest.mark.django_db
def test_ticket_tool_reply_skips_grounded_rag_regeneration(
    agent_user: User,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    mock_tool_calling_client.generate_turn.side_effect = [
        LlmToolTurn(
            text="",
            tool_calls=[ToolCall(name="get_ticket_details", args={"ticket_id": 1})],
        ),
        LlmToolTurn(text="Ticket #1 is open."),
    ]

    result = chat_turn(
        agent_user,
        message="What is the status of ticket #1?",
        access_token="fake-jwt",
    )

    assert "open" in result.assistant_message.content.lower()
    mock_llm.generate.assert_not_called()


@pytest.mark.django_db
@patch("apps.assistant.agent.write_prepare.run_ticket_tool")
def test_read_tools_run_before_write_in_same_turn(
    mock_tool: MagicMock,
    agent_user: User,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    from apps.assistant.tests.conftest import _FakeMcpSession

    mock_tool.return_value = {
        "ok": True,
        "data": {"id": 99, "status": "open", "title": "Printer jam"},
    }

    mock_tool_calling_client.generate_turn.side_effect = [
        LlmToolTurn(
            text="",
            tool_calls=[
                ToolCall(name="search_tickets", args={"search": "printer jam"}),
                ToolCall(
                    name="update_ticket_status",
                    args={"ticket_id": 99, "status": "in_progress"},
                ),
            ],
        ),
        LlmToolTurn(
            text="Mark ticket #99 in progress?",
            tool_calls=[
                ToolCall(
                    name="update_ticket_status",
                    args={"ticket_id": 99, "status": "in_progress"},
                ),
            ],
        ),
    ]

    mcp: _FakeMcpSession = fake_mcp_stdio  # type: ignore[assignment]

    result = chat_turn(
        agent_user,
        message='Close my ticket titled "printer jam"',
        access_token="fake-jwt",
    )

    assert mcp.calls and mcp.calls[0][0] == "search_tickets"
    assert result.requires_confirmation is True
    assert result.pending_action is not None
    assert result.pending_action["tool"] == "update_ticket_status"


@pytest.mark.django_db
def test_knowledge_search_retrieval_error_surfaces(
    agent_user: User,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from apps.assistant.exceptions import RetrievalError
    from apps.assistant.services import chat_turn

    def boom(_query: str) -> list:
        raise ValueError("embeddings unavailable")

    monkeypatch.setattr("apps.assistant.agent.rag_path.retrieve", boom)
    mock_tool_calling_client.generate_turn.return_value = LlmToolTurn(
        text="",
        tool_calls=[ToolCall(name="search_knowledge", args={"query": "SLA"})],
    )

    with pytest.raises(RetrievalError):
        chat_turn(
            agent_user,
            message="What is the SLA?",
            access_token="fake-jwt",
        )


def test_add_ticket_comment_requires_ticket_id() -> None:
    pending, prompt = prepare_write_action(
        "token",
        tool="add_ticket_comment",
        arguments={"message": "Follow-up"},
        acting_user=None,
    )
    assert pending is None
    assert "Which ticket" in prompt
