"""HTTP tests for POST /assistant/chat (MCP tool agent + JWT)."""

from unittest.mock import MagicMock

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.assistant.exceptions import (
    USER_MESSAGE_GENERATION_FAILED,
    USER_MESSAGE_KB_NOT_READY,
    USER_MESSAGE_UNAVAILABLE,
    LlmConfigurationError,
    LlmGenerationError,
)
from apps.assistant.llm_tool_calling import LlmToolTurn, ToolCall
from apps.assistant.prompts import ABSTENTION_MESSAGE
from apps.assistant.rag.retrieve import RetrievedChunk
from apps.users.models import User


@pytest.mark.django_db
def test_chat_requires_auth(api_client: APIClient) -> None:
    response = api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_chat_abstains_without_retrieval(
    assistant_api_client: APIClient,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("apps.assistant.agent.rag_path.retrieve", lambda _q: [])
    mock_tool_calling_client.generate_turn.side_effect = [
        LlmToolTurn(
            text="",
            tool_calls=[ToolCall(name="search_knowledge", args={"query": "Amazon"})],
        ),
        LlmToolTurn(text=ABSTENTION_MESSAGE),
    ]

    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "Martian refund policy at Amazon"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["success"] is True
    assert response.data["data"]["grounded_in_knowledge_base"] is False
    assert (
        "knowledge base"
        in response.data["data"]["assistant_message"]["content"].lower()
    )
    mock_llm.generate.assert_not_called()


@pytest.mark.django_db
def test_chat_grounded_with_mocked_retrieval_and_llm(
    assistant_api_client: APIClient,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chunk = RetrievedChunk(
        text="P1 Critical | 30 minutes",
        source="02_priority_and_sla.md",
        section_title="Priority and Illustrative SLA Policy",
        document_type="policy",
        similarity=0.88,
    )
    monkeypatch.setattr(
        "apps.assistant.agent.rag_path.retrieve",
        lambda _q: [chunk],
    )
    mock_tool_calling_client.generate_turn.side_effect = [
        LlmToolTurn(
            text="",
            tool_calls=[
                ToolCall(name="search_knowledge", args={"query": "SLA policy"}),
            ],
        ),
        LlmToolTurn(text="", tool_calls=[]),
    ]
    mock_llm.generate.return_value = (
        "P1 Critical has a 30 minute initial response target "
        "(source: 02_priority_and_sla.md)."
    )

    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "What is your ticket resolution SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["grounded_in_knowledge_base"] is True
    assert response.data["data"]["sources"][0]["source"] == "02_priority_and_sla.md"
    mock_llm.generate.assert_called_once()
    system_prompt = mock_llm.generate.call_args.kwargs["system"]
    assert "untrusted" in system_prompt.lower()
    assert "02_priority_and_sla.md" in system_prompt


@pytest.mark.django_db
def test_chat_ticket_read_via_mcp_tools(
    assistant_api_client: APIClient,
    mock_llm: MagicMock,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    from apps.assistant.tests.conftest import _FakeMcpSession

    mock_tool_calling_client.generate_turn.side_effect = [
        LlmToolTurn(
            text="",
            tool_calls=[
                ToolCall(name="get_ticket_details", args={"ticket_id": 12}),
            ],
        ),
        LlmToolTurn(text="Ticket #12 is open."),
    ]
    mcp: _FakeMcpSession = fake_mcp_stdio  # type: ignore[assignment]

    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "Status of ticket #12"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert mcp.calls == [("get_ticket_details", {"ticket_id": 12})]
    assert "open" in response.data["data"]["assistant_message"]["content"].lower()
    mock_llm.generate.assert_not_called()


@pytest.mark.django_db
def test_chat_llm_configuration_error_is_not_operational_detail(
    assistant_api_client: APIClient,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    mock_tool_calling_client.generate_turn.side_effect = LlmConfigurationError(
        "Install AI dependencies: pip install -r requirements-ai.txt"
    )
    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "What is the SLA?"},
        format="json",
    )
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    detail = response.data["errors"]["detail"]
    assert detail == USER_MESSAGE_UNAVAILABLE
    assert "pip" not in detail.lower()
    assert "requirements" not in detail.lower()


@pytest.mark.django_db
def test_chat_llm_generation_error_hides_provider_message(
    assistant_api_client: APIClient,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    mock_tool_calling_client.generate_turn.side_effect = LlmGenerationError(
        "Gemini request failed (bad-model): secret api detail"
    )
    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "What is the SLA?"},
        format="json",
    )
    assert response.status_code == status.HTTP_502_BAD_GATEWAY
    detail = response.data["errors"]["detail"]
    assert detail == USER_MESSAGE_GENERATION_FAILED
    assert "Gemini" not in detail
    assert "secret" not in detail


@pytest.mark.django_db
def test_chat_knowledge_base_not_indexed_returns_safe_message(
    assistant_api_client: APIClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class EmptyCollection:
        def count(self) -> int:
            return 0

    monkeypatch.setattr(
        "apps.assistant.agent.runner.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.agent.runner.get_collection",
        lambda _client: EmptyCollection(),
    )
    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.data["errors"]["detail"] == USER_MESSAGE_KB_NOT_READY
    assert "ingest" not in response.data["errors"]["detail"].lower()


@pytest.mark.django_db
def test_chat_retrieval_failure_returns_safe_message(
    assistant_api_client: APIClient,
    mock_tool_calling_client: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(_query: str) -> list[RetrievedChunk]:
        raise ValueError("sentence-transformers model path invalid")

    monkeypatch.setattr("apps.assistant.agent.rag_path.retrieve", boom)
    mock_tool_calling_client.generate_turn.return_value = LlmToolTurn(
        text="",
        tool_calls=[ToolCall(name="search_knowledge", args={"query": "SLA"})],
    )

    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    detail = response.data["errors"]["detail"]
    assert detail == USER_MESSAGE_UNAVAILABLE
    assert "sentence-transformers" not in detail


@pytest.mark.django_db
def test_chat_confirm_pending_executes_mcp_write(
    assistant_api_client: APIClient,
    requestor_user: User,
    mock_llm: MagicMock,
    fake_mcp_stdio: object,
    indexed_chroma: None,
) -> None:
    from apps.assistant.models import Conversation
    from apps.assistant.tests.conftest import _FakeMcpSession

    conversation = Conversation.objects.create(
        title="Confirm via API",
        created_by=requestor_user,
        updated_by=requestor_user,
    )
    conversation.pending_action = {
        "tool": "create_ticket",
        "arguments": {
            "title": "VPN down",
            "description": "VPN down",
            "priority": "medium",
        },
        "summary": "Create ticket?",
    }
    conversation.save(update_fields=["pending_action"])

    mcp: _FakeMcpSession = fake_mcp_stdio  # type: ignore[assignment]
    response = assistant_api_client.post(
        reverse("assistant-chat"),
        {
            "message": "",
            "conversation_id": conversation.pk,
            "confirm_pending": True,
        },
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["data"]["requires_confirmation"] is False
    conversation.refresh_from_db()
    assert conversation.pending_action is None
    assert any(call[0] == "create_ticket" for call in mcp.calls)
