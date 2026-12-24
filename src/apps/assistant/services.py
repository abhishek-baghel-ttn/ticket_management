"""Assistant write operations."""

from django.db import transaction

from apps.assistant.chat_types import ChatTurnResult, SourceCitation
from apps.assistant.exceptions import (
    KnowledgeBaseNotIndexedError,
    RetrievalError,
)
from apps.assistant.llm import LlmClient, get_llm_client
from apps.assistant.memory import (
    build_memory_context,
    prior_messages_list,
    try_summarize_conversation,
)
from apps.assistant.models import Conversation, Message
from apps.assistant.prompts import ABSTENTION_MESSAGE, build_grounded_prompt
from apps.assistant.rag.retrieve import RetrievedChunk, retrieve
from apps.assistant.rag.store import get_chroma_client, get_collection
from apps.assistant.selectors import get_conversation_for_user
from apps.users.models import User


@transaction.atomic
def conversation_create(user: User, *, title: str = "") -> Conversation:
    """Start a new conversation for the user."""
    return Conversation.objects.create(
        title=title,
        created_by=user,
        updated_by=user,
    )


@transaction.atomic
def message_create(
    user: User,
    conversation: Conversation,
    *,
    role: str,
    content: str,
) -> Message:
    """Append a message to a conversation and touch conversation audit fields."""
    message = Message.objects.create(
        conversation=conversation,
        role=role,
        content=content,
    )
    conversation.updated_by = user
    conversation.save(update_fields=["updated_by", "updated_at"])
    return message


def _conversation_for_turn(
    user: User,
    *,
    conversation_id: int | None,
    first_message: str,
) -> Conversation:
    if conversation_id is not None:
        return get_conversation_for_user(user, conversation_id)
    title = first_message.strip()[:255]
    return conversation_create(user, title=title)


def _chunks_to_sources(chunks: list[RetrievedChunk]) -> list[SourceCitation]:
    return [
        SourceCitation(
            source=chunk.source,
            section_title=chunk.section_title,
            document_type=chunk.document_type,
            similarity=chunk.similarity,
        )
        for chunk in chunks
    ]


def _indexed_chunk_count() -> int:
    try:
        collection = get_collection(get_chroma_client())
        return collection.count()
    except Exception as exc:  # noqa: BLE001 — wrap infrastructure failures
        raise RetrievalError(f"Vector store unavailable: {exc!s}") from exc


def _retrieve_chunks(query: str) -> list[RetrievedChunk]:
    try:
        return retrieve(query)
    except Exception as exc:  # noqa: BLE001 — embeddings/Chroma failures
        raise RetrievalError(f"Retrieval failed: {exc!s}") from exc


def chat_turn(
    user: User,
    *,
    message: str,
    conversation_id: int | None = None,
    access_token: str = "",
    confirm_pending: bool = False,
    cancel_pending: bool = False,
    llm_client: LlmClient | None = None,
) -> ChatTurnResult:
    """
    Handle one user message: retrieve RAG context, generate reply, persist messages.

    When retrieval returns no chunks, respond with a fixed abstention (no LLM call).
    Multi-turn threads inject conversation memory into the grounded prompt (Phase 4).
    With a Bearer access token, routes through the LangGraph agent (Phase 5).
    """
    if access_token:
        from apps.assistant.agent.runner import run_agent_turn

        return run_agent_turn(
            user,
            message=message,
            access_token=access_token,
            conversation_id=conversation_id,
            confirm_pending=confirm_pending,
            cancel_pending=cancel_pending,
            llm_client=llm_client,
        )

    trimmed = message.strip()

    if _indexed_chunk_count() == 0:
        raise KnowledgeBaseNotIndexedError(
            "Chroma collection is empty; knowledge base ingest has not been run."
        )

    chunks = _retrieve_chunks(trimmed)
    conversation = _conversation_for_turn(
        user,
        conversation_id=conversation_id,
        first_message=trimmed,
    )
    client = llm_client or get_llm_client()
    prior_messages = prior_messages_list(conversation)
    memory = build_memory_context(conversation, prior_messages=prior_messages)

    user_message = message_create(
        user,
        conversation,
        role=Message.Role.USER,
        content=trimmed,
    )

    sources = _chunks_to_sources(chunks)

    if not chunks:
        assistant_text = ABSTENTION_MESSAGE
        grounded = False
    else:
        try_summarize_conversation(conversation, prior_messages, client)
        conversation.refresh_from_db(fields=["summary", "summary_through_message_id"])
        memory = build_memory_context(conversation, prior_messages=prior_messages)
        system, human = build_grounded_prompt(
            trimmed,
            chunks,
            conversation_summary=memory.summary,
            recent_turns=memory.recent_turns,
        )
        assistant_text = client.generate(system=system, human=human)
        grounded = True

    assistant_message = message_create(
        user,
        conversation,
        role=Message.Role.ASSISTANT,
        content=assistant_text,
    )
    return ChatTurnResult(
        conversation=conversation,
        user_message=user_message,
        assistant_message=assistant_message,
        sources=sources,
        grounded_in_knowledge_base=grounded,
    )
