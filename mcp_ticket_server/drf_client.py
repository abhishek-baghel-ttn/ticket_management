"""HTTP client for ticket endpoints — authorization via injected Bearer token."""

from typing import Any
from urllib.parse import urlencode

import httpx

from mcp_ticket_server.errors import TicketToolError


class DrfTicketClient:
    """
    Thin wrapper over /api/v1/tickets/* using the authenticated user's JWT.

    No user_id parameters: the token defines the acting user (ADR-022).
    """

    def __init__(
        self,
        api_base_url: str,
        access_token: str,
        *,
        timeout: float = 30.0,
        http_client: httpx.Client | None = None,
    ) -> None:
        self._base = api_base_url.rstrip("/")
        self._token = access_token
        self._owns_client = http_client is None
        self._client = http_client or httpx.Client(timeout=timeout)

    def close(self) -> None:
        """Close the underlying HTTP client when owned."""
        if self._owns_client:
            self._client.close()

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }

    def _parse_error(self, response: httpx.Response) -> str:
        if response.status_code >= 500:
            return f"Ticket service error (HTTP {response.status_code})."
        try:
            body = response.json()
        except ValueError:
            return f"Ticket request failed (HTTP {response.status_code})."
        if isinstance(body, dict):
            if body.get("success") is False and isinstance(body.get("errors"), dict):
                errors = body["errors"]
                for key in ("detail", "status", "non_field_errors"):
                    if key in errors:
                        val = errors[key]
                        if isinstance(val, list) and val:
                            return str(val[0])
                        return str(val)
                first = next(iter(errors.values()), None)
                if isinstance(first, list) and first:
                    return str(first[0])
                if first is not None:
                    return str(first)
            if "detail" in body:
                detail = body["detail"]
                if isinstance(detail, list) and detail:
                    return str(detail[0])
                return str(detail)
        return f"HTTP {response.status_code}"

    def _request(
        self,
        method: str,
        path: str,
        *,
        json: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self._base}{path}"
        response = self._client.request(method, url, headers=self._headers(), json=json)
        if response.status_code >= 400:
            raise TicketToolError(
                self._parse_error(response),
                status_code=response.status_code,
            )
        if response.status_code == 204:
            return {}
        if not response.content:
            return {}
        return response.json()

    def get_ticket_details(self, ticket_id: int) -> dict[str, Any]:
        """Fetch one ticket the current user may view."""
        data = self._request("GET", f"/tickets/{ticket_id}/")
        if not isinstance(data, dict):
            msg = "Unexpected response shape from ticket API."
            raise TicketToolError(msg)
        return data

    def search_tickets(
        self,
        *,
        search: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        page: int = 1,
    ) -> dict[str, Any]:
        """List tickets visible to the current user (paginated)."""
        query_params: dict[str, str | int] = {"page": page}
        if search:
            query_params["search"] = search
        if status:
            query_params["status"] = status
        if priority:
            query_params["priority"] = priority
        data = self._request("GET", f"/tickets/?{urlencode(query_params)}")
        if not isinstance(data, dict):
            msg = "Unexpected response shape from ticket list API."
            raise TicketToolError(msg)
        return data

    def create_ticket(
        self,
        *,
        title: str,
        description: str,
        priority: str = "medium",
    ) -> dict[str, Any]:
        """Create a ticket as the current user."""
        payload = {
            "title": title,
            "description": description,
            "priority": priority,
        }
        data = self._request("POST", "/tickets/", json=payload)
        if not isinstance(data, dict):
            msg = "Unexpected response shape from ticket create API."
            raise TicketToolError(msg)
        return data

    def add_ticket_comment(self, ticket_id: int, message: str) -> dict[str, Any]:
        """Add a comment on a ticket the user may access."""
        payload = {"message": message}
        data = self._request(
            "POST",
            f"/tickets/{ticket_id}/comments/",
            json=payload,
        )
        if not isinstance(data, dict):
            msg = "Unexpected response shape from comment API."
            raise TicketToolError(msg)
        return data

    def update_ticket_status(self, ticket_id: int, status: str) -> dict[str, Any]:
        """Transition ticket status via the lifecycle rules."""
        payload = {"status": status}
        data = self._request(
            "POST",
            f"/tickets/{ticket_id}/transition/",
            json=payload,
        )
        if not isinstance(data, dict):
            msg = "Unexpected response shape from transition API."
            raise TicketToolError(msg)
        return data
