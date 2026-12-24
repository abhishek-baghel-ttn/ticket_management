"""Unit tests for Markdown chunking (no ML dependencies)."""

from pathlib import Path

import pytest
from django.conf import settings

from apps.assistant.rag.chunking import (
    chunk_markdown,
    document_type_from_source,
    load_knowledge_chunks,
)


def test_document_type_from_source() -> None:
    assert document_type_from_source("02_priority_and_sla.md") == "policy"
    assert document_type_from_source("07_faq.md") == "faq"


def test_chunk_markdown_preserves_table_with_heading() -> None:
    content = """# Priority and Illustrative SLA Policy
These are fictional assessment values.
| Priority | Meaning |
| P1 Critical | Major outage |
"""
    chunks = chunk_markdown(content, source="02_priority_and_sla.md")
    assert len(chunks) >= 1
    assert "P1 Critical" in chunks[0].text
    assert chunks[0].section_title == "Priority and Illustrative SLA Policy"
    assert chunks[0].document_type == "policy"


def test_load_knowledge_chunks_from_pack() -> None:
    kb_path = Path(settings.RAG_KNOWLEDGE_BASE_PATH)
    if not kb_path.is_dir():
        pytest.skip("Knowledge pack not present")
    chunks = load_knowledge_chunks(kb_path)
    assert len(chunks) >= 10
    sources = {chunk.source for chunk in chunks}
    assert "02_priority_and_sla.md" in sources
