"""Ticket field normalization for LLM tool arguments."""

from apps.assistant.agent.field_normalize import (
    normalize_ticket_priority,
    normalize_ticket_status,
)
from apps.assistant.agent.tool_schemas import coerce_tool_args


def test_normalize_priority_title_case() -> None:
    assert normalize_ticket_priority("Medium") == "medium"
    assert normalize_ticket_priority("HIGH") == "high"


def test_normalize_status_spaced_label() -> None:
    assert normalize_ticket_status("In Progress") == "in_progress"
    assert normalize_ticket_status("closed") == "closed"


def test_coerce_tool_args_normalizes_priority() -> None:
    args = coerce_tool_args(
        {"title": "Test", "priority": "Critical", "ticket_id": 3.0},
    )
    assert args["priority"] == "critical"
    assert args["ticket_id"] == 3
