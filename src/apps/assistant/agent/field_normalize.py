"""Normalize model-emitted ticket field values to API choice codes."""

from __future__ import annotations

from django.db.models import TextChoices


def _normalize_choice(value: str, choices: type[TextChoices]) -> str:
    cleaned = value.strip().lower().replace("-", "_").replace(" ", "_")
    codes = {code for code, _ in choices.choices}
    if cleaned in codes:
        return cleaned
    label_map = {
        str(label).strip().lower().replace("-", "_").replace(" ", "_"): code
        for code, label in choices.choices
    }
    if cleaned in label_map:
        return label_map[cleaned]
    return cleaned


def normalize_ticket_priority(value: str) -> str:
    from apps.tickets.models import Ticket

    return _normalize_choice(value, Ticket.Priority)


def normalize_ticket_status(value: str) -> str:
    from apps.tickets.models import Ticket

    return _normalize_choice(value, Ticket.Status)


def priority_display_label(code: str) -> str:
    from apps.tickets.models import Ticket

    return dict(Ticket.Priority.choices).get(code, code)
