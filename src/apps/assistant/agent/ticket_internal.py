"""In-process ticket tools — avoids HTTP self-calls (Gunicorn worker deadlock)."""

from typing import Any

from django.core.paginator import Paginator
from django.db.models import Count, Q

from apps.tickets.exceptions import InvalidTransitionError
from apps.tickets.models import Ticket
from apps.tickets.selectors import get_ticket_for_user, tickets_visible_to_user
from apps.tickets.serializers import CommentSerializer, TicketReadSerializer
from apps.tickets.services import comment_create, ticket_create, ticket_transition
from apps.users.models import User
from apps.users.permissions import user_can_change_status, user_can_comment_on_ticket


def _ticket_queryset(user: User):
    return tickets_visible_to_user(user).annotate(
        comment_count=Count("comments"),
    )


def _serialize_ticket(ticket: Ticket) -> dict[str, Any]:
    return dict(TicketReadSerializer(ticket).data)


def run_ticket_tool_internal(
    user: User,
    tool: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    """Same {ok, data|error} contract as MCP / HTTP bridge."""
    try:
        if tool == "get_ticket_details":
            return _get_ticket_details(user, arguments)
        if tool == "search_tickets":
            return _search_tickets(user, arguments)
        if tool == "create_ticket":
            return _create_ticket(user, arguments)
        if tool == "add_ticket_comment":
            return _add_ticket_comment(user, arguments)
        if tool == "update_ticket_status":
            return _update_ticket_status(user, arguments)
        return {"ok": False, "error": f"Unknown tool: {tool}"}
    except (KeyError, TypeError, ValueError) as exc:
        return {"ok": False, "error": f"Invalid tool arguments: {exc}"}


def _get_ticket_details(user: User, arguments: dict[str, Any]) -> dict[str, Any]:
    ticket_id = int(arguments["ticket_id"])
    try:
        ticket = _ticket_queryset(user).get(pk=ticket_id)
    except Ticket.DoesNotExist:
        return {"ok": False, "error": "Not found.", "status_code": 404}
    return {"ok": True, "data": _serialize_ticket(ticket)}


def _search_tickets(user: User, arguments: dict[str, Any]) -> dict[str, Any]:
    queryset = _ticket_queryset(user).order_by("-created_at")
    search = arguments.get("search")
    if search:
        term = str(search).strip()
        queryset = queryset.filter(
            Q(title__icontains=term) | Q(description__icontains=term),
        )
    status = arguments.get("status")
    if status:
        queryset = queryset.filter(status=str(status))
    priority = arguments.get("priority")
    if priority:
        queryset = queryset.filter(priority=str(priority))

    page_number = int(arguments.get("page", 1))
    paginator = Paginator(queryset, 20)
    page = paginator.get_page(page_number)
    results = [_serialize_ticket(ticket) for ticket in page.object_list]
    return {
        "ok": True,
        "data": {
            "count": paginator.count,
            "next": page.next_page_number() if page.has_next() else None,
            "previous": page.previous_page_number() if page.has_previous() else None,
            "results": results,
        },
    }


def _create_ticket(user: User, arguments: dict[str, Any]) -> dict[str, Any]:
    ticket = ticket_create(
        user,
        title=str(arguments["title"]),
        description=str(arguments.get("description", "")),
        priority=str(arguments.get("priority", "medium")),
    )
    ticket = _ticket_queryset(user).get(pk=ticket.pk)
    return {"ok": True, "data": _serialize_ticket(ticket)}


def _add_ticket_comment(user: User, arguments: dict[str, Any]) -> dict[str, Any]:
    ticket_id = int(arguments["ticket_id"])
    try:
        ticket = get_ticket_for_user(user, ticket_id)
    except Ticket.DoesNotExist:
        return {"ok": False, "error": "Not found.", "status_code": 404}
    if not user_can_comment_on_ticket(user, ticket):
        return {
            "ok": False,
            "error": "You do not have permission to perform this action.",
            "status_code": 403,
        }
    comment = comment_create(user, ticket, str(arguments["message"]))
    return {"ok": True, "data": dict(CommentSerializer(comment).data)}


def _update_ticket_status(user: User, arguments: dict[str, Any]) -> dict[str, Any]:
    ticket_id = int(arguments["ticket_id"])
    new_status = str(arguments["status"])
    try:
        ticket = get_ticket_for_user(user, ticket_id)
    except Ticket.DoesNotExist:
        return {"ok": False, "error": "Not found.", "status_code": 404}
    if not user_can_change_status(user, ticket):
        return {
            "ok": False,
            "error": "You do not have permission to perform this action.",
            "status_code": 403,
        }
    try:
        updated = ticket_transition(user, ticket, new_status)
    except InvalidTransitionError as exc:
        return {"ok": False, "error": exc.message, "status_code": 400}
    updated = _ticket_queryset(user).get(pk=updated.pk)
    return {"ok": True, "data": _serialize_ticket(updated)}
