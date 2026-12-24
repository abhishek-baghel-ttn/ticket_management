"""Tests for grounded chat API (Phase 2)."""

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
from apps.assistant.llm import set_llm_client
from apps.assistant.rag.retrieve import RetrievedChunk
from apps.users.models import User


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
def mock_llm() -> MagicMock:
    client = MagicMock()
    client.generate.return_value = (
        "P1 Critical has a 30 minute initial response target "
        "(source: 02_priority_and_sla.md)."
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
def test_chat_requires_auth(api_client: APIClient) -> None:
    response = api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.django_db
def test_chat_abstains_without_retrieval(
    api_client: APIClient,
    requestor_user: User,
    mock_llm: MagicMock,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [])
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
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
    api_client: APIClient,
    requestor_user: User,
    mock_llm: MagicMock,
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
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [chunk])
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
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
def test_chat_llm_configuration_error_is_not_operational_detail(
    api_client: APIClient,
    requestor_user: User,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chunk = RetrievedChunk(
        text="P1 Critical | 30 minutes",
        source="02_priority_and_sla.md",
        section_title="SLA",
        document_type="policy",
        similarity=0.88,
    )
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [chunk])

    def fail_config(_self, *, system: str, human: str) -> str:
        raise LlmConfigurationError(
            "Install AI dependencies: pip install -r requirements-ai.txt"
        )

    monkeypatch.setattr(
        "apps.assistant.services.get_llm_client",
        lambda: type("C", (), {"generate": fail_config})(),
    )
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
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
    api_client: APIClient,
    requestor_user: User,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    chunk = RetrievedChunk(
        text="P1 Critical | 30 minutes",
        source="02_priority_and_sla.md",
        section_title="SLA",
        document_type="policy",
        similarity=0.88,
    )
    monkeypatch.setattr("apps.assistant.services.retrieve", lambda _q: [chunk])

    def fail_generate(_self, *, system: str, human: str) -> str:
        raise LlmGenerationError("Gemini request failed (bad-model): secret api detail")

    monkeypatch.setattr(
        "apps.assistant.services.get_llm_client",
        lambda: type("C", (), {"generate": fail_generate})(),
    )
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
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
    api_client: APIClient,
    requestor_user: User,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class EmptyCollection:
        def count(self) -> int:
            return 0

    monkeypatch.setattr(
        "apps.assistant.services.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.services.get_collection",
        lambda _client: EmptyCollection(),
    )
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    assert response.data["errors"]["detail"] == USER_MESSAGE_KB_NOT_READY
    assert "ingest" not in response.data["errors"]["detail"].lower()


@pytest.mark.django_db
def test_chat_retrieval_failure_returns_safe_message(
    api_client: APIClient,
    requestor_user: User,
    indexed_chroma: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def boom(_query: str) -> list:
        raise ValueError("sentence-transformers model path invalid")

    monkeypatch.setattr("apps.assistant.services.retrieve", boom)
    api_client.force_authenticate(user=requestor_user)
    response = api_client.post(
        reverse("assistant-chat"),
        {"message": "SLA policy?"},
        format="json",
    )
    assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
    detail = response.data["errors"]["detail"]
    assert detail == USER_MESSAGE_UNAVAILABLE
    assert "sentence-transformers" not in detail
