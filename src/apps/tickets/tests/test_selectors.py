"""Tests for ticket selectors."""

import pytest

from apps.tickets.models import Ticket
from apps.tickets.selectors import tickets_for_export, tickets_visible_to_user
from apps.users.models import User


@pytest.fixture
def requestor_ticket(requestor_user: User) -> Ticket:
    """Ticket created by the requestor."""
    return Ticket.objects.create(
        title="Requestor ticket",
        created_by=requestor_user,
    )


@pytest.fixture
def other_requestor_ticket(agent_user: User) -> Ticket:
    """Ticket created by another requestor."""
    other_requestor = User.objects.create_user(
        email="other-requestor@test.com",
        name="James Whitfield",
        password="testpass123",
        role=User.Role.REQUESTOR,
    )
    return Ticket.objects.create(
        title="Other requestor ticket",
        created_by=other_requestor,
        assigned_to=agent_user,
    )


@pytest.mark.django_db
def test_requestor_sees_only_own_tickets(
    requestor_user: User,
    agent_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestors only see tickets they created."""
    visible_ids = set(
        tickets_visible_to_user(requestor_user).values_list("id", flat=True)
    )

    assert requestor_ticket.id in visible_ids
    assert other_requestor_ticket.id not in visible_ids
    assert tickets_visible_to_user(agent_user).count() == 2


@pytest.mark.django_db
def test_tickets_for_export_returns_only_created_by_user(
    requestor_user: User,
    agent_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """CSV export is scoped to tickets created by the user."""
    export_ids = set(tickets_for_export(requestor_user).values_list("id", flat=True))

    assert requestor_ticket.id in export_ids
    assert other_requestor_ticket.id not in export_ids
    assert tickets_for_export(agent_user).count() == 0
