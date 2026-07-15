"""Tests for SystemBaseModel managers."""

import pytest

from apps.tickets.models import Ticket
from apps.users.models import User


@pytest.mark.django_db
def test_default_manager_hides_archived_tickets(requestor_user: User) -> None:
    """Archived tickets are excluded from the default manager."""
    active_ticket = Ticket.objects.create(
        title="Active",
        created_by=requestor_user,
    )
    archived_ticket = Ticket.all_objects.create(
        title="Archived",
        created_by=requestor_user,
        archive_status=True,
    )

    visible_ids = set(Ticket.objects.values_list("id", flat=True))

    assert active_ticket.id in visible_ids
    assert archived_ticket.id not in visible_ids


@pytest.mark.django_db
def test_all_objects_returns_archived_tickets(requestor_user: User) -> None:
    """The all_objects manager includes archived records."""
    archived_ticket = Ticket.all_objects.create(
        title="Archived",
        created_by=requestor_user,
        archive_status=True,
    )

    assert Ticket.all_objects.filter(id=archived_ticket.id).exists()
