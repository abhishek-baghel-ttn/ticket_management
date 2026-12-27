"""Build pending write actions and confirmation copy."""

from typing import Any

from apps.assistant.agent.field_normalize import (
    normalize_ticket_priority,
    normalize_ticket_status,
    priority_display_label,
)
from apps.assistant.agent.ticket_bridge import run_ticket_tool
from apps.assistant.pending_action import PendingAction
from apps.tickets.services import VALID_TRANSITIONS
from apps.users.models import User


def _format_duplicate_hint(search_payload: dict[str, Any]) -> str:
    results = search_payload.get("results")
    if not isinstance(results, list) or not results:
        return ""
    lines: list[str] = []
    for row in results[:3]:
        if not isinstance(row, dict):
            continue
        tid = row.get("id")
        title = row.get("title", "")
        status = row.get("status", "")
        lines.append(f"- #{tid} {title} ({status})")
    if not lines:
        return ""
    return "\n\nSimilar tickets already exist:\n" + "\n".join(lines)


def _status_transition_message(
    *,
    ticket_id: int,
    current: str,
    target: str,
) -> str:
    allowed = VALID_TRANSITIONS.get(current, set())
    if target in allowed:
        return ""
    if allowed:
        allowed_list = ", ".join(sorted(allowed))
        hint = f"Allowed next statuses: {allowed_list}."
    else:
        hint = "This ticket is in a terminal state and cannot be changed further."
    return (
        f"Ticket #{ticket_id} is currently **{current}**. "
        f"It cannot move directly to **{target}**. {hint}"
    )


def _resolve_ticket_id_by_title(
    access_token: str,
    title_search: str,
    *,
    acting_user: User | None,
) -> tuple[int | None, str]:
    search = run_ticket_tool(
        access_token,
        "search_tickets",
        {"search": title_search[:80]},
        acting_user=acting_user,
    )
    if not search.get("ok"):
        return None, str(search.get("error", "Could not search tickets."))
    data = search.get("data")
    if not isinstance(data, dict):
        return None, "Could not search tickets."
    results = data.get("results")
    if not isinstance(results, list) or not results:
        return None, f'No ticket found matching "{title_search}".'
    normalized = title_search.strip().lower()
    exact = [
        row
        for row in results
        if isinstance(row, dict)
        and str(row.get("title", "")).strip().lower() == normalized
    ]
    if len(exact) == 1:
        return int(exact[0]["id"]), ""
    if len(results) == 1 and isinstance(results[0], dict):
        return int(results[0]["id"]), ""
    titles = [
        f"#{row.get('id')} {row.get('title')}"
        for row in results[:5]
        if isinstance(row, dict)
    ]
    hint = ", ".join(titles) if titles else "multiple tickets"
    return None, (
        f'Found several tickets for "{title_search}". '
        f"Please use a ticket id. Matches: {hint}."
    )


def prepare_write_action(
    access_token: str,
    *,
    tool: str,
    arguments: dict[str, Any],
    acting_user: User | None = None,
) -> tuple[PendingAction | None, str]:
    """
    Return a PendingAction and user-facing confirmation text.

    When tool/arguments are invalid, returns (None, error message).
    """
    if tool == "create_ticket":
        title = str(arguments.get("title", "")).strip()
        if len(title) < 3:
            return (
                None,
                "Please provide a clearer ticket title (at least 3 characters).",
            )
        priority = normalize_ticket_priority(str(arguments.get("priority", "medium")))
        description = str(arguments.get("description", ""))
        duplicate_note = ""
        search = run_ticket_tool(
            access_token,
            "search_tickets",
            {"search": title[:80]},
            acting_user=acting_user,
        )
        if search.get("ok"):
            data = search.get("data", {})
            if isinstance(data, dict):
                duplicate_note = _format_duplicate_hint(data)
        priority_label = priority_display_label(priority)
        summary = (
            f'Create ticket "{title}" with {priority_label} priority?{duplicate_note}'
        )
        pending = PendingAction(
            tool="create_ticket",
            arguments={
                "title": title,
                "description": description,
                "priority": priority,
            },
            summary=summary,
        )
        return pending, summary

    if tool == "add_ticket_comment":
        if "ticket_id" not in arguments:
            return None, "Which ticket should get this comment? Use ticket #id."
        try:
            ticket_id = int(arguments["ticket_id"])
        except (TypeError, ValueError):
            return (
                None,
                "Which ticket should get this comment? Use a numeric ticket #id.",
            )
        body = str(arguments.get("message", "")).strip()
        if not body:
            return None, "What should the comment say?"
        summary = f"Add comment to ticket #{ticket_id}?"
        pending = PendingAction(
            tool="add_ticket_comment",
            arguments={"ticket_id": ticket_id, "message": body},
            summary=summary,
        )
        return pending, summary

    if tool == "update_ticket_status":
        target_status = normalize_ticket_status(str(arguments.get("status", "")))
        ticket_id: int | None = None
        if "ticket_id" in arguments:
            ticket_id = int(arguments["ticket_id"])
        elif "title_search" in arguments:
            ticket_id, resolve_err = _resolve_ticket_id_by_title(
                access_token,
                str(arguments["title_search"]),
                acting_user=acting_user,
            )
            if ticket_id is None:
                return None, resolve_err
        else:
            return None, "Which ticket should be updated? Use ticket #id or a title."
        details = run_ticket_tool(
            access_token,
            "get_ticket_details",
            {"ticket_id": ticket_id},
            acting_user=acting_user,
        )
        if not details.get("ok"):
            err = details.get("error", "Could not load that ticket.")
            return None, str(err)
        payload = details.get("data")
        if not isinstance(payload, dict):
            return None, "Could not read the ticket status."
        current_status = payload.get("status")
        if not isinstance(current_status, str):
            return None, "Could not read the ticket status."
        block = _status_transition_message(
            ticket_id=ticket_id,
            current=current_status,
            target=target_status,
        )
        if block:
            return None, block
        summary = (
            f"Ticket #{ticket_id} is **{current_status}**. "
            f"Change status to **{target_status}**?"
        )
        pending = PendingAction(
            tool="update_ticket_status",
            arguments={"ticket_id": ticket_id, "status": target_status},
            summary=summary,
        )
        return pending, summary

    return None, "I cannot perform that ticket action yet."
