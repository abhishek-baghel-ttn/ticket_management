"""Tests for role-based ticket permission checks."""

import pytest

from apps.tickets.models import Comment, Ticket
from apps.users.models import User
from apps.users.permissions import (
    user_can_archive_comment,
    user_can_archive_ticket,
    user_can_change_status,
    user_can_comment_on_ticket,
    user_can_reassign_ticket,
    user_can_update_comment,
    user_can_update_ticket,
    user_can_view_ticket,
)


@pytest.mark.django_db
def test_requestor_can_view_own_ticket_only(
    requestor_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestors can view only tickets they created."""
    assert user_can_view_ticket(requestor_user, requestor_ticket) is True
    assert user_can_view_ticket(requestor_user, other_requestor_ticket) is False


@pytest.mark.django_db
def test_agent_can_view_all_tickets(
    agent_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Agents can view all tickets."""
    assert user_can_view_ticket(agent_user, requestor_ticket) is True
    assert user_can_view_ticket(agent_user, other_requestor_ticket) is True


@pytest.mark.django_db
def test_requestor_cannot_archive_other_ticket(
    requestor_user: User,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestors cannot archive tickets they did not create."""
    assert user_can_archive_ticket(requestor_user, other_requestor_ticket) is False


@pytest.fixture
def requestor_ticket(requestor_user: User) -> Ticket:
    """Ticket created by the requestor."""
    return Ticket.objects.create(
        title="Requestor ticket",
        created_by=requestor_user,
    )


@pytest.fixture
def assigned_ticket(requestor_user: User, agent_user: User) -> Ticket:
    """Ticket assigned to the agent."""
    return Ticket.objects.create(
        title="Assigned ticket",
        created_by=requestor_user,
        assigned_to=agent_user,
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
def test_requestor_can_update_own_ticket_only(
    requestor_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestors can update only tickets they created."""
    assert user_can_update_ticket(requestor_user, requestor_ticket) is True
    assert user_can_update_ticket(requestor_user, other_requestor_ticket) is False


@pytest.mark.django_db
def test_agent_can_update_assigned_ticket_only(
    agent_user: User,
    requestor_ticket: Ticket,
    assigned_ticket: Ticket,
) -> None:
    """Agents can update only tickets assigned to them."""
    assert user_can_update_ticket(agent_user, assigned_ticket) is True
    assert user_can_update_ticket(agent_user, requestor_ticket) is False
    assert user_can_change_status(agent_user, assigned_ticket) is True


@pytest.mark.django_db
def test_admin_has_full_ticket_access(
    admin_user: User,
    requestor_ticket: Ticket,
    assigned_ticket: Ticket,
) -> None:
    """Admins can view, update, comment on, and archive any ticket."""
    assert user_can_view_ticket(admin_user, requestor_ticket) is True
    assert user_can_update_ticket(admin_user, assigned_ticket) is True
    assert user_can_comment_on_ticket(admin_user, requestor_ticket) is True
    assert user_can_archive_ticket(admin_user, assigned_ticket) is True
    assert user_can_reassign_ticket(admin_user) is True


@pytest.mark.django_db
def test_agent_cannot_reassign_tickets(agent_user: User) -> None:
    """Only admins may reassign tickets."""
    assert user_can_reassign_ticket(agent_user) is False


@pytest.mark.django_db
def test_agent_can_comment_on_assigned_ticket_only(
    agent_user: User,
    requestor_ticket: Ticket,
    assigned_ticket: Ticket,
) -> None:
    """Agents can comment only on tickets assigned to them."""
    assert user_can_comment_on_ticket(agent_user, assigned_ticket) is True
    assert user_can_comment_on_ticket(agent_user, requestor_ticket) is False


@pytest.fixture
def requestor_comment(requestor_user: User, requestor_ticket: Ticket) -> Comment:
    """Comment authored by the requestor."""
    return Comment.objects.create(
        ticket=requestor_ticket,
        message="Requestor comment",
        created_by=requestor_user,
    )


@pytest.mark.django_db
def test_author_or_admin_can_update_and_archive_comment(
    requestor_user: User,
    admin_user: User,
    agent_user: User,
    requestor_comment: Comment,
) -> None:
    """Comment authors and admins may update or archive comments."""
    assert user_can_update_comment(requestor_user, requestor_comment) is True
    assert user_can_archive_comment(requestor_user, requestor_comment) is True
    assert user_can_update_comment(admin_user, requestor_comment) is True
    assert user_can_update_comment(agent_user, requestor_comment) is False
