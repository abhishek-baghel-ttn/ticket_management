"""Django admin for assistant models."""

from django.contrib import admin

from apps.assistant.models import Conversation, Message


class MessageInline(admin.TabularInline):
    """Show messages on the conversation change page."""

    model = Message
    extra = 0
    readonly_fields = ("role", "content", "created_at")


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    """Browse assistant threads."""

    list_display = ("id", "title", "created_by", "created_at", "updated_at")
    list_filter = ("archive_status",)
    search_fields = ("title", "summary", "created_by__email")
    inlines = [MessageInline]
