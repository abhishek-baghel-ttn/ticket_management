"""Django admin for tickets."""

from django.contrib import admin

from apps.tickets.models import Comment, Ticket


class CommentInline(admin.TabularInline):
    """Inline comments on ticket admin."""

    model = Comment
    extra = 0
    readonly_fields = ("created_at", "created_by", "updated_by")


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    """Admin configuration for tickets."""

    list_display = (
        "title",
        "status",
        "priority",
        "assigned_to",
        "created_by",
        "archive_status",
        "created_at",
    )
    list_filter = ("status", "priority", "archive_status")
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")
    inlines = [CommentInline]

    def get_queryset(self, request):
        return Ticket.all_objects.all()


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    """Admin configuration for comments."""

    list_display = ("ticket", "message", "created_by", "created_at", "archive_status")
    list_filter = ("archive_status",)
    search_fields = ("message",)
    readonly_fields = ("created_at", "updated_at", "created_by", "updated_by")

    def get_queryset(self, request):
        return Comment.all_objects.all()
