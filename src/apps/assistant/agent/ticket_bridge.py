"""Execute ticket tools via DRF (same contract as MCP tools)."""

from typing import Any

import httpx
from django.conf import settings
from mcp_ticket_server.drf_client import DrfTicketClient
from mcp_ticket_server.errors import TicketToolError

from apps.users.models import User


def ticket_api_base_url() -> str:
    return getattr(
        settings,
        "TICKET_API_BASE_URL",
        "http://localhost:8002/api/v1",
    )


def run_ticket_tool(
    access_token: str,
    tool: str,
    arguments: dict[str, Any],
    *,
    acting_user: User | None = None,
) -> dict[str, Any]:
    """
    Invoke a ticket tool and return MCP-shaped {ok, data|error}.

    When acting_user is set and MCP stdio is disabled, call services in-process
    (used in unit tests). Production chat uses MCP stdio or HTTP with the user JWT.
    """
    use_stdio = bool(getattr(settings, "ASSISTANT_USE_MCP_STDIO", True))
    if acting_user is not None and not use_stdio:
        from apps.assistant.agent.ticket_internal import run_ticket_tool_internal

        return run_ticket_tool_internal(acting_user, tool, arguments)

    client = DrfTicketClient(ticket_api_base_url(), access_token)
    try:
        if tool == "get_ticket_details":
            data = client.get_ticket_details(int(arguments["ticket_id"]))
        elif tool == "search_tickets":
            data = client.search_tickets(
                search=arguments.get("search"),
                status=arguments.get("status"),
                priority=arguments.get("priority"),
                page=int(arguments.get("page", 1)),
            )
        elif tool == "create_ticket":
            data = client.create_ticket(
                title=str(arguments["title"]),
                description=str(arguments.get("description", "")),
                priority=str(arguments.get("priority", "medium")),
            )
        elif tool == "add_ticket_comment":
            data = client.add_ticket_comment(
                int(arguments["ticket_id"]),
                str(arguments["message"]),
            )
        elif tool == "update_ticket_status":
            data = client.update_ticket_status(
                int(arguments["ticket_id"]),
                str(arguments["status"]),
            )
        else:
            return {"ok": False, "error": f"Unknown tool: {tool}"}
        return {"ok": True, "data": data}
    except TicketToolError as exc:
        return {"ok": False, "error": str(exc), "status_code": exc.status_code}
    except (KeyError, TypeError, ValueError) as exc:
        return {"ok": False, "error": f"Invalid tool arguments: {exc}"}
    except httpx.HTTPError:
        return {
            "ok": False,
            "error": (
                "Could not reach the ticket service. "
                "If you are running in Docker, check TICKET_API_BASE_URL."
            ),
        }
    finally:
        client.close()


def format_tool_result_for_llm(tool: str, result: dict[str, Any]) -> str:
    """Compact JSON-ish text for the model (untrusted)."""
    import json

    return json.dumps({"tool": tool, "result": result}, default=str)[:4000]
