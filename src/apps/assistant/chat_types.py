"""Structured results for chat turns."""

from dataclasses import dataclass
from typing import Any

from apps.assistant.models import Conversation, Message


@dataclass(frozen=True)
class SourceCitation:
    """A knowledge-base source used in the answer."""

    source: str
    section_title: str
    document_type: str
    similarity: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "source": self.source,
            "section_title": self.section_title,
            "document_type": self.document_type,
            "similarity": round(self.similarity, 4),
        }


@dataclass(frozen=True)
class ChatTurnResult:
    """Outcome of one user message and assistant reply."""

    conversation: Conversation
    user_message: Message
    assistant_message: Message
    sources: list[SourceCitation]
    grounded_in_knowledge_base: bool
    requires_confirmation: bool = False
    confirmation_prompt: str | None = None
    pending_action: dict[str, Any] | None = None
