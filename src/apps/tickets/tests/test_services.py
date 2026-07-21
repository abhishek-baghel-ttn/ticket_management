"""Tests for ticket service layer."""

import pytest

from apps.tickets.exceptions import (
    AssigneeNotAllowedError,
    InvalidTransitionError,
    ReassignNotAllowedError,
)
from apps.tickets.models import Comment, Ticket
from apps.tickets.services import (
    comment_archive,
    comment_create,
    comment_update,
    ticket_archive,
    ticket_assign,
    ticket_create,
    ticket_transition,
    ticket_update,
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


@pytest.mark.django_db
def test_ticket_update_changes_editable_fields(requestor_user: User) -> None:
    """Editable ticket fields are updated and updated_by is set."""
    ticket = Ticket.objects.create(
        title="Original",
        description="Old",
        priority=Ticket.Priority.LOW,
        created_by=requestor_user,
    )
    updated = ticket_update(
        requestor_user,
        ticket,
        title="New title",
        description="New description",
        priority=Ticket.Priority.HIGH,
    )
    assert updated.title == "New title"
    assert updated.description == "New description"
    assert updated.priority == Ticket.Priority.HIGH
    assert updated.updated_by == requestor_user


@pytest.mark.django_db
def test_ticket_archive_sets_archive_status(requestor_user: User) -> None:
    """Soft-delete sets archive_status on the ticket."""
    ticket = Ticket.objects.create(title="Archive me", created_by=requestor_user)
    ticket_archive(requestor_user, ticket)
    ticket.refresh_from_db()
    assert ticket.archive_status is True
    assert ticket.updated_by == requestor_user


@pytest.mark.django_db
def test_terminal_status_cannot_transition(requestor_user: User) -> None:
    """Closed and cancelled tickets cannot transition further."""
    closed = Ticket.objects.create(
        title="Closed",
        status=Ticket.Status.CLOSED,
        created_by=requestor_user,
    )
    cancelled = Ticket.objects.create(
        title="Cancelled",
        status=Ticket.Status.CANCELLED,
        created_by=requestor_user,
    )
    with pytest.raises(InvalidTransitionError):
        ticket_transition(requestor_user, closed, Ticket.Status.OPEN)
    with pytest.raises(InvalidTransitionError):
        ticket_transition(requestor_user, cancelled, Ticket.Status.OPEN)


@pytest.mark.django_db
def test_admin_can_unassign_ticket(
    admin_user: User,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Admin can clear assignee by passing None."""
    ticket = Ticket.objects.create(
        title="Assigned",
        created_by=requestor_user,
        assigned_to=agent_user,
    )
    updated = ticket_assign(admin_user, ticket, None)
    assert updated.assigned_to is None


@pytest.mark.django_db
def test_assign_nonexistent_user_raises(
    admin_user: User,
    requestor_user: User,
) -> None:
    """Assigning to a non-existent user raises AssigneeNotAllowedError."""
    ticket = Ticket.objects.create(title="Assign me", created_by=requestor_user)
    with pytest.raises(AssigneeNotAllowedError):
        ticket_assign(admin_user, ticket, 99999)


@pytest.mark.django_db
def test_comment_create_sets_author(requestor_user: User) -> None:
    """Comment create sets created_by from the acting user."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    comment = comment_create(requestor_user, ticket, "Need help")
    assert comment.message == "Need help"
    assert comment.created_by == requestor_user
    assert comment.ticket == ticket


@pytest.mark.django_db
def test_comment_update_changes_message(requestor_user: User) -> None:
    """Comment update changes message and updated_by."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    comment = Comment.objects.create(
        ticket=ticket,
        message="Original",
        created_by=requestor_user,
    )
    updated = comment_update(requestor_user, comment, "Updated")
    assert updated.message == "Updated"
    assert updated.updated_by == requestor_user


@pytest.mark.django_db
def test_comment_archive_sets_archive_status(requestor_user: User) -> None:
    """Comment soft-delete sets archive_status."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    comment = Comment.objects.create(
        ticket=ticket,
        message="Delete me",
        created_by=requestor_user,
    )
    comment_archive(requestor_user, comment)
    comment.refresh_from_db()
    assert comment.archive_status is True
