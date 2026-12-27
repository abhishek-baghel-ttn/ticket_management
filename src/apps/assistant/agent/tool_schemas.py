"""LLM tool schemas: in-process RAG search + MCP ticket tools."""

from __future__ import annotations

from typing import Any

SEARCH_KNOWLEDGE_TOOL = "search_knowledge"

WRITE_TOOLS = frozenset(
    {
        "create_ticket",
        "add_ticket_comment",
        "update_ticket_status",
    }
)

_ID_FIELDS = frozenset({"ticket_id"})


def knowledge_tool_schema() -> dict[str, Any]:
    return {
        "name": SEARCH_KNOWLEDGE_TOOL,
        "description": (
            "Search static policies and how-to guides in the knowledge base "
            "(SLA, priority, ticket lifecycle, roles). Use for policy and FAQ "
            "questions—not for live ticket status or user-specific ticket data."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Natural-language search query.",
                }
            },
            "required": ["query"],
        },
    }


def mcp_tool_to_schema(tool: Any) -> dict[str, Any]:
    """Convert an MCP list_tools entry to a Gemini/LangChain tool schema."""
    raw = getattr(tool, "inputSchema", None) or getattr(tool, "parameters", None) or {}
    properties: dict[str, Any] = {}
    for name, prop in (raw.get("properties") or {}).items():
        if name == "created_by":
            continue
        properties[name] = _simplify_property(prop if isinstance(prop, dict) else {})
    required = [
        name
        for name in raw.get("required") or []
        if name != "created_by" and name in properties
    ]
    schema: dict[str, Any] = {
        "name": tool.name,
        "description": getattr(tool, "description", None) or tool.name,
        "parameters": {"type": "object", "properties": properties},
    }
    if required:
        schema["parameters"]["required"] = required
    return schema


def _simplify_property(prop: dict[str, Any]) -> dict[str, Any]:
    json_type = prop.get("type")
    if json_type in (None, "null"):
        for option in prop.get("anyOf") or []:
            if isinstance(option, dict) and option.get("type") not in (None, "null"):
                json_type = option["type"]
                break
    if json_type not in {"string", "integer", "number", "boolean"}:
        json_type = "string"
    simplified: dict[str, Any] = {"type": json_type}
    description = prop.get("description") or prop.get("title") or ""
    if description:
        simplified["description"] = description
    return simplified


def coerce_tool_args(args: dict[str, Any]) -> dict[str, Any]:
    """Normalize model-emitted tool args (float ticket ids, priority casing, etc.)."""
    from apps.assistant.agent.field_normalize import (
        normalize_ticket_priority,
        normalize_ticket_status,
    )

    prepared: dict[str, Any] = {}
    for key, value in args.items():
        if key in _ID_FIELDS and isinstance(value, float) and value.is_integer():
            prepared[key] = int(value)
        elif key == "priority" and isinstance(value, str):
            prepared[key] = normalize_ticket_priority(value)
        elif key == "status" and isinstance(value, str):
            prepared[key] = normalize_ticket_status(value)
        else:
            prepared[key] = value
    return prepared
