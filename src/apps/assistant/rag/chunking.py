"""Load Markdown knowledge files and split into retrieval-friendly chunks."""

import re
from pathlib import Path

from apps.assistant.rag.types import TextChunk

_HEADING_SPLIT = re.compile(r"(?=^#{1,3}\s)", re.MULTILINE)
_SKIP_FILES = frozenset({"README.md"})


def document_type_from_source(source: str) -> str:
    """Infer document_type metadata from the file name."""
    name = source.lower()
    if "faq" in name:
        return "faq"
    if any(
        token in name for token in ("sla", "priority", "lifecycle", "roles", "access")
    ):
        return "policy"
    if "troubleshooting" in name or "creation" in name:
        return "guide"
    if "boundaries" in name:
        return "policy"
    return "guide"


def _split_long_body(body: str, *, max_chars: int) -> list[str]:
    """Split oversized sections on paragraph boundaries."""
    if len(body) <= max_chars:
        return [body]
    paragraphs = [part.strip() for part in body.split("\n\n") if part.strip()]
    if not paragraphs:
        return [body[:max_chars]]
    parts: list[str] = []
    current = ""
    for paragraph in paragraphs:
        candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
        if len(candidate) <= max_chars:
            current = candidate
            continue
        if current:
            parts.append(current)
        if len(paragraph) <= max_chars:
            current = paragraph
        else:
            for offset in range(0, len(paragraph), max_chars):
                parts.append(paragraph[offset : offset + max_chars])
            current = ""
    if current:
        parts.append(current)
    return parts


def chunk_markdown(
    content: str,
    *,
    source: str,
    max_chars: int = 1200,
) -> list[TextChunk]:
    """Split one Markdown file into heading-aware chunks."""
    document_type = document_type_from_source(source)
    sections = _HEADING_SPLIT.split(content.strip())
    chunks: list[TextChunk] = []
    index = 0
    for section in sections:
        section = section.strip()
        if not section:
            continue
        lines = section.splitlines()
        section_title = lines[0].lstrip("#").strip() if lines else source
        for part in _split_long_body(section, max_chars=max_chars):
            chunk_id = f"{source}::{index}"
            chunks.append(
                TextChunk(
                    chunk_id=chunk_id,
                    text=part,
                    source=source,
                    section_title=section_title,
                    document_type=document_type,
                )
            )
            index += 1
    return chunks


def load_knowledge_chunks(
    knowledge_base_path: Path,
    *,
    max_chars: int = 1200,
) -> list[TextChunk]:
    """Load all Markdown files from the synthetic knowledge pack."""
    if not knowledge_base_path.is_dir():
        msg = f"Knowledge base directory not found: {knowledge_base_path}"
        raise FileNotFoundError(msg)

    all_chunks: list[TextChunk] = []
    for path in sorted(knowledge_base_path.glob("*.md")):
        if path.name in _SKIP_FILES:
            continue
        content = path.read_text(encoding="utf-8")
        all_chunks.extend(
            chunk_markdown(content, source=path.name, max_chars=max_chars)
        )
    return all_chunks
