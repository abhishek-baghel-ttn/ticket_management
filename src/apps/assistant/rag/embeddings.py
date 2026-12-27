"""Sentence-transformer embeddings for local RAG indexing."""

from typing import TYPE_CHECKING, Protocol

from django.conf import settings

if TYPE_CHECKING:
    from chromadb.api.types import EmbeddingFunction


class SupportsEmbed(Protocol):
    """Minimal embedding callable used by Chroma."""

    def __call__(self, input: list[str]) -> list[list[float]]:
        """Embed a batch of texts."""
        ...


def build_sentence_transformer_embedding() -> "EmbeddingFunction":
    """Create a Chroma-compatible embedding function from settings."""
    from chromadb.utils.embedding_functions import (
        SentenceTransformerEmbeddingFunction,
    )

    return SentenceTransformerEmbeddingFunction(
        model_name=settings.EMBEDDING_MODEL,
    )
