"""Root URL configuration."""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)

from config.views import (
    DashboardView,
    LoginView,
    TicketCreateView,
    TicketDetailView,
    TicketEditView,
    home_redirect,
)

urlpatterns = [
    path("", home_redirect, name="home"),
    path("login/", LoginView.as_view(), name="login"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("tickets/create/", TicketCreateView.as_view(), name="ticket-create"),
    path(
        "tickets/<int:ticket_id>/",
        TicketDetailView.as_view(),
        name="ticket-detail",
    ),
    path(
        "tickets/<int:ticket_id>/edit/",
        TicketEditView.as_view(),
        name="ticket-edit",
    ),
    path("admin/", admin.site.urls),
    path("api/v1/auth/", include("apps.users.urls")),
    path("api/v1/", include("apps.tickets.urls")),
    path("api/v1/", include("apps.assistant.urls")),
    # OpenAPI schema
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path(
        "api/docs/",
        SpectacularSwaggerView.as_view(url_name="schema"),
        name="swagger-ui",
    ),
    path(
        "api/redoc/",
        SpectacularRedocView.as_view(url_name="schema"),
        name="redoc",
    ),
]
