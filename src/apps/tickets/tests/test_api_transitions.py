"""Tests for ticket status transition API."""

import pytest
from rest_framework import status

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.fixture
def open_ticket(requestor_user: User) -> Ticket:
    """Open ticket owned by requestor."""
    return Ticket.objects.create(
        title="Open ticket",
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
    )


@pytest.mark.integration
@pytest.mark.django_db
def test_valid_transition_open_to_in_progress(auth_client, open_ticket: Ticket) -> None:
    """Valid transition returns updated ticket."""
    response = auth_client.post(
        f"/api/v1/tickets/{open_ticket.id}/transition/",
        {"status": "in_progress"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["status"] == "in_progress"


@pytest.mark.integration
@pytest.mark.django_db
def test_invalid_transition_open_to_closed_returns_400(
    auth_client,
    open_ticket: Ticket,
) -> None:
    """Invalid transition returns 400 with error message."""
    response = auth_client.post(
        f"/api/v1/tickets/{open_ticket.id}/transition/",
        {"status": "closed"},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["success"] is False
    assert "status" in response.data["errors"]


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_can_transition_assigned_ticket(
    api_client,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Agent can transition tickets assigned to them."""
    ticket = Ticket.objects.create(
        title="Assigned",
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
        assigned_to=agent_user,
    )
    api_client.force_authenticate(user=agent_user)
    response = api_client.post(
        f"/api/v1/tickets/{ticket.id}/transition/",
        {"status": "in_progress"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_cannot_transition_unassigned_ticket(
    api_client,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Agent cannot transition tickets not assigned to them."""
    ticket = Ticket.objects.create(
        title="Unassigned",
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
    )
    api_client.force_authenticate(user=agent_user)
    response = api_client.post(
        f"/api/v1/tickets/{ticket.id}/transition/",
        {"status": "in_progress"},
        format="json",
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN
