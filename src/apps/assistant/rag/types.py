"""Shared types for the RAG pipeline."""

from dataclasses import dataclass


@dataclass(frozen=True)
class TextChunk:
    """A slice of a knowledge-base document ready for embedding."""

    chunk_id: str
    text: str
    source: str
    section_title: str
    document_type: str
    synthetic: bool = True
