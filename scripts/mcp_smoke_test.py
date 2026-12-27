#!/usr/bin/env python3
"""
Spawn the ticket MCP server and call one tool over the real MCP protocol.

Usage (from repo root, API running, venv + requirements-ai installed):

  export ASSISTANT_USER_JWT="<access from POST /api/v1/auth/token/>"
  export TICKET_API_BASE_URL=http://localhost:8002/api/v1
  python scripts/mcp_smoke_test.py
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import get_default_environment, stdio_client

REPO_ROOT = Path(__file__).resolve().parents[1]


async def run_smoke() -> int:
    token = os.environ.get("ASSISTANT_USER_JWT", "").strip()
    if not token:
        print("Set ASSISTANT_USER_JWT to a valid access token.", file=sys.stderr)
        return 1

    env = get_default_environment()
    env["ASSISTANT_USER_JWT"] = token
    env.setdefault("TICKET_API_BASE_URL", "http://localhost:8002/api/v1")

    params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_ticket_server"],
        cwd=str(REPO_ROOT),
        env=env,
    )

    print("Starting MCP server subprocess and listing tools…")
    async with stdio_client(params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = sorted(tool.name for tool in tools.tools)
            print("Tools:", ", ".join(names))
            expected = {
                "add_ticket_comment",
                "create_ticket",
                "get_ticket_details",
                "search_tickets",
                "update_ticket_status",
            }
            missing = expected - set(names)
            if missing:
                print("Missing tools:", missing, file=sys.stderr)
                return 1

            print("Calling search_tickets(search='') …")
            result = await session.call_tool(
                "search_tickets",
                arguments={"search": "", "page": 1},
            )
            text_parts = [
                block.text
                for block in result.content
                if block.type == "text" and block.text
            ]
            payload = json.loads(text_parts[0]) if text_parts else {}
            print(json.dumps(payload, indent=2)[:2000])
            if not payload.get("ok"):
                print("Tool returned ok=false — check JWT and API.", file=sys.stderr)
                return 1
            count = payload.get("data", {}).get("count")
            print(f"OK — search_tickets returned count={count!r}")
    return 0


def main() -> None:
    raise SystemExit(asyncio.run(run_smoke()))


if __name__ == "__main__":
    main()