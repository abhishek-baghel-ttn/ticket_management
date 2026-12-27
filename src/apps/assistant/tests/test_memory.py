"""Tests for conversation memory in grounded chat (Phase 4)."""

from unittest.mock import MagicMock

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.assistant.llm import set_llm_client
from apps.assistant.memory import format_transcript
from apps.assistant.models import Message
from apps.assistant.rag.retrieve import RetrievedChunk
from apps.assistant.services import conversation_create, message_create
from apps.users.models import User


@pytest.fixture
def mock_llm() -> MagicMock:
    client = MagicMock()
    client.generate.return_value = (
        "P1 Critical has a 30 minute response target (source: 02_priority_and_sla.md)."
    )
    set_llm_client(client)
    yield client
    set_llm_client(None)


@pytest.fixture
def indexed_chroma(monkeypatch: pytest.MonkeyPatch) -> None:
    class FakeCollection:
        def count(self) -> int:
            return 3

    monkeypatch.setattr(
        "apps.assistant.services.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.services.get_collection",
        lambda _client: FakeCollection(),
    )


@pytest.mark.django_db
def test_format_transcript() -> None:
    user = User.objects.create_user(
        email="u@example.com",
        password="x",
        name="U",
        role=User.Role.REQUESTOR,
    )
    conversation = conversation_create(user, title="t")
    message_create(user, conversation, role=Message.Role.USER, content="Hello")
    message_create(user, conversation, role=Message.Role.ASSISTANT, content="Hi there")
    messages = list(conversation.messages.order_by("created_at"))
    text = format_transcript(messages)
    assert "User: Hello" in text
    assert "Assistant: Hi there" in text


@pytest.mark.django_db
def test_second_turn_includes_prior_message_in_llm_prompt(
    api_client: APIClient,
    requestor_user: User,
    mock_llm: MagicMock,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chunk = RetrievedChunk(
        text="P1 Critical | 30 minutes",
        source="02_priority_and_sla.md",
        section_title="SLA",
        document_type="policy",
        similarity=0.9,
    )
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [chunk])

    conversation = conversation_create(requestor_user, title="SLA chat")
    message_create(
        requestor_user,
        conversation,
        role=Message.Role.USER,
        content="What is the P1 SLA response time?",
    )
    message_create(
        requestor_user,
        conversation,
        role=Message.Role.ASSISTANT,
        content="30 minutes for P1.",
    )

    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
        reverse("assistant-chat"),
        {
            "message": "Can you repeat that in one sentence?",
            "conversation_id": conversation.pk,
        },
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    mock_llm.generate.assert_called_once()
    human = mock_llm.generate.call_args.kwargs["human"]
    assert "Recent messages (untrusted context" in human
    assert "P1 SLA response time" in human
    assert "Current question:" in human
    assert "repeat that" in human


@pytest.mark.django_db
def test_long_thread_triggers_summary(
    requestor_user: User,
    mock_llm: MagicMock,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
    settings,
) -> None:
    settings.ASSISTANT_MEMORY_RECENT_MESSAGES = 2
    settings.ASSISTANT_MEMORY_SUMMARIZE_AFTER_MESSAGES = 4

    chunk = RetrievedChunk(
        text="policy",
        source="02_priority_and_sla.md",
        section_title="SLA",
        document_type="policy",
        similarity=0.9,
    )
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [chunk])

    mock_llm.generate.side_effect = [
        "User asked about SLAs and refunds.",
        "Answer grounded in KB.",
    ]

    conversation = conversation_create(requestor_user, title="long")
    for index in range(4):
        message_create(
            requestor_user,
            conversation,
            role=Message.Role.USER,
            content=f"Question {index}",
        )
        message_create(
            requestor_user,
            conversation,
            role=Message.Role.ASSISTANT,
            content=f"Answer {index}",
        )

    api_client = APIClient()
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
        reverse("assistant-chat"),
        {"message": "Follow up", "conversation_id": conversation.pk},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert mock_llm.generate.call_count == 2
    conversation.refresh_from_db()
    assert conversation.summary == "User asked about SLAs and refunds."
    assert conversation.summary_through_message_id > 0
