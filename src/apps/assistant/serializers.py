"""Serializers for assistant API."""

from rest_framework import serializers

from apps.assistant.models import Conversation, Message


class MessageSerializer(serializers.ModelSerializer):
    """Serialize a single chat message."""

    class Meta:
        model = Message
        fields = ("id", "role", "content", "created_at")
        read_only_fields = fields


class ConversationListSerializer(serializers.ModelSerializer):
    """Summary for conversation list endpoints."""

    class Meta:
        model = Conversation
        fields = ("id", "title", "summary", "created_at", "updated_at")
        read_only_fields = fields


class ConversationDetailSerializer(serializers.ModelSerializer):
    """Conversation with message history."""

    messages = MessageSerializer(many=True, read_only=True)

    class Meta:
        model = Conversation
        fields = ("id", "title", "summary", "created_at", "updated_at", "messages")
        read_only_fields = fields


class ConversationCreateSerializer(serializers.Serializer):
    """Optional title when starting a thread."""

    title = serializers.CharField(max_length=255, required=False, allow_blank=True)


class ChatRequestSerializer(serializers.Serializer):
    """User message for a grounded assistant reply."""

    message = serializers.CharField(max_length=8000)
    conversation_id = serializers.IntegerField(required=False, allow_null=True)
