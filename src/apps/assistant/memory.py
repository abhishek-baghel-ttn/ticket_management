"""Conversation memory for multi-turn chat (Phase 4)."""

import logging
from dataclasses import dataclass

from django.conf import settings

from apps.assistant.exceptions import AssistantError
from apps.assistant.llm import LlmClient
from apps.assistant.models import Conversation, Message
from apps.assistant.selectors import messages_for_conversation

logger = logging.getLogger(__name__)

SUMMARY_SYSTEM_PROMPT = """\
Summarize this support chat for the assistant's ongoing context.
Preserve: topics discussed, ticket numbers or IDs mentioned, user goals, and open \
questions. Use neutral third-person prose. Maximum 400 words.
Do not invent facts not present in the transcript.
"""

MAX_TRANSCRIPT_CHARS = 12_000


@dataclass(frozen=True)
class MemoryContext:
    """Prior-turn context injected into the grounded prompt."""

    summary: str
    recent_turns: list[tuple[str, str]]


def _recent_message_limit() -> int:
    return max(1, int(getattr(settings, "ASSISTANT_MEMORY_RECENT_MESSAGES", 8)))


def _summarize_after_count() -> int:
    return int(getattr(settings, "ASSISTANT_MEMORY_SUMMARIZE_AFTER_MESSAGES", 10))


def format_transcript(messages: list[Message]) -> str:
    """Serialize messages for summarization."""
    lines: list[str] = []
    for message in messages:
        role = message.role.capitalize()
        lines.append(f"{role}: {message.content}")
    text = "\n".join(lines)
    if len(text) > MAX_TRANSCRIPT_CHARS:
        return text[:MAX_TRANSCRIPT_CHARS] + "\n…(truncated)"
    return text


def build_memory_context(
    conversation: Conversation,
    *,
    prior_messages: list[Message],
) -> MemoryContext:
    """
    Build summary + recent turns from messages already stored before this turn.

    The current user message is passed separately as the question.
    """
    recent_limit = _recent_message_limit()
    recent = prior_messages[-recent_limit:] if prior_messages else []
    recent_turns = [(message.role, message.content) for message in recent]
    return MemoryContext(
        summary=conversation.summary.strip(),
        recent_turns=recent_turns,
    )


def maybe_summarize_conversation(
    conversation: Conversation,
    prior_messages: list[Message],
    llm_client: LlmClient,
) -> None:
    """
    Compress older turns into conversation.summary when the thread is long enough.

    Only folds messages not yet covered by summary_through_message_id and outside
    the recent window. Skips work when there is nothing new to fold.
    """
    threshold = _summarize_after_count()
    recent_limit = _recent_message_limit()
    if len(prior_messages) < threshold:
        return
    if len(prior_messages) <= recent_limit:
        return

    foldable_prefix = prior_messages[:-recent_limit]
    watermark = conversation.summary_through_message_id
    new_to_fold = [message for message in foldable_prefix if message.id > watermark]
    if not new_to_fold:
        return

    transcript = format_transcript(new_to_fold)
    if conversation.summary.strip():
        human = (
            f"Previous summary:\n{conversation.summary.strip()}\n\n"
            f"Additional turns to merge:\n{transcript}"
        )
    else:
        human = transcript

    new_summary = llm_client.generate(system=SUMMARY_SYSTEM_PROMPT, human=human)
    conversation.summary = new_summary.strip()
    conversation.summary_through_message_id = new_to_fold[-1].id
    conversation.save(
        update_fields=["summary", "summary_through_message_id", "updated_at"]
    )


def try_summarize_conversation(
    conversation: Conversation,
    prior_messages: list[Message],
    llm_client: LlmClient,
) -> None:
    """Run summarization without failing the chat turn on LLM errors."""
    try:
        maybe_summarize_conversation(conversation, prior_messages, llm_client)
    except AssistantError:
        logger.exception(
            "Conversation summarization failed for conversation %s",
            conversation.pk,
        )


def prior_messages_list(conversation: Conversation) -> list[Message]:
    """Chronological messages already stored for the conversation."""
    return list(messages_for_conversation(conversation))
