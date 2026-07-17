"""Ticket business logic and write operations."""

from django.db import transaction

from apps.tickets.exceptions import (
    AssigneeNotAllowedError,
    InvalidTransitionError,
    ReassignNotAllowedError,
)
from apps.tickets.models import Comment, Ticket
from apps.users.models import User
from apps.users.permissions import user_can_reassign_ticket

VALID_TRANSITIONS: dict[str, set[str]] = {
    Ticket.Status.OPEN: {
        Ticket.Status.IN_PROGRESS,
        Ticket.Status.CANCELLED,
    },
    Ticket.Status.IN_PROGRESS: {
        Ticket.Status.RESOLVED,
        Ticket.Status.CANCELLED,
    },
    Ticket.Status.RESOLVED: {Ticket.Status.CLOSED},
    Ticket.Status.CLOSED: set(),
    Ticket.Status.CANCELLED: set(),
}


def _validate_transition(current_status: str, new_status: str) -> None:
    """Raise InvalidTransitionError when the transition is not allowed."""
    allowed = VALID_TRANSITIONS.get(current_status, set())
    if new_status not in allowed:
        raise InvalidTransitionError(
            f"Cannot transition from {current_status} to {new_status}."
        )


@transaction.atomic
def ticket_create(
    user: User,
    *,
    title: str,
    description: str = "",
    priority: str = Ticket.Priority.MEDIUM,
) -> Ticket:
    """Create a new ticket for the given user."""
    return Ticket.objects.create(
        title=title,
        description=description,
        priority=priority,
        status=Ticket.Status.OPEN,
        created_by=user,
        updated_by=user,
    )


@transaction.atomic
def ticket_update(
    user: User,
    ticket: Ticket,
    *,
    title: str | None = None,
    description: str | None = None,
    priority: str | None = None,
) -> Ticket:
    """Update editable ticket fields."""
    if title is not None:
        ticket.title = title
    if description is not None:
        ticket.description = description
    if priority is not None:
        ticket.priority = priority
    ticket.updated_by = user
    ticket.save()
    return ticket


@transaction.atomic
def ticket_archive(user: User, ticket: Ticket) -> None:
    """Soft-delete a ticket."""
    ticket.archive_status = True
    ticket.updated_by = user
    ticket.save(update_fields=["archive_status", "updated_by", "updated_at"])


@transaction.atomic
def ticket_transition(user: User, ticket: Ticket, new_status: str) -> Ticket:
    """Move a ticket to a new status through the defined lifecycle."""
    _validate_transition(ticket.status, new_status)
    ticket.status = new_status
    ticket.updated_by = user
    ticket.save(update_fields=["status", "updated_by", "updated_at"])
    return ticket


@transaction.atomic
def ticket_assign(
    user: User,
    ticket: Ticket,
    assignee_id: int | None,
) -> Ticket:
    """Assign or unassign a ticket. Admin only."""
    if not user_can_reassign_ticket(user):
        raise ReassignNotAllowedError(
            "You do not have permission to assign tickets."
        )

    if assignee_id is None:
        ticket.assigned_to = None
    else:
        try:
            assignee = User.objects.get(pk=assignee_id)
        except User.DoesNotExist as exc:
            raise AssigneeNotAllowedError(
                "Assignee does not exist."
            ) from exc
        if not (assignee.is_agent or assignee.is_admin):
            raise AssigneeNotAllowedError(
                "Assignee must be an agent or admin."
            )
        ticket.assigned_to = assignee

    ticket.updated_by = user
    ticket.save(update_fields=["assigned_to", "updated_by", "updated_at"])
    return ticket


@transaction.atomic
def comment_create(user: User, ticket: Ticket, message: str) -> Comment:
    """Create a comment on a ticket."""
    return Comment.objects.create(
        ticket=ticket,
        message=message,
        created_by=user,
        updated_by=user,
    )


@transaction.atomic
def comment_update(user: User, comment: Comment, message: str) -> Comment:
    """Update a comment message."""
    comment.message = message
    comment.updated_by = user
    comment.save(update_fields=["message", "updated_by", "updated_at"])
    return comment


@transaction.atomic
def comment_archive(user: User, comment: Comment) -> None:
    """Soft-delete a comment."""
    comment.archive_status = True
    comment.updated_by = user
    comment.save(update_fields=["archive_status", "updated_by", "updated_at"])
