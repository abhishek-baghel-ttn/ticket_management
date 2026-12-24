"""Domain exceptions for the assistant app."""

USER_MESSAGE_UNAVAILABLE = (
    "The support assistant is temporarily unavailable. Please try again later."
)
USER_MESSAGE_GENERATION_FAILED = (
    "We couldn't generate a reply right now. Please try again in a moment."
)
USER_MESSAGE_KB_NOT_READY = (
    "The support assistant is still being set up. Please try again later."
)


class AssistantError(Exception):
    """Base class for assistant failures."""

    default_user_message: str = USER_MESSAGE_UNAVAILABLE

    def __init__(
        self,
        internal_message: str,
        *,
        user_message: str | None = None,
    ) -> None:
        self.internal_message = internal_message
        self.user_message = user_message or self.default_user_message
        super().__init__(internal_message)


class KnowledgeBaseNotIndexedError(AssistantError):
    """Chroma has no chunks — run ingest_knowledge_base first."""

    default_user_message = USER_MESSAGE_KB_NOT_READY


class RetrievalError(AssistantError):
    """Embedding retrieval or vector store access failed."""


class LlmConfigurationError(AssistantError):
    """Gemini API key, model, or optional AI packages misconfigured."""


class LlmGenerationError(AssistantError):
    """The LLM provider failed to produce a response."""

    default_user_message = USER_MESSAGE_GENERATION_FAILED
