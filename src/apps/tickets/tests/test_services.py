"""Tests for ticket service layer."""

import pytest

from apps.tickets.exceptions import (
    AssigneeNotAllowedError,
    InvalidTransitionError,
    ReassignNotAllowedError,
)
from apps.tickets.models import Ticket
from apps.tickets.services import (
    ticket_assign,
    ticket_create,
    ticket_transition,
)
from apps.users.models import User


@pytest.mark.django_db
def test_ticket_create_sets_open_status_and_author(requestor_user: User) -> None:
    """New tickets default to open with created_by set."""
    ticket = ticket_create(
        requestor_user,
        title="New ticket",
        description="Details",
        priority=Ticket.Priority.HIGH,
    )
    assert ticket.status == Ticket.Status.OPEN
    assert ticket.created_by == requestor_user
    assert ticket.priority == Ticket.Priority.HIGH


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("current", "new_status"),
    [
        (Ticket.Status.OPEN, Ticket.Status.IN_PROGRESS),
        (Ticket.Status.OPEN, Ticket.Status.CANCELLED),
        (Ticket.Status.IN_PROGRESS, Ticket.Status.RESOLVED),
        (Ticket.Status.IN_PROGRESS, Ticket.Status.CANCELLED),
        (Ticket.Status.RESOLVED, Ticket.Status.CLOSED),
    ],
)
def test_valid_status_transitions(
    requestor_user: User,
    current: str,
    new_status: str,
) -> None:
    """Allowed transitions succeed."""
    ticket = Ticket.objects.create(
        title="Transition ticket",
        status=current,
        created_by=requestor_user,
    )
    updated = ticket_transition(requestor_user, ticket, new_status)
    assert updated.status == new_status


@pytest.mark.django_db
def test_invalid_transition_open_to_closed_raises(requestor_user: User) -> None:
    """Invalid transitions raise InvalidTransitionError."""
    ticket = Ticket.objects.create(
        title="Invalid transition",
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
    )
    with pytest.raises(InvalidTransitionError):
        ticket_transition(requestor_user, ticket, Ticket.Status.CLOSED)


@pytest.mark.django_db
def test_admin_can_assign_agent(
    admin_user: User,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Admins can assign tickets to agents."""
    ticket = Ticket.objects.create(title="Assign me", created_by=requestor_user)
    updated = ticket_assign(admin_user, ticket, agent_user.id)
    assert updated.assigned_to == agent_user


@pytest.mark.django_db
def test_agent_cannot_assign_ticket(
    agent_user: User,
    requestor_user: User,
) -> None:
    """Non-admins cannot assign tickets."""
    ticket = Ticket.objects.create(title="Assign me", created_by=requestor_user)
    with pytest.raises(ReassignNotAllowedError):
        ticket_assign(agent_user, ticket, agent_user.id)


@pytest.mark.django_db
def test_assign_requestor_raises_assignee_not_allowed(
    admin_user: User,
    requestor_user: User,
) -> None:
    """Assigning to a requestor raises AssigneeNotAllowedError."""
    ticket = Ticket.objects.create(title="Assign me", created_by=requestor_user)
    with pytest.raises(AssigneeNotAllowedError):
        ticket_assign(admin_user, ticket, requestor_user.id)
