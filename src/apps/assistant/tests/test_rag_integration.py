"""End-to-end RAG ingest + retrieve (requires requirements-ai.txt)."""

from pathlib import Path

import pytest
from django.conf import settings

pytest.importorskip("sentence_transformers")
pytest.importorskip("chromadb")

from apps.assistant.rag.retrieve import retrieve  # noqa: E402
from apps.assistant.rag.store import ingest_knowledge_base  # noqa: E402


@pytest.mark.slow
@pytest.mark.django_db
def test_ingest_and_retrieve_sla_policy(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Real embeddings: SLA question should hit priority/SLA document."""
    chroma_dir = tmp_path / "chroma"
    monkeypatch.setattr(settings, "CHROMA_PATH", str(chroma_dir))

    kb_path = Path(settings.RAG_KNOWLEDGE_BASE_PATH)
    if not kb_path.is_dir():
        pytest.skip("Knowledge pack not present")

    try:
        count = ingest_knowledge_base(reset=True, knowledge_base_path=kb_path)
    except Exception as exc:  # noqa: BLE001 — offline CI / HF proxy
        message = str(exc).lower()
        if "huggingface" in message or "403" in message or "connection" in message:
            pytest.skip(f"Embedding model unavailable: {exc}")
        raise
    assert count > 0

    chunks = retrieve("What is your ticket resolution or SLA policy?")
    assert chunks
    assert any("02_priority_and_sla.md" in chunk.source for chunk in chunks)
    text_hits = ("P1", "SLA", "minutes")
    assert any(any(token in chunk.text for token in text_hits) for chunk in chunks)
