"""Tests for ticket CSV export API."""

import pytest
from rest_framework import status

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.mark.integration
@pytest.mark.django_db
def test_export_returns_csv_for_own_tickets(auth_client, requestor_user: User) -> None:
    """Export returns CSV scoped to tickets created by the user."""
    Ticket.objects.create(
        title="My ticket",
        description="Export me",
        created_by=requestor_user,
    )
    other = User.objects.create_user(
        email="other-export@test.com",
        name="Other",
        password="testpass123",
        role=User.Role.REQUESTOR,
    )
    Ticket.objects.create(title="Not mine", created_by=other)

    response = auth_client.get("/api/v1/tickets/export/")
    assert response.status_code == status.HTTP_200_OK
    assert response["Content-Type"] == "text/csv"
    assert 'filename="tickets.csv"' in response["Content-Disposition"]
    body = response.content.decode()
    assert "My ticket" in body
    assert "Not mine" not in body


@pytest.mark.integration
@pytest.mark.django_db
def test_export_returns_csv_for_agent_visible_tickets(
    api_client,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Agents export dashboard-visible tickets, not only ones they created."""
    Ticket.objects.create(
        title="Requestor ticket",
        description="Visible to agent",
        created_by=requestor_user,
    )
    api_client.force_authenticate(user=agent_user)

    response = api_client.get("/api/v1/tickets/export/")
    assert response.status_code == status.HTTP_200_OK
    body = response.content.decode()
    assert "Requestor ticket" in body


@pytest.mark.integration
@pytest.mark.django_db
def test_export_uses_sentence_case_headers_and_values(
    auth_client,
    requestor_user: User,
) -> None:
    """Export uses sentence case headers and status/priority values."""
    Ticket.objects.create(
        title="Sentence case ticket",
        description="Export formatting",
        priority=Ticket.Priority.HIGH,
        status=Ticket.Status.IN_PROGRESS,
        created_by=requestor_user,
    )

    response = auth_client.get("/api/v1/tickets/export/")
    assert response.status_code == status.HTTP_200_OK
    lines = response.content.decode().strip().splitlines()
    assert lines[0] == (
        "Title,Description,Priority,Status,Assigned to,Created at,Updated at"
    )
    assert ",High,In progress," in lines[1]


@pytest.mark.integration
@pytest.mark.django_db
def test_export_with_no_tickets_returns_header_only(auth_client) -> None:
    """Export with no tickets still returns CSV header row."""
    response = auth_client.get("/api/v1/tickets/export/")
    assert response.status_code == status.HTTP_200_OK
    lines = response.content.decode().strip().splitlines()
    assert len(lines) == 1
    assert lines[0] == (
        "Title,Description,Priority,Status,Assigned to,Created at,Updated at"
    )
