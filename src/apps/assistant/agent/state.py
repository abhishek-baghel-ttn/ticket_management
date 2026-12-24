"""LangGraph state for one in-process agent turn."""

from dataclasses import dataclass
from typing import Any, TypedDict

from apps.assistant.chat_types import SourceCitation
from apps.assistant.llm import LlmClient
from apps.assistant.models import Conversation
from apps.users.models import User


@dataclass
class AgentRunContext:
    """Non-serialized dependencies for graph nodes."""

    user: User
    conversation: Conversation
    llm_client: LlmClient
    access_token: str


class AgentState(TypedDict, total=False):
    """Mutable state passed between LangGraph nodes."""

    context: AgentRunContext
    user_message: str
    confirm_pending: bool
    cancel_pending: bool
    route: str
    ticket_id: int | None
    write_tool: str | None
    write_args: dict[str, Any] | None
    search_args: dict[str, Any] | None
    finished: bool
    assistant_text: str
    sources: list[SourceCitation]
    grounded: bool
    requires_confirmation: bool
    confirmation_prompt: str
    pending_action: dict[str, Any]
