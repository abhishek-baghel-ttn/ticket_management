"""Conversation memory models — separate from RAG chunks and ticket records."""

from django.db import models

from apps.core.models import SystemBaseModel


class Conversation(SystemBaseModel):
    """A chat thread between one user and the support assistant."""

    title = models.CharField(max_length=255, blank=True, default="")
    summary = models.TextField(
        blank=True,
        default="",
        help_text="Compressed older turns when the thread exceeds token budget.",
    )
    summary_through_message_id = models.PositiveIntegerField(
        default=0,
        help_text="Messages with id <= this value are folded into summary.",
    )
    pending_action = models.JSONField(
        null=True,
        blank=True,
        default=None,
        help_text="Write tool awaiting user confirmation (Phase 5).",
    )

    class Meta:
        ordering = ("-created_at",)
        indexes = [
            models.Index(fields=["created_by", "-created_at"]),
        ]

    def __str__(self) -> str:
        label = self.title or f"Conversation {self.pk}"
        return label


class Message(models.Model):
    """One turn in a conversation (not soft-deleted; history is append-only)."""

    class Role(models.TextChoices):
        USER = "user", "User"
        ASSISTANT = "assistant", "Assistant"
        SYSTEM = "system", "System"
        TOOL = "tool", "Tool"

    conversation = models.ForeignKey(
        Conversation,
        on_delete=models.CASCADE,
        related_name="messages",
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("created_at", "id")
        indexes = [
            models.Index(fields=["conversation", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"{self.role} @ {self.created_at:%Y-%m-%d %H:%M}"
