"""LangGraph router — RAG, ticket read, and confirmed writes."""

from langgraph.graph import END, StateGraph

from apps.assistant.agent.intent import AgentRoute, classify_intent
from apps.assistant.agent.rag_path import generate_rag_reply, retrieve_chunks
from apps.assistant.agent.state import AgentState
from apps.assistant.agent.ticket_bridge import (
    format_tool_result_for_llm,
    run_ticket_tool,
)
from apps.assistant.agent.write_prepare import prepare_write_action
from apps.assistant.memory import build_memory_context, prior_messages_list
from apps.assistant.prompts import build_ticket_tool_prompt


def _resolve_controls(state: AgentState) -> AgentState:
    """Handle confirm/cancel before routing."""
    ctx = state["context"]
    conversation = ctx.conversation

    if state.get("confirm_pending"):
        from apps.assistant.pending_action import PendingAction

        pending = PendingAction.from_dict(conversation.pending_action)
        if pending is None:
            state["assistant_text"] = "There is nothing waiting for confirmation."
            state["finished"] = True
            state["sources"] = []
            state["grounded"] = False
            return state

        result = run_ticket_tool(
            ctx.access_token,
            pending.tool,
            pending.arguments,
            acting_user=ctx.user,
        )
        if result.get("ok"):
            conversation.pending_action = None
            conversation.save(update_fields=["pending_action", "updated_at"])
            payload = format_tool_result_for_llm(pending.tool, result)
            prior = prior_messages_list(conversation)
            memory = build_memory_context(conversation, prior_messages=prior)
            system, human = build_ticket_tool_prompt(
                state["user_message"],
                payload,
                conversation_summary=memory.summary,
                recent_turns=memory.recent_turns,
            )
            state["assistant_text"] = ctx.llm_client.generate(
                system=system, human=human
            )
        else:
            conversation.pending_action = None
            conversation.save(update_fields=["pending_action", "updated_at"])
            err = result.get("error", "Request failed.")
            state["assistant_text"] = f"I could not complete that action: {err}"
        state["finished"] = True
        state["sources"] = []
        state["grounded"] = False
        state["requires_confirmation"] = False
        return state

    if state.get("cancel_pending"):
        conversation.pending_action = None
        conversation.save(update_fields=["pending_action", "updated_at"])
        state["assistant_text"] = "Okay — I cancelled the pending action."
        state["finished"] = True
        state["sources"] = []
        state["grounded"] = False
        state["requires_confirmation"] = False
        return state

    if conversation.pending_action:
        from apps.assistant.pending_action import PendingAction

        existing = PendingAction.from_dict(conversation.pending_action)
        prompt = existing.summary if existing else "Proceed with the pending action?"
        state["assistant_text"] = (
            "You still have a pending action waiting for confirmation.\n\n"
            f"{prompt}\n\n"
            "Please confirm or cancel before sending another message."
        )
        state["finished"] = True
        state["sources"] = []
        state["grounded"] = False
        state["requires_confirmation"] = True
        state["confirmation_prompt"] = prompt
        state["pending_action"] = conversation.pending_action
        return state

    return state


def _after_controls(state: AgentState) -> str:
    if state.get("finished"):
        return "end"
    return "classify"


def _classify(state: AgentState) -> AgentState:
    intent = classify_intent(state["user_message"])
    state["route"] = intent.route.value
    state["ticket_id"] = intent.ticket_id
    state["write_tool"] = intent.write_tool
    state["write_args"] = intent.write_args
    state["search_args"] = intent.search_args
    return state


def _route_branch(state: AgentState) -> str:
    route = state.get("route", AgentRoute.RAG.value)
    if route == AgentRoute.TICKET_READ.value:
        return "ticket_read"
    if route == AgentRoute.TICKET_WRITE.value:
        return "ticket_write"
    return "rag"


def _rag_node(state: AgentState) -> AgentState:
    ctx = state["context"]
    chunks = retrieve_chunks(state["user_message"])
    text, sources, grounded = generate_rag_reply(
        ctx.conversation,
        state["user_message"],
        chunks,
        ctx.llm_client,
    )
    state["assistant_text"] = text
    state["sources"] = sources
    state["grounded"] = grounded
    state["requires_confirmation"] = False
    return state


def _ticket_read_node(state: AgentState) -> AgentState:
    ctx = state["context"]
    search_args = state.get("search_args")
    ticket_id = state.get("ticket_id")
    if search_args:
        tool = "search_tickets"
        args = dict(search_args)
    elif ticket_id is not None:
        tool = "get_ticket_details"
        args = {"ticket_id": ticket_id}
    else:
        tool = "search_tickets"
        args = {"search": state["user_message"].strip()[:120]}

    result = run_ticket_tool(
        ctx.access_token,
        tool,
        args,
        acting_user=ctx.user,
    )
    payload = format_tool_result_for_llm(tool, result)
    prior = prior_messages_list(ctx.conversation)
    memory = build_memory_context(ctx.conversation, prior_messages=prior)
    system, human = build_ticket_tool_prompt(
        state["user_message"],
        payload,
        conversation_summary=memory.summary,
        recent_turns=memory.recent_turns,
    )
    state["assistant_text"] = ctx.llm_client.generate(system=system, human=human)
    state["sources"] = []
    state["grounded"] = False
    state["requires_confirmation"] = False
    return state


def _ticket_write_node(state: AgentState) -> AgentState:
    ctx = state["context"]
    pending, prompt = prepare_write_action(
        ctx.access_token,
        tool=state.get("write_tool") or "",
        arguments=state.get("write_args") or {},
        acting_user=ctx.user,
    )
    if pending is None:
        state["assistant_text"] = prompt
        state["sources"] = []
        state["grounded"] = False
        state["requires_confirmation"] = False
        return state

    ctx.conversation.pending_action = pending.to_dict()
    ctx.conversation.save(update_fields=["pending_action", "updated_at"])
    state["assistant_text"] = (
        f"{prompt}\n\nReply with **Confirm** or **Cancel**, or use the buttons below."
    )
    state["sources"] = []
    state["grounded"] = False
    state["requires_confirmation"] = True
    state["confirmation_prompt"] = prompt
    state["pending_action"] = pending.to_dict()
    return state


def build_agent_graph():
    """Compile the Phase 5 LangGraph workflow."""
    workflow = StateGraph(AgentState)
    workflow.add_node("resolve_controls", _resolve_controls)
    workflow.add_node("classify", _classify)
    workflow.add_node("rag", _rag_node)
    workflow.add_node("ticket_read", _ticket_read_node)
    workflow.add_node("ticket_write", _ticket_write_node)

    workflow.set_entry_point("resolve_controls")
    workflow.add_conditional_edges(
        "resolve_controls",
        _after_controls,
        {"end": END, "classify": "classify"},
    )
    workflow.add_conditional_edges(
        "classify",
        _route_branch,
        {
            "rag": "rag",
            "ticket_read": "ticket_read",
            "ticket_write": "ticket_write",
        },
    )
    workflow.add_edge("rag", END)
    workflow.add_edge("ticket_read", END)
    workflow.add_edge("ticket_write", END)
    return workflow.compile()


_compiled_graph = None


def get_agent_graph():
    """Return a singleton compiled graph."""
    global _compiled_graph  # noqa: PLW0603 — intentional module cache
    if _compiled_graph is None:
        _compiled_graph = build_agent_graph()
    return _compiled_graph
