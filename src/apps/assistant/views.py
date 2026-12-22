"""Thin HTTP layer for the support assistant."""

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assistant.models import Conversation
from apps.assistant.selectors import conversations_for_user, get_conversation_for_user
from apps.assistant.serializers import (
    ConversationCreateSerializer,
    ConversationDetailSerializer,
    ConversationListSerializer,
)
from apps.assistant.services import conversation_create


class AssistantStatusView(APIView):
    """Health-style endpoint for the assistant slice (auth required)."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Confirm the assistant API is reachable for the current user."""
        return Response(
            {
                "success": True,
                "data": {
                    "status": "ready",
                    "user_email": request.user.email,
                },
            }
        )


class ConversationViewSet(viewsets.ViewSet):
    """List and create conversation threads (chat logic arrives in later phases)."""

    permission_classes = [IsAuthenticated]

    def list(self, request: Request) -> Response:
        """Return the user's conversations."""
        queryset = conversations_for_user(request.user)
        serializer = ConversationListSerializer(queryset, many=True)
        return Response({"success": True, "data": serializer.data})

    def create(self, request: Request) -> Response:
        """Start a new empty conversation."""
        serializer = ConversationCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        title = serializer.validated_data.get("title", "")
        conversation = conversation_create(request.user, title=title)
        return Response(
            {
                "success": True,
                "data": ConversationDetailSerializer(conversation).data,
            },
            status=status.HTTP_201_CREATED,
        )

    def retrieve(self, request: Request, pk: str | None = None) -> Response:
        """Return one conversation with messages."""
        try:
            conversation = get_conversation_for_user(request.user, int(pk))
        except (Conversation.DoesNotExist, TypeError, ValueError):
            return Response(
                {"success": False, "errors": {"detail": "Not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        return Response(
            {
                "success": True,
                "data": ConversationDetailSerializer(conversation).data,
            }
        )
