"""Tests for RAG retrieval behaviour (Chroma mocked)."""

from typing import Any

import pytest

from apps.assistant.rag.retrieve import retrieve


class FakeCollection:
    """Minimal Chroma collection double for unit tests."""

    def __init__(self, count: int, query_result: dict[str, list[Any]]) -> None:
        self._count = count
        self._query_result = query_result

    def count(self) -> int:
        return self._count

    def query(
        self,
        *,
        query_texts: list[str],
        n_results: int,
        include: list[str],
    ) -> dict[str, list[Any]]:
        del query_texts, n_results, include
        return self._query_result


@pytest.mark.django_db
def test_retrieve_empty_when_collection_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_collection",
        lambda _client: FakeCollection(0, {}),
    )
    assert retrieve("SLA policy") == []


@pytest.mark.django_db
def test_retrieve_returns_high_similarity_chunks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    fake = FakeCollection(
        1,
        {
            "documents": [["P1 Critical response target 30 minutes."]],
            "metadatas": [
                [
                    {
                        "source": "02_priority_and_sla.md",
                        "section_title": "Priority and Illustrative SLA Policy",
                        "document_type": "policy",
                    }
                ]
            ],
            "distances": [[0.15]],
        },
    )
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_collection",
        lambda _client: fake,
    )
    chunks = retrieve("What is your ticket resolution SLA policy?")
    assert len(chunks) == 1
    assert chunks[0].source == "02_priority_and_sla.md"
    assert chunks[0].similarity == pytest.approx(0.85)


@pytest.mark.django_db
def test_retrieve_filters_low_similarity(monkeypatch: pytest.MonkeyPatch) -> None:
    fake = FakeCollection(
        1,
        {
            "documents": [["Unrelated content."]],
            "metadatas": [
                [{"source": "x.md", "section_title": "X", "document_type": "guide"}]
            ],
            "distances": [[0.95]],
        },
    )
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_chroma_client",
        lambda: object(),
    )
    monkeypatch.setattr(
        "apps.assistant.rag.retrieve.get_collection",
        lambda _client: fake,
    )
    assert retrieve("Martian refund policy") == []
