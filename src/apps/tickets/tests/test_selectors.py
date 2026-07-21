"""Tests for ticket selectors."""

import pytest

from apps.tickets.models import Comment, Ticket
from apps.tickets.selectors import (
    comments_for_ticket,
    get_ticket_for_user,
    tickets_for_export,
    tickets_visible_to_user,
)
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
def test_tickets_for_export_matches_visible_tickets(
    requestor_user: User,
    agent_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """CSV export includes the same tickets the user can see on the dashboard."""
    requestor_export_ids = set(
        tickets_for_export(requestor_user).values_list("id", flat=True)
    )
    agent_export_ids = set(tickets_for_export(agent_user).values_list("id", flat=True))

    assert requestor_export_ids == set(
        tickets_visible_to_user(requestor_user).values_list("id", flat=True)
    )
    assert agent_export_ids == set(
        tickets_visible_to_user(agent_user).values_list("id", flat=True)
    )
    assert requestor_ticket.id in requestor_export_ids
    assert other_requestor_ticket.id not in requestor_export_ids
    assert requestor_ticket.id in agent_export_ids
    assert other_requestor_ticket.id in agent_export_ids


@pytest.mark.django_db
def test_get_ticket_for_user_raises_when_not_visible(
    requestor_user: User,
    other_requestor_ticket: Ticket,
) -> None:
    """get_ticket_for_user raises DoesNotExist for tickets outside scope."""
    with pytest.raises(Ticket.DoesNotExist):
        get_ticket_for_user(requestor_user, other_requestor_ticket.id)


@pytest.mark.django_db
def test_get_ticket_for_user_returns_visible_ticket(
    requestor_user: User,
    requestor_ticket: Ticket,
) -> None:
    """get_ticket_for_user returns ticket when user may view it."""
    ticket = get_ticket_for_user(requestor_user, requestor_ticket.id)
    assert ticket.id == requestor_ticket.id


@pytest.mark.django_db
def test_comments_for_ticket_ordered_by_created_at(
    requestor_user: User,
    requestor_ticket: Ticket,
) -> None:
    """comments_for_ticket returns comments for the ticket."""
    Comment.objects.create(
        ticket=requestor_ticket,
        message="First",
        created_by=requestor_user,
    )
    Comment.objects.create(
        ticket=requestor_ticket,
        message="Second",
        created_by=requestor_user,
    )
    messages = list(
        comments_for_ticket(requestor_ticket).values_list("message", flat=True)
    )
    assert messages == ["First", "Second"]


@pytest.mark.django_db
def test_archived_tickets_excluded_from_visible_queryset(
    requestor_user: User,
) -> None:
    """Archived tickets are excluded by the default manager."""
    active = Ticket.objects.create(title="Active", created_by=requestor_user)
    archived = Ticket.all_objects.create(
        title="Archived",
        created_by=requestor_user,
        archive_status=True,
    )
    visible_ids = set(
        tickets_visible_to_user(requestor_user).values_list("id", flat=True)
    )
    assert active.id in visible_ids
    assert archived.id not in visible_ids
