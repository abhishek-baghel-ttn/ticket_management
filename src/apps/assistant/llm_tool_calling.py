"""Gemini function-calling for the MCP tool agent loop."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol

from django.conf import settings
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from apps.assistant.exceptions import LlmConfigurationError, LlmGenerationError


@dataclass(frozen=True)
class ToolCall:
    name: str
    args: dict[str, Any]


@dataclass
class LlmToolTurn:
    """One model response: natural language and/or tool calls."""

    text: str
    tool_calls: list[ToolCall] = field(default_factory=list)


class ToolCallingClient(Protocol):
    """Interface for the agent tool loop (mocked in tests)."""

    def generate_turn(
        self,
        *,
        messages: list[Any],
        tool_schemas: list[dict[str, Any]],
    ) -> LlmToolTurn:
        ...


def _content_text(content: Any) -> str:
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = [
            part.get("text", "")
            for part in content
            if isinstance(part, dict) and part.get("text")
        ]
        return "\n".join(parts).strip()
    return ""


def _langchain_messages_to_genai(
    messages: list[Any],
) -> tuple[str, list[Any]]:
    """Map chat history to google-genai Content (text only — no functionCall replay)."""
    from google.genai import types

    system_lines: list[str] = []
    contents: list[types.Content] = []

    for message in messages:
        if isinstance(message, SystemMessage):
            system_lines.append(str(message.content))
        elif isinstance(message, HumanMessage):
            contents.append(
                types.Content(
                    role="user",
                    parts=[types.Part(text=str(message.content))],
                )
            )
        elif isinstance(message, AIMessage):
            text = _content_text(message.content)
            if text:
                contents.append(
                    types.Content(
                        role="model",
                        parts=[types.Part(text=text)],
                    )
                )
        else:
            text = str(getattr(message, "content", message))
            contents.append(
                types.Content(role="user", parts=[types.Part(text=text)])
            )

    return "\n\n".join(system_lines).strip(), contents


class GoogleGenaiToolCallingClient:
    """
    Gemini tool calls via the official google-genai SDK.

    History is text-only so gemini-3.5-flash-lite never sees replayed functionCall
    parts without thought_signature (LangChain can trigger that 400).
    """

    def __init__(self) -> None:
        if not settings.GOOGLE_API_KEY:
            raise LlmConfigurationError("GOOGLE_API_KEY is not set.")
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:
            raise LlmConfigurationError(
                "Install google-genai (requirements-ai.txt) for Gemini tool calling."
            ) from exc
        self._types = types
        self._client = genai.Client(api_key=settings.GOOGLE_API_KEY)

    def generate_turn(
        self,
        *,
        messages: list[Any],
        tool_schemas: list[dict[str, Any]],
    ) -> LlmToolTurn:
        types = self._types
        system_instruction, contents = _langchain_messages_to_genai(messages)

        config_kwargs: dict[str, Any] = {"temperature": 0.2}
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction

        if tool_schemas:
            declarations = [
                types.FunctionDeclaration(
                    name=schema["name"],
                    description=schema["description"],
                    parameters_json_schema=schema["parameters"],
                )
                for schema in tool_schemas
            ]
            config_kwargs["tools"] = [types.Tool(function_declarations=declarations)]
            config_kwargs["automatic_function_calling"] = (
                types.AutomaticFunctionCallingConfig(disable=True)
            )

        config = types.GenerateContentConfig(**config_kwargs)

        try:
            response = self._client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=contents,
                config=config,
            )
        except Exception as exc:  # noqa: BLE001
            detail = str(exc).strip() or exc.__class__.__name__
            raise LlmGenerationError(
                f"Gemini tool-call request failed ({settings.GEMINI_MODEL}): "
                f"{detail[:800]}"
            ) from exc

        text_parts: list[str] = []
        calls: list[ToolCall] = []
        candidate = None
        if response.candidates:
            candidate = response.candidates[0]
        if candidate and candidate.content and candidate.content.parts:
            for part in candidate.content.parts:
                if part.text:
                    text_parts.append(part.text)
                if part.function_call:
                    name = part.function_call.name or ""
                    args = dict(part.function_call.args or {})
                    if name:
                        calls.append(ToolCall(name=name, args=args))

        text = "\n".join(text_parts).strip()
        return LlmToolTurn(text=text, tool_calls=calls)


class GeminiToolCallingClient:
    """Fallback: LangChain (avoid for gemini-3.5 multi-turn tools)."""

    def generate_turn(
        self,
        *,
        messages: list[Any],
        tool_schemas: list[dict[str, Any]],
    ) -> LlmToolTurn:
        if not settings.GOOGLE_API_KEY:
            raise LlmConfigurationError("GOOGLE_API_KEY is not set.")
        try:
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
        if tool_schemas:
            model = model.bind_tools(tool_schemas)
        try:
            response = model.invoke(messages)
        except Exception as exc:  # noqa: BLE001
            detail = str(exc).strip() or exc.__class__.__name__
            raise LlmGenerationError(
                f"Gemini tool-call request failed ({settings.GEMINI_MODEL}): "
                f"{detail[:800]}"
            ) from exc

        if not isinstance(response, AIMessage):
            text = str(getattr(response, "content", response)).strip()
            return LlmToolTurn(text=text or "I don't have a reply for that.")

        text = _content_text(response.content)
        calls: list[ToolCall] = []
        for call in response.tool_calls or []:
            name = str(call.get("name", ""))
            args = dict(call.get("args") or {})
            if name:
                calls.append(ToolCall(name=name, args=args))
        return LlmToolTurn(text=text, tool_calls=calls)


_default_tool_client: ToolCallingClient | None = None


def _build_default_client() -> ToolCallingClient:
    try:
        from google import genai  # noqa: F401

        return GoogleGenaiToolCallingClient()
    except ImportError:
        return GeminiToolCallingClient()


def get_tool_calling_client() -> ToolCallingClient:
    global _default_tool_client  # noqa: PLW0603
    if _default_tool_client is None:
        _default_tool_client = _build_default_client()
    return _default_tool_client


def set_tool_calling_client(client: ToolCallingClient | None) -> None:
    global _default_tool_client  # noqa: PLW0603
    _default_tool_client = client
