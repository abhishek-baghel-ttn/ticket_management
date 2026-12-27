"""Thin HTTP layer for the support assistant."""

import logging

from rest_framework import status, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.assistant.exceptions import (
    AssistantError,
    KnowledgeBaseNotIndexedError,
    LlmConfigurationError,
    LlmGenerationError,
    RetrievalError,
)
from apps.assistant.models import Conversation
from apps.assistant.selectors import conversations_for_user, get_conversation_for_user
from apps.assistant.serializers import (
    ChatRequestSerializer,
    ConversationCreateSerializer,
    ConversationDetailSerializer,
    ConversationListSerializer,
    MessageSerializer,
)
from apps.assistant.services import chat_turn, conversation_create

logger = logging.getLogger(__name__)


def _access_token_from_request(request: Request) -> str:
    auth = request.META.get("HTTP_AUTHORIZATION", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    return ""


def _assistant_error_response(
    exc: AssistantError,
    *,
    status_code: int,
) -> Response:
    """Log internal cause; return a safe message for API clients."""
    logger.error(
        "Assistant request failed [%s]: %s",
        exc.__class__.__name__,
        exc.internal_message,
    )
    return Response(
        {"success": False, "errors": {"detail": exc.user_message}},
        status=status_code,
    )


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
                    "user_name": request.user.name,
                },
            }
        )


class AssistantChatView(APIView):
    """POST a message; receive a grounded RAG reply (Phase 2)."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request) -> Response:
        """Run one chat turn for the authenticated user."""
        serializer = ChatRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.validated_data.get("message", "")
        conversation_id = serializer.validated_data.get("conversation_id")
        confirm_pending = serializer.validated_data.get("confirm_pending", False)
        cancel_pending = serializer.validated_data.get("cancel_pending", False)
        access_token = _access_token_from_request(request)

        try:
            result = chat_turn(
                request.user,
                message=message,
                conversation_id=conversation_id,
                access_token=access_token,
                confirm_pending=confirm_pending,
                cancel_pending=cancel_pending,
            )
        except Conversation.DoesNotExist:
            return Response(
                {"success": False, "errors": {"conversation_id": "Not found."}},
                status=status.HTTP_404_NOT_FOUND,
            )
        except (KnowledgeBaseNotIndexedError, RetrievalError) as exc:
            return _assistant_error_response(
                exc, status_code=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except LlmConfigurationError as exc:
            return _assistant_error_response(
                exc, status_code=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        except LlmGenerationError as exc:
            return _assistant_error_response(
                exc, status_code=status.HTTP_502_BAD_GATEWAY
            )
        except AssistantError as exc:
            return _assistant_error_response(
                exc, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {
                "success": True,
                "data": {
                    "conversation_id": result.conversation.pk,
                    "user_message": MessageSerializer(result.user_message).data,
                    "assistant_message": MessageSerializer(
                        result.assistant_message
                    ).data,
                    "sources": [source.to_dict() for source in result.sources],
                    "grounded_in_knowledge_base": result.grounded_in_knowledge_base,
                    "requires_confirmation": result.requires_confirmation,
                    "confirmation_prompt": result.confirmation_prompt,
                    "pending_action": result.pending_action,
                },
            },
            status=status.HTTP_200_OK,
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
