"""Ticket read/query selectors."""

from django.db.models import QuerySet

from apps.tickets.models import Comment, Ticket
from apps.users.models import User


def tickets_visible_to_user(user: User) -> QuerySet[Ticket]:
    """Return tickets the user is allowed to list or view."""
    queryset = Ticket.objects.select_related("assigned_to", "created_by")
    if user.is_agent or user.is_admin:
        return queryset
    return queryset.filter(created_by=user)


def get_ticket_for_user(user: User, ticket_id: int) -> Ticket:
    """Return a ticket if the user may view it, else raise DoesNotExist."""
    return tickets_visible_to_user(user).get(pk=ticket_id)


def tickets_for_export(user: User) -> QuerySet[Ticket]:
    """Return tickets the user may include in a CSV export."""
    return Ticket.objects.filter(created_by=user).select_related("assigned_to")


def comments_for_ticket(ticket: Ticket) -> QuerySet[Comment]:
    """Return comments for a ticket ordered by creation time."""
    return Comment.objects.filter(ticket=ticket).select_related("created_by")
