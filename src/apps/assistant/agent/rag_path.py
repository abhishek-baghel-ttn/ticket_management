"""RAG-only reply generation (shared by legacy chat and agent router)."""

from apps.assistant.chat_types import SourceCitation
from apps.assistant.llm import LlmClient
from apps.assistant.memory import (
    build_memory_context,
    prior_messages_list,
    try_summarize_conversation,
)
from apps.assistant.models import Conversation
from apps.assistant.prompts import ABSTENTION_MESSAGE, build_grounded_prompt
from apps.assistant.rag.retrieve import RetrievedChunk, retrieve


def chunks_to_sources(chunks: list[RetrievedChunk]) -> list[SourceCitation]:
    return [
        SourceCitation(
            source=chunk.source,
            section_title=chunk.section_title,
            document_type=chunk.document_type,
            similarity=chunk.similarity,
        )
        for chunk in chunks
    ]


def retrieve_chunks(query: str) -> list[RetrievedChunk]:
    return retrieve(query)


def generate_rag_reply(
    conversation: Conversation,
    user_question: str,
    chunks: list[RetrievedChunk],
    llm_client: LlmClient,
) -> tuple[str, list[SourceCitation], bool]:
    """Produce assistant text from KB chunks and conversation memory."""
    sources = chunks_to_sources(chunks)
    if not chunks:
        return ABSTENTION_MESSAGE, sources, False

    prior_messages = prior_messages_list(conversation)
    try_summarize_conversation(conversation, prior_messages, llm_client)
    conversation.refresh_from_db(fields=["summary", "summary_through_message_id"])
    memory = build_memory_context(conversation, prior_messages=prior_messages)
    system, human = build_grounded_prompt(
        user_question,
        chunks,
        conversation_summary=memory.summary,
        recent_turns=memory.recent_turns,
    )
    text = llm_client.generate(system=system, human=human)
    return text, sources, True
