"""Ticket read/query selectors."""

from django.db.models import QuerySet

from apps.tickets.models import Ticket
from apps.users.models import User


def tickets_visible_to_user(user: User) -> QuerySet[Ticket]:
    """Return tickets the user is allowed to list or view."""
    if user.is_agent or user.is_admin:
        return Ticket.objects.all()
    return Ticket.objects.filter(created_by=user)


def tickets_for_export(user: User) -> QuerySet[Ticket]:
    """Return tickets the user may include in a CSV export."""
    return Ticket.objects.filter(created_by=user)
