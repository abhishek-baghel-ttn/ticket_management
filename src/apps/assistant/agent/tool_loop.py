"""Gemini tool-calling loop with MCP stdio ticket tools."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from typing import Any

from django.conf import settings
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from apps.assistant.agent.rag_path import retrieve_chunks
from apps.assistant.agent.state import AgentRunContext
from apps.assistant.agent.ticket_bridge import format_tool_result_for_llm
from apps.assistant.agent.tool_schemas import (
    SEARCH_KNOWLEDGE_TOOL,
    WRITE_TOOLS,
    coerce_tool_args,
    knowledge_tool_schema,
    mcp_tool_to_schema,
)
from apps.assistant.agent.write_prepare import prepare_write_action
from apps.assistant.chat_types import SourceCitation
from apps.assistant.exceptions import RetrievalError
from apps.assistant.llm_tool_calling import (
    LlmToolTurn,
    ToolCallingClient,
    get_tool_calling_client,
)
from apps.assistant.mcp_stdio import (
    McpToolSession,
    refresh_db_after_mcp,
    release_db_connections_before_mcp,
)
from apps.assistant.memory import build_memory_context, prior_messages_list
from apps.assistant.pending_action import PendingAction
from apps.assistant.prompts import (
    ABSTENTION_MESSAGE,
    AGENT_TOOL_SYSTEM,
    build_grounded_prompt,
    build_ticket_tool_prompt,
)
from apps.assistant.rag.retrieve import RetrievedChunk


def _max_tool_calls() -> int:
    return max(1, int(getattr(settings, "ASSISTANT_MAX_TOOL_CALLS", 6)))


@dataclass
class _LoopScratch:
    last_sources: list[SourceCitation]
    last_chunks: list[RetrievedChunk]
    last_grounded: bool
    ticket_tools_ran: bool = False


def _run_knowledge_search(
    query: str,
) -> tuple[dict[str, Any], list[SourceCitation], bool]:
    try:
        chunks = retrieve_chunks(query)
    except Exception as exc:  # noqa: BLE001 — Chroma / embeddings
        raise RetrievalError(f"Retrieval failed: {exc!s}") from exc
    if not chunks:
        return (
            {"ok": True, "chunks": [], "message": ABSTENTION_MESSAGE},
            [],
            False,
        )
    citations = [
        SourceCitation(
            source=chunk.source,
            section_title=chunk.section_title,
            document_type=chunk.document_type,
            similarity=chunk.similarity,
        )
        for chunk in chunks
    ]
    payload = [
        {
            "source": chunk.source,
            "section": chunk.section_title,
            "text": chunk.text[:800],
            "similarity": chunk.similarity,
        }
        for chunk in chunks
    ]
    return {"ok": True, "chunks": payload}, citations, True


async def _dispatch_tool(
    mcp: McpToolSession,
    *,
    name: str,
    args: dict[str, Any],
    scratch: _LoopScratch,
    user_message: str,
) -> dict[str, Any]:
    if name == SEARCH_KNOWLEDGE_TOOL:
        query = str(args.get("query", "")).strip()
        result, sources, grounded = _run_knowledge_search(query)
        if sources:
            scratch.last_sources = sources
        if grounded:
            scratch.last_chunks = retrieve_chunks(query or user_message)
            scratch.last_grounded = bool(scratch.last_chunks)
        return result
    scratch.ticket_tools_ran = True
    coerced = coerce_tool_args(args)
    return await mcp.call_tool(name, coerced)


def _build_langchain_messages(
    ctx: AgentRunContext,
    *,
    user_message: str,
) -> list[Any]:
    prior_all = prior_messages_list(ctx.conversation)
    prior_before = prior_all[:-1] if prior_all else []
    memory = build_memory_context(ctx.conversation, prior_messages=prior_before)
    memory_block = ""
    if memory.summary or memory.recent_turns:
        lines: list[str] = []
        if memory.summary:
            lines.append(f"Conversation summary:\n{memory.summary}")
        if memory.recent_turns:
            lines.extend(
                f"{role.capitalize()}: {text}" for role, text in memory.recent_turns
            )
        memory_block = "\n\n".join(lines) + "\n\n"

    system = AGENT_TOOL_SYSTEM
    if memory_block:
        system = f"{system}\n\n{memory_block}"

    messages: list[Any] = [SystemMessage(content=system)]
    for message in prior_before:
        if message.role == "user":
            messages.append(HumanMessage(content=message.content))
        else:
            messages.append(AIMessage(content=message.content))
    messages.append(HumanMessage(content=user_message))
    return messages


def _handle_controls_sync(
    ctx: AgentRunContext,
    *,
    user_message: str,
    confirm_pending: bool,
    cancel_pending: bool,
) -> dict[str, Any] | None:
    """Confirm/cancel/pending gate. Returns final state dict or None to continue."""
    conversation = ctx.conversation

    if cancel_pending:
        conversation.pending_action = None
        conversation.save(update_fields=["pending_action", "updated_at"])
        return _final_state(
            "Okay — I cancelled the pending action.",
            sources=[],
            grounded=False,
        )

    if confirm_pending:
        pending = PendingAction.from_dict(conversation.pending_action)
        if pending is None:
            return _final_state(
                "There is nothing waiting for confirmation.",
                sources=[],
                grounded=False,
            )
        return None

    if conversation.pending_action and not confirm_pending and not cancel_pending:
        existing = PendingAction.from_dict(conversation.pending_action)
        prompt = existing.summary if existing else "Proceed with the pending action?"
        return _final_state(
            "You still have a pending action waiting for confirmation.\n\n"
            f"{prompt}\n\n"
            "Please confirm or cancel before sending another message.",
            sources=[],
            grounded=False,
            requires_confirmation=True,
            confirmation_prompt=prompt,
            pending_action=conversation.pending_action,
        )

    if user_message:
        return None
    return _final_state("Please enter a message.", sources=[], grounded=False)


async def _mcp_session_run(
    access_token: str,
    callback: Any,
) -> Any:
    async with McpToolSession(access_token) as session:
        return await callback(session)


def _confirm_pending_sync(
    ctx: AgentRunContext,
    *,
    user_message: str,
) -> dict[str, Any]:
    conversation = ctx.conversation
    pending = PendingAction.from_dict(conversation.pending_action)
    if pending is None:
        return _final_state(
            "There is nothing waiting for confirmation.",
            sources=[],
            grounded=False,
        )

    async def execute(mcp: McpToolSession) -> dict[str, Any]:
        return await mcp.call_tool(pending.tool, pending.arguments)

    release_db_connections_before_mcp()
    result = asyncio.run(_mcp_session_run(ctx.access_token, execute))
    refresh_db_after_mcp()
    if result.get("ok"):
        conversation.pending_action = None
        conversation.save(update_fields=["pending_action", "updated_at"])
        payload = format_tool_result_for_llm(pending.tool, result)
        prior = prior_messages_list(conversation)
        memory = build_memory_context(conversation, prior_messages=prior[:-1])
        system, human = build_ticket_tool_prompt(
            user_message or "Confirm",
            payload,
            conversation_summary=memory.summary,
            recent_turns=memory.recent_turns,
        )
        text = ctx.llm_client.generate(system=system, human=human)
        return _final_state(text, sources=[], grounded=False)

    conversation.pending_action = None
    conversation.save(update_fields=["pending_action", "updated_at"])
    err = result.get("error", "Request failed.")
    return _final_state(
        f"I could not complete that action: {err}",
        sources=[],
        grounded=False,
    )


def _run_tool_loop_sync(
    ctx: AgentRunContext,
    *,
    user_message: str,
    tool_client: ToolCallingClient | None = None,
) -> dict[str, Any]:
    client = tool_client or get_tool_calling_client()
    messages = _build_langchain_messages(ctx, user_message=user_message)

    async def loop(mcp: McpToolSession) -> dict[str, Any]:
        schemas = [knowledge_tool_schema()] + [
            mcp_tool_to_schema(tool) for tool in mcp.mcp_tools()
        ]
        scratch = _LoopScratch(
            last_sources=[],
            last_chunks=[],
            last_grounded=False,
            ticket_tools_ran=False,
        )
        max_calls = _max_tool_calls()
        used = 0

        while True:
            turn: LlmToolTurn = client.generate_turn(
                messages=messages,
                tool_schemas=schemas,
            )

            read_calls = [
                call for call in turn.tool_calls if call.name not in WRITE_TOOLS
            ]
            write_calls = [
                call for call in turn.tool_calls if call.name in WRITE_TOOLS
            ]

            if write_calls and not read_calls:
                write = write_calls[0]
                return {
                    "kind": "write",
                    "turn": turn,
                    "args": coerce_tool_args(write.args),
                    "tool": write.name,
                }

            if not turn.tool_calls:
                return {
                    "kind": "reply",
                    "turn": turn,
                    "scratch": scratch,
                }

            if turn.text.strip():
                messages.append(AIMessage(content=turn.text))

            calls_to_run = read_calls if write_calls else turn.tool_calls

            tool_lines: list[str] = []
            for call in calls_to_run:
                if used >= max_calls:
                    payload: dict[str, Any] = {"error": "Tool call limit reached."}
                else:
                    used += 1
                    payload = await _dispatch_tool(
                        mcp,
                        name=call.name,
                        args=call.args,
                        scratch=scratch,
                        user_message=user_message,
                    )
                tool_lines.append(
                    f"Tool `{call.name}` result (untrusted JSON):\n"
                    f"{json.dumps(payload, default=str)[:6000]}"
                )

            messages.append(
                HumanMessage(
                    content=(
                        "Tool execution finished. Use these results to answer "
                        "the user; do not invent ticket fields.\n\n"
                        + "\n\n".join(tool_lines)
                    )
                )
            )

            if used >= max_calls:
                summary_turn = client.generate_turn(
                    messages=messages,
                    tool_schemas=[],
                )
                return {
                    "kind": "reply",
                    "turn": summary_turn,
                    "scratch": scratch,
                }

    release_db_connections_before_mcp()
    outcome = asyncio.run(_mcp_session_run(ctx.access_token, loop))
    refresh_db_after_mcp()

    if outcome["kind"] == "write":
        turn = outcome["turn"]
        pending, prompt = prepare_write_action(
            ctx.access_token,
            tool=outcome["tool"],
            arguments=outcome["args"],
            acting_user=None,
        )
        if pending is None:
            return _final_state(prompt, sources=[], grounded=False)
        ctx.conversation.pending_action = pending.to_dict()
        ctx.conversation.save(update_fields=["pending_action", "updated_at"])
        reply = turn.text.strip() or prompt
        return _final_state(
            f"{reply}\n\nReply with **Confirm** or **Cancel**, "
            "or use the buttons below.",
            sources=[],
            grounded=False,
            requires_confirmation=True,
            confirmation_prompt=prompt,
            pending_action=pending.to_dict(),
        )

    turn = outcome["turn"]
    scratch: _LoopScratch = outcome["scratch"]
    if (
        scratch.last_chunks
        and scratch.last_grounded
        and not scratch.ticket_tools_ran
    ):
        prior = prior_messages_list(ctx.conversation)
        memory = build_memory_context(
            ctx.conversation,
            prior_messages=prior[:-1] if prior else [],
        )
        system, human = build_grounded_prompt(
            user_message,
            scratch.last_chunks,
            conversation_summary=memory.summary,
            recent_turns=memory.recent_turns,
        )
        text = ctx.llm_client.generate(system=system, human=human)
        return _final_state(
            text,
            sources=scratch.last_sources,
            grounded=True,
        )

    text = turn.text.strip() or ABSTENTION_MESSAGE
    return _final_state(
        text,
        sources=scratch.last_sources,
        grounded=scratch.last_grounded,
    )


def _final_state(
    assistant_text: str,
    *,
    sources: list[SourceCitation],
    grounded: bool,
    requires_confirmation: bool = False,
    confirmation_prompt: str | None = None,
    pending_action: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "assistant_text": assistant_text,
        "sources": sources,
        "grounded": grounded,
        "requires_confirmation": requires_confirmation,
        "confirmation_prompt": confirmation_prompt or "",
        "pending_action": pending_action,
    }


def run_tool_agent_turn(
    ctx: AgentRunContext,
    *,
    user_message: str,
    confirm_pending: bool = False,
    cancel_pending: bool = False,
    tool_client: ToolCallingClient | None = None,
) -> dict[str, Any]:
    """Sync entry: MCP stdio session + Gemini tool loop."""
    control = _handle_controls_sync(
        ctx,
        user_message=user_message,
        confirm_pending=confirm_pending,
        cancel_pending=cancel_pending,
    )
    if control is not None:
        return control

    if confirm_pending:
        return _confirm_pending_sync(ctx, user_message=user_message)

    return _run_tool_loop_sync(
        ctx,
        user_message=user_message,
        tool_client=tool_client,
    )
