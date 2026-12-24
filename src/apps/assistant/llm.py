"""Gemini integration for grounded assistant replies."""

from typing import Protocol

from django.conf import settings

from apps.assistant.exceptions import LlmConfigurationError, LlmGenerationError


class LlmClient(Protocol):
    """Minimal interface for tests and production LLM backends."""

    def generate(self, *, system: str, human: str) -> str:
        """Return assistant text for the given prompts."""
        ...


class GeminiLlmClient:
    """Google Gemini chat via LangChain."""

    def generate(self, *, system: str, human: str) -> str:
        """Call Gemini with system + user content."""
        if not settings.GOOGLE_API_KEY:
            raise LlmConfigurationError("GOOGLE_API_KEY is not set.")

        try:
            from langchain_core.messages import HumanMessage, SystemMessage
            from langchain_google_genai import ChatGoogleGenerativeAI
        except ImportError as exc:
            raise LlmConfigurationError(
                "Optional AI packages are not installed (requirements-ai.txt)."
            ) from exc

        model = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.2,
            max_retries=0,
        )
        try:
            response = model.invoke(
                [
                    SystemMessage(content=system),
                    HumanMessage(content=human),
                ]
            )
        except Exception as exc:  # noqa: BLE001 — surface provider errors safely
            detail = str(exc).strip() or exc.__class__.__name__
            raise LlmGenerationError(
                f"Gemini request failed ({settings.GEMINI_MODEL}): {detail[:300]}"
            ) from exc

        content = response.content
        if isinstance(content, str):
            return content.strip()
        if isinstance(content, list):
            text_parts = [
                part.get("text", "")
                for part in content
                if isinstance(part, dict) and part.get("text")
            ]
            if text_parts:
                return "\n".join(text_parts).strip()
        raise LlmGenerationError("LLM returned an empty response.")


_default_client: LlmClient | None = None


def get_llm_client() -> LlmClient:
    """Return the process-default LLM client."""
    global _default_client  # noqa: PLW0603
    if _default_client is None:
        _default_client = GeminiLlmClient()
    return _default_client


def set_llm_client(client: LlmClient | None) -> None:
    """Override the default client (used in tests)."""
    global _default_client  # noqa: PLW0603
    _default_client = client
