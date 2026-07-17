"""URL routes for tickets API."""

from django.urls import URLPattern, include, path
from rest_framework.routers import DefaultRouter

from apps.tickets.views import CommentViewSet, TicketViewSet

router = DefaultRouter()
router.register("tickets", TicketViewSet, basename="ticket")

comment_list = CommentViewSet.as_view({"get": "list", "post": "create"})
comment_detail = CommentViewSet.as_view(
    {
        "get": "retrieve",
        "put": "update",
        "patch": "partial_update",
        "delete": "destroy",
    }
)

urlpatterns: list[URLPattern] = [
    path(
        "tickets/<int:ticket_pk>/comments/",
        comment_list,
        name="ticket-comments-list",
    ),
    path(
        "tickets/<int:ticket_pk>/comments/<int:pk>/",
        comment_detail,
        name="ticket-comments-detail",
    ),
    path("", include(router.urls)),
]
