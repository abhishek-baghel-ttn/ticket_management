"""Assistant API routes."""

from django.urls import URLPattern, path

from apps.assistant.views import AssistantStatusView, ConversationViewSet

conversation_list = ConversationViewSet.as_view({"get": "list", "post": "create"})
conversation_detail = ConversationViewSet.as_view({"get": "retrieve"})

urlpatterns: list[URLPattern] = [
    path("assistant/status/", AssistantStatusView.as_view(), name="assistant-status"),
    path(
        "assistant/conversations/",
        conversation_list,
        name="assistant-conversations-list",
    ),
    path(
        "assistant/conversations/<int:pk>/",
        conversation_detail,
        name="assistant-conversations-detail",
    ),
]
