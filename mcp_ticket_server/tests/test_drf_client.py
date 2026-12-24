"""Unit tests for the DRF HTTP adapter (httpx mocked)."""

import json

import httpx
import pytest

from mcp_ticket_server.drf_client import DrfTicketClient
from mcp_ticket_server.errors import TicketToolError


def _client(handler: httpx.MockTransport) -> DrfTicketClient:
    http = httpx.Client(transport=handler, base_url="http://test/api/v1")
    return DrfTicketClient("http://test/api/v1", "test-jwt", http_client=http)


def test_get_ticket_details_success() -> None:
    ticket = {"id": 5, "title": "VPN", "status": "open"}

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.headers["authorization"] == "Bearer test-jwt"
        assert request.url.path == "/api/v1/tickets/5/"
        return httpx.Response(200, json=ticket)

    client = _client(httpx.MockTransport(handler))
    assert client.get_ticket_details(5) == ticket


def test_get_ticket_details_not_found() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            404,
            json={"success": False, "errors": {"detail": "Not found."}},
        )

    client = _client(httpx.MockTransport(handler))
    with pytest.raises(TicketToolError) as exc:
        client.get_ticket_details(999)
    assert exc.value.status_code == 404
    assert "not found" in str(exc.value).lower()


def test_transition_invalid_status() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert json.loads(request.content) == {"status": "closed"}
        return httpx.Response(
            400,
            json={
                "success": False,
                "errors": {"status": ["Cannot transition from open to closed."]},
            },
        )

    client = _client(httpx.MockTransport(handler))
    with pytest.raises(TicketToolError) as exc:
        client.update_ticket_status(1, "closed")
    assert exc.value.status_code == 400


def test_search_tickets_passes_query_params() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        assert "search=refund" in str(request.url)
        assert "status=open" in str(request.url)
        return httpx.Response(200, json={"count": 0, "results": []})

    client = _client(httpx.MockTransport(handler))
    data = client.search_tickets(search="refund", status="open")
    assert data["count"] == 0


def test_parse_error_hides_html_500_body() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            500,
            text="<html><body>Internal Server Error</body></html>",
            headers={"content-type": "text/html"},
        )

    client = _client(httpx.MockTransport(handler))
    with pytest.raises(TicketToolError) as exc:
        client.get_ticket_details(1)
    assert "html" not in str(exc.value).lower()
    assert "500" in str(exc.value)
