"""DRF permission classes for ticket and comment APIs."""

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.tickets.models import Comment, Ticket
from apps.users.permissions import (
    user_can_archive_comment,
    user_can_archive_ticket,
    user_can_change_status,
    user_can_comment_on_ticket,
    user_can_reassign_ticket,
    user_can_update_comment,
    user_can_update_ticket,
    user_can_view_ticket,
)


class TicketPermission(BasePermission):
    """Object-level permissions for ticket endpoints."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Allow authenticated users; create is open to all roles."""
        if not request.user or not request.user.is_authenticated:
            return False
        if view.action == "assign":
            return user_can_reassign_ticket(request.user)
        if view.action == "export":
            return True
        return True

    def has_object_permission(
        self,
        request: Request,
        view: APIView,
        obj: Ticket,
    ) -> bool:
        """Check role-based access for a specific ticket."""
        user = request.user
        action = view.action

        if action in ("retrieve", "list"):
            return user_can_view_ticket(user, obj)
        if action == "create":
            return True
        if action in ("update", "partial_update"):
            return user_can_update_ticket(user, obj)
        if action == "destroy":
            return user_can_archive_ticket(user, obj)
        if action == "transition":
            return user_can_change_status(user, obj)
        if action == "assign":
            return user_can_reassign_ticket(user)
        return False


class CommentPermission(BasePermission):
    """Object-level permissions for nested comment endpoints."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        """Require authentication for all comment actions."""
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(
        self,
        request: Request,
        view: APIView,
        obj: Comment,
    ) -> bool:
        """Check role-based access for a specific comment."""
        user = request.user
        action = view.action

        if action in ("retrieve", "list"):
            return user_can_view_ticket(user, obj.ticket)
        if action == "create":
            return user_can_comment_on_ticket(user, obj.ticket)
        if action in ("update", "partial_update"):
            return user_can_update_comment(user, obj)
        if action == "destroy":
            return user_can_archive_comment(user, obj)
        return False
