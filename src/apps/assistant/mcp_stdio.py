"""Spawn the ticket MCP server over stdio and call tools."""

from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import dataclass
from typing import Any

from django.conf import settings

logger = logging.getLogger(__name__)


class McpSessionError(RuntimeError):
    """MCP subprocess or protocol failure."""


def _project_root() -> str:
    return str(getattr(settings, "PROJECT_ROOT", settings.BASE_DIR.parent))


def _child_env(access_token: str) -> dict[str, str]:
    env = os.environ.copy()
    env["ASSISTANT_USER_JWT"] = access_token.strip()
    env["TICKET_API_BASE_URL"] = getattr(
        settings,
        "TICKET_API_BASE_URL",
        "http://localhost:8002/api/v1",
    )
    root = _project_root()
    current = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = root if not current else root + os.pathsep + current
    return env


def _parse_tool_result(result: Any) -> dict[str, Any]:
    structured = getattr(result, "structuredContent", None)
    if isinstance(structured, dict):
        if getattr(result, "isError", False):
            text = _result_text(result)
            err = text or structured.get("error") or "Tool failed."
            return {"ok": False, "error": err}
        if "ok" in structured:
            return structured
        return {"ok": True, "data": structured}

    text = _result_text(result)
    if getattr(result, "isError", False):
        return {"ok": False, "error": text or "Tool failed."}
    if not text:
        return {"ok": True}
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return {"ok": True, "data": {"result": text}}
    if isinstance(parsed, dict):
        if "ok" in parsed:
            return parsed
        return {"ok": True, "data": parsed}
    return {"ok": True, "data": parsed}


def _result_text(result: Any) -> str:
    parts: list[str] = []
    for block in getattr(result, "content", None) or []:
        text = getattr(block, "text", None)
        if text:
            parts.append(text)
    return "\n".join(parts)


def _use_mcp_stdio() -> bool:
    return bool(getattr(settings, "ASSISTANT_USE_MCP_STDIO", True))


@dataclass
class McpToolSession:
    """One stdio MCP subprocess for multiple tool calls in a single chat turn."""

    access_token: str
    _tools_listed: Any = None
    _session: Any = None
    _session_cm: Any = None
    _stdio_cm: Any = None

    async def __aenter__(self) -> McpToolSession:
        if not _use_mcp_stdio():
            return self
        from mcp import ClientSession
        from mcp.client.stdio import StdioServerParameters, stdio_client

        params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_ticket_server"],
            cwd=_project_root(),
            env=_child_env(self.access_token),
        )
        self._stdio_cm = stdio_client(params)
        read, write = await self._stdio_cm.__aenter__()
        self._session_cm = ClientSession(read, write)
        self._session = await self._session_cm.__aenter__()
        await self._session.initialize()
        self._tools_listed = await self._session.list_tools()
        return self

    async def __aexit__(self, *exc: object) -> None:
        if not _use_mcp_stdio() or self._session_cm is None:
            return
        try:
            await self._session_cm.__aexit__(*exc)
        finally:
            await self._stdio_cm.__aexit__(*exc)

    def mcp_tools(self) -> list[Any]:
        if not _use_mcp_stdio() or self._tools_listed is None:
            return []
        return list(self._tools_listed.tools)

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        if not _use_mcp_stdio():
            msg = "MCP stdio is disabled (ASSISTANT_USE_MCP_STDIO=false)."
            raise McpSessionError(msg)
        try:
            outcome = await self._session.call_tool(name, arguments=arguments)
        except Exception:  # noqa: BLE001 — surface as tool failure
            logger.exception("MCP call_tool failed for %s", name)
            return {
                "ok": False,
                "error": (
                    "The ticket tool service is temporarily unavailable. "
                    "Please try again shortly."
                ),
            }
        return _parse_tool_result(outcome)


def release_db_connections_before_mcp() -> None:
    """Avoid holding DB locks while the MCP child HTTP-calls back into Django."""
    from django.db import connection, transaction

    if not connection.in_atomic_block:
        transaction.commit()
    connection.close()


def refresh_db_after_mcp() -> None:
    """Ensure the request thread uses a fresh DB connection after asyncio/MCP."""
    from django.db import close_old_connections

    close_old_connections()


async def run_with_mcp_session(
    access_token: str,
    callback: Any,
) -> Any:
    """Run ``callback(mcp_session)`` with a live stdio MCP session."""
    async with McpToolSession(access_token) as session:
        return await callback(session)
