"""Tests for ticket API endpoints."""

import pytest
from rest_framework import status

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.fixture
def requestor_ticket(requestor_user: User) -> Ticket:
    """Ticket created by the requestor."""
    return Ticket.objects.create(
        title="Requestor ticket",
        description="Help needed",
        created_by=requestor_user,
    )


@pytest.fixture
def other_requestor_ticket(agent_user: User) -> Ticket:
    """Ticket created by another requestor."""
    other = User.objects.create_user(
        email="other@test.com",
        name="Other User",
        password="testpass123",
        role=User.Role.REQUESTOR,
    )
    return Ticket.objects.create(
        title="Other ticket",
        description="Private",
        created_by=other,
        assigned_to=agent_user,
    )


@pytest.mark.integration
@pytest.mark.django_db
def test_unauthenticated_ticket_list_returns_401(api_client) -> None:
    """Unauthenticated requests are rejected."""
    response = api_client.get("/api/v1/tickets/")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED


@pytest.mark.integration
@pytest.mark.django_db
def test_create_ticket(auth_client, requestor_user: User) -> None:
    """Authenticated user can create a ticket."""
    response = auth_client.post(
        "/api/v1/tickets/",
        {
            "title": "VPN issue",
            "description": "Cannot connect",
            "priority": "high",
        },
        format="json",
    )
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["title"] == "VPN issue"
    assert response.data["status"] == "open"
    assert response.data["created_by"]["id"] == requestor_user.id


@pytest.mark.integration
@pytest.mark.django_db
def test_requestor_sees_only_own_tickets(
    auth_client,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestors list only tickets they created."""
    response = auth_client.get("/api/v1/tickets/")
    assert response.status_code == status.HTTP_200_OK
    ids = {item["id"] for item in response.data["results"]}
    assert requestor_ticket.id in ids
    assert other_requestor_ticket.id not in ids


@pytest.mark.integration
@pytest.mark.django_db
def test_agent_sees_all_tickets(
    api_client,
    agent_user: User,
    requestor_ticket: Ticket,
    other_requestor_ticket: Ticket,
) -> None:
    """Agents can list all tickets."""
    api_client.force_authenticate(user=agent_user)
    response = api_client.get("/api/v1/tickets/")
    assert response.status_code == status.HTTP_200_OK
    ids = {item["id"] for item in response.data["results"]}
    assert requestor_ticket.id in ids
    assert other_requestor_ticket.id in ids


@pytest.mark.integration
@pytest.mark.django_db
def test_filter_tickets_by_status(auth_client, requestor_user: User) -> None:
    """Ticket list supports status filter."""
    Ticket.objects.create(
        title="Open ticket",
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
    )
    Ticket.objects.create(
        title="Closed ticket",
        status=Ticket.Status.CLOSED,
        created_by=requestor_user,
    )
    response = auth_client.get("/api/v1/tickets/?status=open")
    assert response.status_code == status.HTTP_200_OK
    assert all(item["status"] == "open" for item in response.data["results"])


@pytest.mark.integration
@pytest.mark.django_db
def test_search_tickets_by_title(auth_client, requestor_user: User) -> None:
    """Ticket list supports search on title and description."""
    Ticket.objects.create(title="UniqueAlpha", created_by=requestor_user)
    Ticket.objects.create(title="Other", created_by=requestor_user)
    response = auth_client.get("/api/v1/tickets/?search=UniqueAlpha")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data["results"]) == 1
    assert response.data["results"][0]["title"] == "UniqueAlpha"


@pytest.mark.integration
@pytest.mark.django_db
def test_update_own_ticket(auth_client, requestor_ticket: Ticket) -> None:
    """Requestor can update their own ticket fields."""
    response = auth_client.patch(
        f"/api/v1/tickets/{requestor_ticket.id}/",
        {"title": "Updated title", "priority": "critical"},
        format="json",
    )
    assert response.status_code == status.HTTP_200_OK
    assert response.data["title"] == "Updated title"
    assert response.data["priority"] == "critical"


@pytest.mark.integration
@pytest.mark.django_db
def test_requestor_cannot_update_other_ticket(
    auth_client,
    other_requestor_ticket: Ticket,
) -> None:
    """Requestor cannot update another user's ticket."""
    response = auth_client.patch(
        f"/api/v1/tickets/{other_requestor_ticket.id}/",
        {"title": "Hacked"},
        format="json",
    )
    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.integration
@pytest.mark.django_db
def test_archive_own_ticket(auth_client, requestor_ticket: Ticket) -> None:
    """Requestor can soft-delete their own ticket."""
    response = auth_client.delete(f"/api/v1/tickets/{requestor_ticket.id}/")
    assert response.status_code == status.HTTP_204_NO_CONTENT
    requestor_ticket.refresh_from_db()
    assert requestor_ticket.archive_status is True
