"""Assistant write operations."""

from django.db import transaction

from apps.assistant.models import Conversation, Message
from apps.users.models import User


@transaction.atomic
def conversation_create(user: User, *, title: str = "") -> Conversation:
    """Start a new conversation for the user."""
    return Conversation.objects.create(
        title=title,
        created_by=user,
        updated_by=user,
    )


@transaction.atomic
def message_create(
    user: User,
    conversation: Conversation,
    *,
    role: str,
    content: str,
) -> Message:
    """Append a message to a conversation and touch conversation audit fields."""
    message = Message.objects.create(
        conversation=conversation,
        role=role,
        content=content,
    )
    conversation.updated_by = user
    conversation.save(update_fields=["updated_by", "updated_at"])
    return message
