"""Ticket API views."""

import csv
from io import StringIO

from django.db.models import Count
from django.http import HttpResponse
from rest_framework import mixins, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError
from rest_framework.request import Request
from rest_framework.response import Response

from apps.tickets.api_permissions import CommentPermission, TicketPermission
from apps.tickets.exceptions import (
    AssigneeNotAllowedError,
    InvalidTransitionError,
    ReassignNotAllowedError,
)
from apps.tickets.filters import TicketFilter
from apps.tickets.models import Comment, Ticket
from apps.tickets.selectors import (
    comments_for_ticket,
    get_ticket_for_user,
    tickets_for_export,
    tickets_visible_to_user,
)
from apps.tickets.serializers import (
    CommentSerializer,
    TicketAssignSerializer,
    TicketReadSerializer,
    TicketTransitionSerializer,
    TicketWriteSerializer,
)
from apps.tickets.services import (
    comment_archive,
    comment_create,
    comment_update,
    ticket_archive,
    ticket_assign,
    ticket_create,
    ticket_transition,
    ticket_update,
)
from apps.users.permissions import user_can_comment_on_ticket

CSV_EXPORT_HEADERS = [
    "Title",
    "Description",
    "Priority",
    "Status",
    "Assigned to",
    "Created at",
    "Updated at",
]


def _to_sentence_case(value: str) -> str:
    """Convert snake_case strings to sentence case."""
    words = value.replace("_", " ").split()
    if not words:
        return value
    return words[0].capitalize() + "".join(f" {word.lower()}" for word in words[1:])


