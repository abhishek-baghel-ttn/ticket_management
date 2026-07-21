"""Unit tests for ticket and comment serializers."""

import pytest

from apps.tickets.models import Comment, Ticket
from apps.tickets.serializers import (
    CommentSerializer,
    TicketAssignSerializer,
    TicketReadSerializer,
    TicketTransitionSerializer,
    TicketWriteSerializer,
)
from apps.users.models import User


@pytest.mark.django_db
def test_ticket_write_serializer_valid_data() -> None:
    """Valid ticket write payload passes validation."""
    serializer = TicketWriteSerializer(
        data={
            "title": "VPN issue",
            "description": "Cannot connect",
            "priority": "high",
        }
    )
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["title"] == "VPN issue"
    assert serializer.validated_data["priority"] == "high"


@pytest.mark.django_db
def test_ticket_write_serializer_requires_title() -> None:
    """Title is required when creating a ticket."""
    serializer = TicketWriteSerializer(data={"description": "No title"})
    assert not serializer.is_valid()
    assert "title" in serializer.errors


@pytest.mark.django_db
def test_ticket_write_serializer_rejects_invalid_priority() -> None:
    """Priority must be a valid choice."""
    serializer = TicketWriteSerializer(
        data={"title": "Test", "priority": "urgent"}
    )
    assert not serializer.is_valid()
    assert "priority" in serializer.errors


@pytest.mark.django_db
def test_ticket_write_serializer_rejects_blank_title() -> None:
    """Blank title is rejected."""
    serializer = TicketWriteSerializer(data={"title": ""})
    assert not serializer.is_valid()
    assert "title" in serializer.errors


@pytest.mark.django_db
def test_ticket_write_serializer_allows_optional_description() -> None:
    """Description is optional on create."""
    serializer = TicketWriteSerializer(data={"title": "Title only"})
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data.get("description", "") == ""


@pytest.mark.django_db
def test_ticket_transition_serializer_valid_status() -> None:
    """Valid status choice passes validation."""
    serializer = TicketTransitionSerializer(data={"status": "in_progress"})
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["status"] == "in_progress"


@pytest.mark.django_db
def test_ticket_transition_serializer_rejects_invalid_status() -> None:
    """Invalid status choice is rejected."""
    serializer = TicketTransitionSerializer(data={"status": "invalid"})
    assert not serializer.is_valid()
    assert "status" in serializer.errors


@pytest.mark.django_db
def test_ticket_assign_serializer_accepts_agent(
    agent_user: User,
) -> None:
    """Assignee may be an agent."""
    serializer = TicketAssignSerializer(data={"assigned_to": agent_user.id})
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["assigned_to"] == agent_user


@pytest.mark.django_db
def test_ticket_assign_serializer_accepts_null() -> None:
    """Null assignee is allowed for unassignment."""
    serializer = TicketAssignSerializer(data={"assigned_to": None})
    assert serializer.is_valid(), serializer.errors
    assert serializer.validated_data["assigned_to"] is None


@pytest.mark.django_db
def test_ticket_assign_serializer_rejects_requestor(
    requestor_user: User,
) -> None:
    """Requestors cannot be assigned as agents."""
    serializer = TicketAssignSerializer(data={"assigned_to": requestor_user.id})
    assert not serializer.is_valid()
    assert "assigned_to" in serializer.errors


@pytest.mark.django_db
def test_comment_serializer_valid_message(requestor_user: User) -> None:
    """Valid comment message passes validation."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    comment = Comment.objects.create(
        ticket=ticket,
        message="Hello",
        created_by=requestor_user,
    )
    serializer = CommentSerializer(comment)
    assert serializer.data["message"] == "Hello"
    assert serializer.data["created_by"]["id"] == requestor_user.id


@pytest.mark.django_db
def test_comment_serializer_rejects_blank_message() -> None:
    """Blank comment message is rejected."""
    serializer = CommentSerializer(data={"message": ""})
    assert not serializer.is_valid()
    assert "message" in serializer.errors


@pytest.mark.django_db
def test_comment_serializer_requires_message() -> None:
    """Comment message is required."""
    serializer = CommentSerializer(data={})
    assert not serializer.is_valid()
    assert "message" in serializer.errors


@pytest.mark.django_db
def test_ticket_read_serializer_includes_comment_count(
    requestor_user: User,
) -> None:
    """Read serializer returns comment count from related manager."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    Comment.objects.create(
        ticket=ticket,
        message="One",
        created_by=requestor_user,
    )
    Comment.objects.create(
        ticket=ticket,
        message="Two",
        created_by=requestor_user,
    )
    data = TicketReadSerializer(ticket).data
    assert data["comment_count"] == 2


@pytest.mark.django_db
def test_ticket_read_serializer_uses_annotation_when_present(
    requestor_user: User,
) -> None:
    """Read serializer prefers annotated comment_count when set."""
    ticket = Ticket.objects.create(title="Ticket", created_by=requestor_user)
    ticket.comment_count = 5  # type: ignore[attr-defined]
    data = TicketReadSerializer(ticket).data
    assert data["comment_count"] == 5
