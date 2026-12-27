"""Settings path resolution for assistant data directories."""

from pathlib import Path

from django.conf import settings


def test_chroma_and_rag_paths_are_absolute() -> None:
    """Data paths must be absolute (gunicorn cwd differs from manage.py)."""
    chroma = Path(settings.CHROMA_PATH)
    kb = Path(settings.RAG_KNOWLEDGE_BASE_PATH)
    assert chroma.is_absolute()
    assert kb.is_absolute()
    assert chroma.parent.name == "data"
    assert kb.name == "support_assistant_rag_knowledge_base"
