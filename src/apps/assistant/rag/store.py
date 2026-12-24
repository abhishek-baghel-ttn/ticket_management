"""Chroma persistence for knowledge-base chunks."""

from pathlib import Path
from typing import TYPE_CHECKING

from django.conf import settings

from apps.assistant.rag.chunking import load_knowledge_chunks
from apps.assistant.rag.embeddings import (
    SupportsEmbed,
    build_sentence_transformer_embedding,
)
from apps.assistant.rag.types import TextChunk

if TYPE_CHECKING:
    import chromadb
    from chromadb import Collection

COLLECTION_NAME = "support_assistant_kb"


def get_chroma_client(*, path: str | None = None) -> "chromadb.PersistentClient":
    """Return a persistent Chroma client."""
    import chromadb
    from chromadb.config import Settings

    persist_path = path or settings.CHROMA_PATH
    Path(persist_path).mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(
        path=persist_path,
        settings=Settings(anonymized_telemetry=False),
    )


def get_collection(
    client: "chromadb.PersistentClient",
    *,
    embedding_function: SupportsEmbed | None = None,
) -> "Collection":
    """Get or create the knowledge-base collection (cosine similarity)."""
    ef = embedding_function or build_sentence_transformer_embedding()
    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=ef,  # type: ignore[arg-type]
        metadata={"hnsw:space": "cosine"},
    )


def reset_collection(client: "chromadb.PersistentClient") -> None:
    """Delete and recreate an empty collection."""
    try:
        client.delete_collection(COLLECTION_NAME)
    except ValueError:
        # Collection did not exist yet on first ingest.
        pass


def ingest_chunks(
    collection: "Collection",
    chunks: list[TextChunk],
    *,
    batch_size: int = 32,
) -> int:
    """Upsert chunks into Chroma. Returns number of chunks indexed."""
    if not chunks:
        return 0
    total = 0
    for start in range(0, len(chunks), batch_size):
        batch = chunks[start : start + batch_size]
        collection.upsert(
            ids=[chunk.chunk_id for chunk in batch],
            documents=[chunk.text for chunk in batch],
            metadatas=[
                {
                    "source": chunk.source,
                    "section_title": chunk.section_title,
                    "document_type": chunk.document_type,
                    "synthetic": chunk.synthetic,
                }
                for chunk in batch
            ],
        )
        total += len(batch)
    return total


def ingest_knowledge_base(
    *,
    reset: bool = False,
    knowledge_base_path: Path | None = None,
    max_chars: int | None = None,
) -> int:
    """Load Markdown files, chunk, embed, and store in Chroma."""
    kb_path = knowledge_base_path or Path(settings.RAG_KNOWLEDGE_BASE_PATH)
    chunk_size = max_chars or settings.RAG_CHUNK_MAX_CHARS
    chunks = load_knowledge_chunks(kb_path, max_chars=chunk_size)

    client = get_chroma_client()
    if reset:
        reset_collection(client)
    collection = get_collection(client)
    return ingest_chunks(collection, chunks)
