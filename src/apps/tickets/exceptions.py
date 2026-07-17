"""Ticket domain exceptions."""


class InvalidTransitionError(Exception):
    """Raised when a ticket status transition is not allowed."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class AssigneeNotAllowedError(Exception):
    """Raised when the assignee is not an agent or admin."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)


class ReassignNotAllowedError(Exception):
    """Raised when a non-admin attempts to reassign a ticket."""

    def __init__(self, message: str) -> None:
        self.message = message
        super().__init__(message)
