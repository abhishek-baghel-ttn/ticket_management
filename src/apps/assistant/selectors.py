"""Read queries for assistant conversations."""

from django.db.models import QuerySet

from apps.assistant.models import Conversation, Message
from apps.users.models import User


def conversations_for_user(user: User) -> QuerySet[Conversation]:
    """Return conversations owned by the user (newest first)."""
    return Conversation.objects.filter(created_by=user).order_by("-created_at")


def get_conversation_for_user(user: User, conversation_id: int) -> Conversation:
    """Return a conversation if the user owns it, else raise DoesNotExist."""
    return conversations_for_user(user).get(pk=conversation_id)


def messages_for_conversation(conversation: Conversation) -> QuerySet[Message]:
    """Return messages for a conversation in chronological order."""
    return Message.objects.filter(conversation=conversation).order_by("created_at")
