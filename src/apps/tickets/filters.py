"""Ticket list filters."""

import django_filters

from apps.tickets.models import Ticket


class TicketFilter(django_filters.FilterSet):
    """Filter tickets by status and priority."""

    status = django_filters.ChoiceFilter(choices=Ticket.Status.choices)
    priority = django_filters.ChoiceFilter(choices=Ticket.Priority.choices)

    class Meta:
        model = Ticket
        fields = ("status", "priority")
