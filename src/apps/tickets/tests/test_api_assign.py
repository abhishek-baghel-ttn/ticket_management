"""Tests for ticket assignment API."""

import pytest
from rest_framework import status

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.fixture
def unassigned_ticket(requestor_user: User) -> Ticket:
    """Unassigned ticket owned by requestor."""
    return Ticket.objects.create(
        title="Unassigned",
        created_by=requestor_user,
    )


@pytest.mark.integration
@pytest.mark.django_db
def test_admin_can_assign_ticket(
    api_client,
    admin_user: User,
    agent_user: User,
    unassigned_ticket: Ticket,
) -> None:
    """Admin can assign a ticket to an agent."""
    api_client.force_authenticate(user=admin_user)
    response = api_client.post(
        f"/api/v1/tickets/{unassigned_ticket.id}/assign/",
        {"assigned_to": agent_user.id},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["assigned_to"]["id"] == agent_user.id


@pytest.mark.integration
@pytest.mark.django_db
def test_admin_can_unassign_ticket(
    api_client,
    admin_user: User,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Admin can unassign a ticket."""
    ticket = Ticket.objects.create(
        title="Assigned",
        created_by=requestor_user,
        assigned_to=agent_user,
    )
    api_client.force_authenticate(user=admin_user)
    response = api_client.post(
        f"/api/v1/tickets/{ticket.id}/assign/",
        {"assigned_to": None},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["assigned_to"] is None


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_cannot_assign_ticket(
    api_client,
    agent_user: User,
    unassigned_ticket: Ticket,
) -> None:
    """Non-admin users cannot assign tickets."""
    api_client.force_authenticate(user=agent_user)
    response = api_client.post(
        f"/api/v1/tickets/{unassigned_ticket.id}/assign/",
        {"assigned_to": agent_user.id},
        format="json",
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.integration
@pytest.mark.django_db
def test_assign_to_requestor_returns_400(
    api_client,
    admin_user: User,
    requestor_user: User,
    unassigned_ticket: Ticket,
) -> None:
    """Assigning to a requestor returns validation error."""
    api_client.force_authenticate(user=admin_user)
    response = api_client.post(
        f"/api/v1/tickets/{unassigned_ticket.id}/assign/",
        {"assigned_to": requestor_user.id},
        format="json",
    )
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.data["success"] is False