class TicketViewSet(viewsets.ModelViewSet):
    """CRUD and custom actions for support tickets."""

    permission_classes = [TicketPermission]
    filterset_class = TicketFilter
    search_fields = ("title", "description")

    def get_queryset(self):
        """Return tickets visible to the authenticated user."""
        return (
            tickets_visible_to_user(self.request.user)
            .annotate(comment_count=Count("comments"))
            .order_by("-created_at")
        )

    def get_serializer_class(self):
        """Return serializer for the current action."""
        if self.action in ("create", "update", "partial_update"):
            return TicketWriteSerializer
        if self.action == "transition":
            return TicketTransitionSerializer
        if self.action == "assign":
            return TicketAssignSerializer
        return TicketReadSerializer

    def get_object(self) -> Ticket:
        """Return ticket or 404 when not visible to the user."""
        try:
            return self.get_queryset().get(pk=int(self.kwargs["pk"]))
        except Ticket.DoesNotExist as exc:
            raise NotFound() from exc

    def create(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Create a ticket via the service layer."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        ticket = ticket_create(request.user, **serializer.validated_data)
        return Response(
            TicketReadSerializer(ticket).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Full update of editable ticket fields."""
        return self._update_ticket(request, partial=False)

    def partial_update(
        self,
        request: Request,
        *args: object,
        **kwargs: object,
    ) -> Response:
        """Partial update of editable ticket fields."""
        return self._update_ticket(request, partial=True)

    def _update_ticket(self, request: Request, *, partial: bool) -> Response:
        ticket = self.get_object()
        self.check_object_permissions(request, ticket)
        serializer = self.get_serializer(ticket, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        updated = ticket_update(request.user, ticket, **serializer.validated_data)
        return Response(TicketReadSerializer(updated).data)

    def destroy(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Soft-delete a ticket."""
        ticket = self.get_object()
        self.check_object_permissions(request, ticket)
        ticket_archive(request.user, ticket)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["post"], url_path="transition")
    def transition(self, request: Request, pk: str | None = None) -> Response:
        """Move a ticket to a new status."""
        ticket = self.get_object()
        self.check_object_permissions(request, ticket)
        serializer = TicketTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            updated = ticket_transition(
                request.user,
                ticket,
                serializer.validated_data["status"],
            )
        except InvalidTransitionError as exc:
            raise ValidationError({"status": [exc.message]}) from exc
        return Response(TicketReadSerializer(updated).data)

    @action(detail=True, methods=["post"], url_path="assign")
    def assign(self, request: Request, pk: str | None = None) -> Response:
        """Assign or unassign a ticket."""
        ticket = self.get_object()
        serializer = TicketAssignSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        assignee = serializer.validated_data["assigned_to"]
        assignee_id = assignee.pk if assignee is not None else None
        try:
            updated = ticket_assign(request.user, ticket, assignee_id)
        except ReassignNotAllowedError as exc:
            raise PermissionDenied(exc.message) from exc
        except AssigneeNotAllowedError as exc:
            raise ValidationError({"assigned_to": [exc.message]}) from exc
        return Response(TicketReadSerializer(updated).data)

    @action(detail=False, methods=["get"], url_path="export")
    def export(self, request: Request) -> HttpResponse:
        """Download a CSV of tickets created by the authenticated user."""
        tickets = tickets_for_export(request.user)
        buffer = StringIO()
        writer = csv.writer(buffer)
        writer.writerow(CSV_EXPORT_HEADERS)
        for ticket in tickets:
            assignee = ticket.assigned_to.email if ticket.assigned_to else ""
            writer.writerow(
                [
                    ticket.title,
                    ticket.description,
                    _to_sentence_case(ticket.priority),
                    _to_sentence_case(ticket.status),
                    assignee,
                    ticket.created_at.isoformat(),
                    ticket.updated_at.isoformat(),
                ]
            )
        response = HttpResponse(buffer.getvalue(), content_type="text/csv")
        response["Content-Disposition"] = 'attachment; filename="tickets.csv"'
        return response


class CommentViewSet(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Nested CRUD for ticket comments."""

    permission_classes = [CommentPermission]
    serializer_class = CommentSerializer

    def get_ticket(self) -> Ticket:
        """Return the parent ticket if visible to the user."""
        try:
            return get_ticket_for_user(
                self.request.user,
                int(self.kwargs["ticket_pk"]),
            )
        except Ticket.DoesNotExist as exc:
            raise NotFound() from exc

    def get_queryset(self):
        """Return comments for the parent ticket."""
        return comments_for_ticket(self.get_ticket())

    def get_object(self) -> Comment:
        """Return a comment belonging to the parent ticket."""
        return self.get_queryset().get(pk=self.kwargs["pk"])

    def list(self, request: Request, *args: object, **kwargs: object) -> Response:
        """List comments on a ticket."""
        self.get_ticket()
        return super().list(request, *args, **kwargs)

    def create(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Create a comment on a ticket."""
        ticket = self.get_ticket()
        if not user_can_comment_on_ticket(request.user, ticket):
            raise PermissionDenied(
                "You do not have permission to comment on this ticket."
            )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = comment_create(
            request.user,
            ticket,
            serializer.validated_data["message"],
        )
        return Response(
            CommentSerializer(comment).data,
            status=status.HTTP_201_CREATED,
        )

    def update(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Update a comment message."""
        return self._update_comment(request, partial=False)

    def partial_update(
        self,
        request: Request,
        *args: object,
        **kwargs: object,
    ) -> Response:
        """Partially update a comment message."""
        return self._update_comment(request, partial=True)

    def _update_comment(self, request: Request, *, partial: bool) -> Response:
        comment = self.get_object()
        self.check_object_permissions(request, comment)
        serializer = self.get_serializer(comment, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        updated = comment_update(
            request.user,
            comment,
            serializer.validated_data["message"],
        )
        return Response(CommentSerializer(updated).data)

    def destroy(self, request: Request, *args: object, **kwargs: object) -> Response:
        """Soft-delete a comment."""
        comment = self.get_object()
        self.check_object_permissions(request, comment)
        comment_archive(request.user, comment)
        return Response(status=status.HTTP_204_NO_CONTENT)
