"""Tests for nested comment API."""

import pytest
from rest_framework import status

from apps.tickets.models import Comment, Ticket
from apps.users.models import User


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


@pytest.mark.integration
@pytest.mark.django_db
def test_create_comment_on_own_ticket(
    auth_client,
    requestor_ticket: Ticket,
    requestor_user: User,
) -> None:
    """Requestor can comment on their own ticket."""
    response = auth_client.post(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/",
        {"message": "More details"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["message"] == "More details"
    assert response.data["created_by"]["id"] == requestor_user.id


@pytest.mark.integration
@pytest.mark.django_db
def test_list_comments_on_ticket(auth_client, requestor_ticket: Ticket) -> None:
    """Comments can be listed for a visible ticket."""
    Comment.objects.create(
        ticket=requestor_ticket,
        message="First",
        created_by=requestor_ticket.created_by,
    )
    response = auth_client.get(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/",
    )
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_can_comment_on_assigned_ticket(
    api_client,
    agent_user: User,
    assigned_ticket: Ticket,
) -> None:
    """Agent can comment on assigned tickets."""
    api_client.force_authenticate(user=agent_user)
    response = api_client.post(
        f"/api/v1/tickets/{assigned_ticket.id}/comments/",
        {"message": "Working on it"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_cannot_comment_on_unassigned_ticket(
    api_client,
    agent_user: User,
    requestor_ticket: Ticket,
) -> None:
    """Agent cannot comment on tickets not assigned to them."""
    api_client.force_authenticate(user=agent_user)
    response = api_client.post(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/",
        {"message": "Should fail"},
        format="json",
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.integration
@pytest.mark.django_db
def test_update_own_comment(
    auth_client,
    requestor_ticket: Ticket,
    requestor_user: User,
) -> None:
    """Author can update their comment."""
    comment = Comment.objects.create(
        ticket=requestor_ticket,
        message="Original",
        created_by=requestor_user,
    )
    response = auth_client.patch(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/{comment.id}/",
        {"message": "Updated"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["message"] == "Updated"


@pytest.mark.integration
@pytest.mark.django_db
def test_delete_own_comment(
    auth_client,
    requestor_ticket: Ticket,
    requestor_user: User,
) -> None:
    """Author can soft-delete their comment."""
    comment = Comment.objects.create(
        ticket=requestor_ticket,
        message="Delete me",
        created_by=requestor_user,
    )
    response = auth_client.delete(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/{comment.id}/",
    )
    assert response.status_code == status.HTTP_204_NO_CONTENT
    comment.refresh_from_db()
    assert comment.archive_status is True


@pytest.mark.integration
@pytest.mark.django_db
def test_create_comment_with_blank_message_returns_400(
    auth_client,
    requestor_ticket: Ticket,
) -> None:
    """Blank comment message returns validation error."""
    response = auth_client.post(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/",
        {"message": ""},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["success"] is False
    assert "message" in response.data["errors"]


@pytest.mark.integration
@pytest.mark.django_db
def test_admin_can_comment_on_any_ticket(
    api_client,
    admin_user: User,
    requestor_ticket: Ticket,
) -> None:
    """Admin can comment on any visible ticket."""
    api_client.force_authenticate(user=admin_user)
    response = api_client.post(
        f"/api/v1/tickets/{requestor_ticket.id}/comments/",
        {"message": "Admin note"},
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
