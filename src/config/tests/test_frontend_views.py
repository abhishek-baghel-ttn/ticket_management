"""Smoke tests for server-rendered frontend template routes."""

import pytest
from django.test import Client
from django.urls import reverse

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.fixture
def django_client() -> Client:
    """Return a Django test client."""
    return Client()


@pytest.mark.django_db
def test_home_redirects_to_dashboard(django_client: Client) -> None:
    """Root URL redirects to the dashboard."""
    response = django_client.get("/")
    assert response.status_code == 302
    assert response.url == reverse("dashboard")


@pytest.mark.django_db
def test_login_page_renders(django_client: Client) -> None:
    """Login page returns 200."""
    response = django_client.get(reverse("login"))
    assert response.status_code == 200
    assert b"Sign in" in response.content


@pytest.mark.django_db
def test_dashboard_page_renders(django_client: Client) -> None:
    """Dashboard page returns 200."""
    response = django_client.get(reverse("dashboard"))
    assert response.status_code == 200
    assert b"Tickets" in response.content


@pytest.mark.django_db
def test_ticket_create_page_renders(django_client: Client) -> None:
    """Ticket create page returns 200."""
    response = django_client.get(reverse("ticket-create"))
    assert response.status_code == 200
    assert b"Create Ticket" in response.content


@pytest.mark.django_db
def test_ticket_detail_page_renders(
    django_client: Client,
    agent_user: User,
    admin_user: User,
) -> None:
    """Ticket detail page returns 200 with agent context."""
    ticket = Ticket.objects.create(
        title="Detail ticket",
        created_by=admin_user,
        assigned_to=agent_user,
    )
    response = django_client.get(
        reverse("ticket-detail", kwargs={"ticket_id": ticket.id})
    )
    assert response.status_code == 200
    assert b"ticketDetailPage" in response.content
    assert str(ticket.id).encode() in response.content


@pytest.mark.django_db
def test_ticket_edit_page_renders(django_client: Client, requestor_user: User) -> None:
    """Ticket edit page returns 200."""
    ticket = Ticket.objects.create(title="Edit me", created_by=requestor_user)
    response = django_client.get(
        reverse("ticket-edit", kwargs={"ticket_id": ticket.id})
    )
    assert response.status_code == 200
    assert b"Edit Ticket" in response.content


@pytest.mark.django_db
def test_ticket_detail_includes_agents_json(
    django_client: Client,
    agent_user: User,
    requestor_user: User,
) -> None:
    """Ticket detail embeds assignable agents for the assign modal."""
    ticket = Ticket.objects.create(title="Assign context", created_by=requestor_user)
    response = django_client.get(
        reverse("ticket-detail", kwargs={"ticket_id": ticket.id})
    )
    assert response.status_code == 200
    assert agent_user.email.encode() in response.content
    assert agent_user.name.encode() in response.content
