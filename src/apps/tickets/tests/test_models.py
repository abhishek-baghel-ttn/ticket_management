"""Tests for ticket and comment models."""

import pytest

from apps.tickets.models import Comment, Ticket
from apps.users.models import User


@pytest.mark.django_db
def test_ticket_defaults(requestor_user: User) -> None:
    """Tickets default to open status and medium priority."""
    ticket = Ticket.objects.create(
        title="Broken printer",
        description="Will not print",
        created_by=requestor_user,
    )

    assert ticket.status == Ticket.Status.OPEN
    assert ticket.priority == Ticket.Priority.MEDIUM
    assert str(ticket) == "Broken printer"


@pytest.mark.django_db
def test_comment_relationship(requestor_user: User) -> None:
    """Comments belong to a ticket and track the author."""
    ticket = Ticket.objects.create(
        title="VPN issue",
        created_by=requestor_user,
    )
    comment = Comment.objects.create(
        ticket=ticket,
        message="Please restart the client.",
        created_by=requestor_user,
    )

    assert ticket.comments.count() == 1
    assert comment.ticket_id == ticket.id
    assert comment.created_by_id == requestor_user.id
