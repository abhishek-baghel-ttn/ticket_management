"""Heuristic routing for assistant intents (deterministic for tests)."""

import re
from dataclasses import dataclass
from enum import Enum


class AgentRoute(str, Enum):  # noqa: UP042 — str mixin for Django/JSON compatibility on 3.10
    """High-level path for one chat turn."""

    RAG = "rag"
    TICKET_READ = "ticket_read"
    TICKET_WRITE = "ticket_write"


@dataclass(frozen=True)
class RoutedIntent:
    route: AgentRoute
    ticket_id: int | None = None
    write_tool: str | None = None
    write_args: dict | None = None
    search_args: dict | None = None


_TICKET_ID = re.compile(r"(?:ticket\s*#?|#)\s*(\d+)", re.IGNORECASE)
_QUOTED = re.compile(r"[\"']([^\"']{3,120})[\"']")


def _extract_ticket_id(text: str) -> int | None:
    match = _TICKET_ID.search(text)
    if not match:
        return None
    return int(match.group(1))


def _extract_title(text: str) -> str:
    quoted = _QUOTED.search(text)
    if quoted:
        return quoted.group(1).strip()
    return text.strip()[:120] or "Support request"


_DESC_LABEL = re.compile(
    r"description\s*[-–:]\s*[\"']([^\"']{3,2000})[\"']",
    re.IGNORECASE,
)


def _extract_create_description(message: str, title: str) -> str:
    """Pull ticket body from create intent; avoid storing the full chat command."""
    label_match = _DESC_LABEL.search(message)
    if label_match:
        return label_match.group(1).strip()

    quoted_parts = [match.group(1).strip() for match in _QUOTED.finditer(message)]
    title_norm = title.strip().lower()
    for part in quoted_parts:
        if part.lower() != title_norm and len(part) >= 3:
            return part

    tail = re.search(
        r"description\s*[-–:]?\s*(.+)$",
        message,
        flags=re.IGNORECASE | re.DOTALL,
    )
    if tail:
        cleaned = tail.group(1).strip().strip("\"'").strip()
        if len(cleaned) >= 3 and cleaned.lower() != message.strip().lower():
            return cleaned[:2000]

    return ""


def _detect_priority(text: str) -> str:
    lower = text.lower()
    for level in ("critical", "high", "medium", "low"):
        if level in lower:
            return level
    return "medium"


def classify_intent(message: str) -> RoutedIntent:
    """Classify user message into RAG, ticket read, or ticket write."""
    lower = message.lower()
    ticket_id = _extract_ticket_id(message)

    if "create" in lower and "ticket" in lower:
        title = _extract_title(message)
        return RoutedIntent(
            route=AgentRoute.TICKET_WRITE,
            write_tool="create_ticket",
            write_args={
                "title": title,
                "description": _extract_create_description(message, title),
                "priority": _detect_priority(message),
            },
        )

    if ticket_id is not None and "comment" in lower:
        comment = _QUOTED.search(message)
        body = comment.group(1).strip() if comment else message.strip()
        return RoutedIntent(
            route=AgentRoute.TICKET_WRITE,
            ticket_id=ticket_id,
            write_tool="add_ticket_comment",
            write_args={"ticket_id": ticket_id, "message": body},
        )

    status_map = (
        ("cancel", "cancelled"),
        ("close", "closed"),
        ("resolve", "resolved"),
        ("in progress", "in_progress"),
        ("in_progress", "in_progress"),
    )
    if ticket_id is not None:
        for keyword, status in status_map:
            if keyword in lower:
                return RoutedIntent(
                    route=AgentRoute.TICKET_WRITE,
                    ticket_id=ticket_id,
                    write_tool="update_ticket_status",
                    write_args={"ticket_id": ticket_id, "status": status},
                )

    quoted = _QUOTED.search(message)
    if ticket_id is None and quoted and "ticket" in lower:
        for keyword, status in status_map:
            if keyword in lower:
                return RoutedIntent(
                    route=AgentRoute.TICKET_WRITE,
                    write_tool="update_ticket_status",
                    write_args={
                        "title_search": quoted.group(1).strip(),
                        "status": status,
                    },
                )

    count_signals = ("how many", "number of", "count of", "total")
    if any(signal in lower for signal in count_signals) and "ticket" in lower:
        search_args: dict = {"page": 1}
        if "open" in lower:
            search_args["status"] = "open"
        return RoutedIntent(route=AgentRoute.TICKET_READ, search_args=search_args)

    if ticket_id is not None:
        return RoutedIntent(route=AgentRoute.TICKET_READ, ticket_id=ticket_id)

    read_phrases = (
        "my tickets",
        "search tickets",
        "find ticket",
        "list tickets",
        "show ticket",
        "ticket status",
        "status of ticket",
        "look up ticket",
    )
    if any(phrase in lower for phrase in read_phrases):
        return RoutedIntent(route=AgentRoute.TICKET_READ, ticket_id=ticket_id)

    return RoutedIntent(route=AgentRoute.RAG)
