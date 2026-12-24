"""Orchestrate one agent chat turn and persist messages."""

from apps.assistant.agent.graph import get_agent_graph
from apps.assistant.agent.state import AgentRunContext, AgentState
from apps.assistant.chat_types import ChatTurnResult, SourceCitation
from apps.assistant.exceptions import (
    KnowledgeBaseNotIndexedError,
    RetrievalError,
)
from apps.assistant.llm import LlmClient, get_llm_client
from apps.assistant.models import Conversation, Message
from apps.assistant.rag.store import get_chroma_client, get_collection
from apps.assistant.selectors import get_conversation_for_user
from apps.assistant.services import conversation_create, message_create
from apps.users.models import User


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


def _indexed_chunk_count() -> int:
    try:
        collection = get_collection(get_chroma_client())
        return collection.count()
    except Exception as exc:  # noqa: BLE001
        raise RetrievalError(f"Vector store unavailable: {exc!s}") from exc


def run_agent_turn(
    user: User,
    *,
    message: str,
    access_token: str,
    conversation_id: int | None = None,
    confirm_pending: bool = False,
    cancel_pending: bool = False,
    llm_client: LlmClient | None = None,
) -> ChatTurnResult:
    """Run LangGraph agent and persist user/assistant messages."""
    if _indexed_chunk_count() == 0:
        raise KnowledgeBaseNotIndexedError(
            "Chroma collection is empty; knowledge base ingest has not been run."
        )

    trimmed = message.strip()
    if not trimmed:
        if confirm_pending:
            trimmed = "Confirm"
        elif cancel_pending:
            trimmed = "Cancel"

    conversation = _conversation_for_turn(
        user,
        conversation_id=conversation_id,
        first_message=trimmed or "Action",
    )
    client = llm_client or get_llm_client()

    user_message = message_create(
        user,
        conversation,
        role=Message.Role.USER,
        content=trimmed,
    )

    ctx = AgentRunContext(
        user=user,
        conversation=conversation,
        llm_client=client,
        access_token=access_token,
    )
    initial: AgentState = {
        "context": ctx,
        "user_message": trimmed,
        "confirm_pending": confirm_pending,
        "cancel_pending": cancel_pending,
    }
    final = get_agent_graph().invoke(initial)

    assistant_text = final.get("assistant_text", "I could not produce a reply.")
    sources: list[SourceCitation] = final.get("sources", [])
    grounded = bool(final.get("grounded", False))
    requires_confirmation = bool(final.get("requires_confirmation", False))
    confirmation_prompt = final.get("confirmation_prompt", "")
    pending_action = final.get("pending_action")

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
        requires_confirmation=requires_confirmation,
        confirmation_prompt=confirmation_prompt or None,
        pending_action=pending_action if isinstance(pending_action, dict) else None,
    )
