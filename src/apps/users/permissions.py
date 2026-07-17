"""Role-based permission checks for ticket access control."""

from apps.tickets.models import Comment, Ticket
from apps.users.models import User


def user_can_view_ticket(user: User, ticket: Ticket) -> bool:
    """Return whether the user may view a ticket."""
    if user.is_agent or user.is_admin:
        return True
    return ticket.created_by_id == user.id


def user_can_update_ticket(user: User, ticket: Ticket) -> bool:
    """Return whether the user may update ticket fields."""
    if user.is_admin:
        return True
    if user.is_requestor:
        return ticket.created_by_id == user.id
    if user.is_agent:
        return ticket.assigned_to_id == user.id
    return False


def user_can_change_status(user: User, ticket: Ticket) -> bool:
    """Return whether the user may change ticket status."""
    return user_can_update_ticket(user, ticket)


def user_can_reassign_ticket(user: User) -> bool:
    """Return whether the user may change ticket assignee."""
    return user.is_admin


def user_can_comment_on_ticket(user: User, ticket: Ticket) -> bool:
    """Return whether the user may add a comment to a ticket."""
    if user.is_admin:
        return True
    if user.is_requestor:
        return ticket.created_by_id == user.id
    if user.is_agent:
        return ticket.assigned_to_id == user.id
    return False


def user_can_archive_ticket(user: User, ticket: Ticket) -> bool:
    """Return whether the user may soft-delete a ticket."""
    if user.is_admin:
        return True
    if user.is_requestor:
        return ticket.created_by_id == user.id
    return False


def user_can_update_comment(user: User, comment: Comment) -> bool:
    """Return whether the user may update a comment."""
    if user.is_admin:
        return True
    return comment.created_by_id == user.id


def user_can_archive_comment(user: User, comment: Comment) -> bool:
    """Return whether the user may soft-delete a comment."""
    return user_can_update_comment(user, comment)
