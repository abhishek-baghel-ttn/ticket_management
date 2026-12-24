"""Errors surfaced to MCP tool callers."""


class TicketToolError(Exception):
    """DRF rejected or could not complete a ticket operation."""

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        self.status_code = status_code
        super().__init__(message)
