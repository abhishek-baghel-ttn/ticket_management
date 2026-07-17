"""Ticket API serializers."""

from rest_framework import serializers

from apps.tickets.models import Comment, Ticket
from apps.users.models import User


class UserSummarySerializer(serializers.ModelSerializer):
    """Minimal user representation for nested ticket/comment responses."""

    class Meta:
        model = User
        fields = ("id", "name", "email")
        read_only_fields = fields


class TicketReadSerializer(serializers.ModelSerializer):
    """Read serializer for ticket responses."""

    assigned_to = UserSummarySerializer(read_only=True)
    created_by = UserSummarySerializer(read_only=True)
    comment_count = serializers.SerializerMethodField()

    class Meta:
        model = Ticket
        fields = (
            "id",
            "title",
            "description",
            "priority",
            "status",
            "assigned_to",
            "created_by",
            "created_at",
            "updated_at",
            "comment_count",
        )
        read_only_fields = fields

    def get_comment_count(self, obj: Ticket) -> int:
        """Return comment count from annotation or related manager."""
        if hasattr(obj, "comment_count"):
            return obj.comment_count
        return obj.comments.count()


class TicketWriteSerializer(serializers.ModelSerializer):
    """Write serializer for ticket create and update."""

    class Meta:
        model = Ticket
        fields = ("title", "description", "priority")
        extra_kwargs = {
            "title": {"required": True},
            "description": {"required": False},
            "priority": {"required": False},
        }


class TicketTransitionSerializer(serializers.Serializer):
    """Serializer for ticket status transitions."""

    status = serializers.ChoiceField(choices=Ticket.Status.choices)


class TicketAssignSerializer(serializers.Serializer):
    """Serializer for ticket assignment."""

    assigned_to = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.ADMIN]
        ),
        allow_null=True,
        required=True,
    )


class CommentSerializer(serializers.ModelSerializer):
    """Read/write serializer for ticket comments."""

    created_by = UserSummarySerializer(read_only=True)
    ticket = serializers.PrimaryKeyRelatedField(read_only=True)

    class Meta:
        model = Comment
        fields = (
            "id",
            "ticket",
            "message",
            "created_by",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "ticket", "created_by", "created_at", "updated_at")
        extra_kwargs = {
            "message": {"required": True, "allow_blank": False},
        }
