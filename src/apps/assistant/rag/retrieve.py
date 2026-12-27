"""Similarity search over the knowledge-base vector store."""

from dataclasses import dataclass

from django.conf import settings

from apps.assistant.rag.store import get_chroma_client, get_collection


@dataclass(frozen=True)
class RetrievedChunk:
    """One chunk returned from vector search."""

    text: str
    source: str
    section_title: str
    document_type: str
    similarity: float


def _distance_to_similarity(distance: float) -> float:
    """Convert Chroma cosine distance to a similarity score in [0, 1]."""
    return max(0.0, min(1.0, 1.0 - distance))


def retrieve(
    query: str,
    *,
    top_k: int | None = None,
    min_similarity: float | None = None,
) -> list[RetrievedChunk]:
    """
    Return knowledge-base chunks relevant to the query.

    Empty list when nothing meets min_similarity (caller should abstain).
    """
    if not query.strip():
        return []

    k = top_k or settings.RAG_TOP_K
    threshold = (
        min_similarity if min_similarity is not None else settings.RAG_MIN_SIMILARITY
    )

    client = get_chroma_client()
    collection = get_collection(client)
    if collection.count() == 0:
        return []

    result = collection.query(
        query_texts=[query.strip()],
        n_results=min(k, collection.count()),
        include=["documents", "metadatas", "distances"],
    )

    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]

    chunks: list[RetrievedChunk] = []
    for text, metadata, distance in zip(documents, metadatas, distances, strict=True):
        similarity = _distance_to_similarity(float(distance))
        if similarity < threshold:
            continue
        meta = metadata or {}
        chunks.append(
            RetrievedChunk(
                text=text,
                source=str(meta.get("source", "")),
                section_title=str(meta.get("section_title", "")),
                document_type=str(meta.get("document_type", "")),
                similarity=similarity,
            )
        )
    return chunks
