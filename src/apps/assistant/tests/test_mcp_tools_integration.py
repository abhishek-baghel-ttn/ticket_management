"""Integration tests: MCP DRF client against the real ticket API."""

import pytest
from mcp_ticket_server.drf_client import DrfTicketClient
from mcp_ticket_server.errors import TicketToolError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.fixture
def other_requestor(db: None) -> User:
    return User.objects.create_user(
        email="other@example.com",
        password="testpass123",
        name="Other User",
        role=User.Role.REQUESTOR,
    )


@pytest.fixture
def requestor_ticket(requestor_user: User) -> Ticket:
    return Ticket.objects.create(
        title="My VPN issue",
        description="Cannot connect",
        priority=Ticket.Priority.MEDIUM,
        status=Ticket.Status.OPEN,
        created_by=requestor_user,
        updated_by=requestor_user,
    )


@pytest.fixture
def other_ticket(other_requestor: User) -> Ticket:
    return Ticket.objects.create(
        title="Private issue",
        description="Secret",
        priority=Ticket.Priority.LOW,
        status=Ticket.Status.OPEN,
        created_by=other_requestor,
        updated_by=other_requestor,
    )


def _client_for(user: User, live_server) -> DrfTicketClient:
    access = str(RefreshToken.for_user(user).access_token)
    return DrfTicketClient(f"{live_server.url}/api/v1", access)


@pytest.mark.django_db
def test_mcp_client_reads_own_ticket(
    live_server,
    requestor_user: User,
    requestor_ticket: Ticket,
) -> None:
    client = _client_for(requestor_user, live_server)
    data = client.get_ticket_details(requestor_ticket.id)
    assert data["id"] == requestor_ticket.id
    assert data["title"] == "My VPN issue"


@pytest.mark.django_db
def test_mcp_client_cannot_read_other_users_ticket(
    live_server,
    requestor_user: User,
    other_ticket: Ticket,
) -> None:
    client = _client_for(requestor_user, live_server)
    with pytest.raises(TicketToolError) as exc:
        client.get_ticket_details(other_ticket.id)
    assert exc.value.status_code == 404


@pytest.mark.django_db
def test_mcp_client_create_and_search(
    live_server,
    requestor_user: User,
) -> None:
    client = _client_for(requestor_user, live_server)
    created = client.create_ticket(
        title="Login failure",
        description="SSO broken",
        priority="high",
    )
    assert created["title"] == "Login failure"
    listed = client.search_tickets(search="Login")
    assert listed["count"] >= 1
    ids = [item["id"] for item in listed["results"]]
    assert created["id"] in ids
