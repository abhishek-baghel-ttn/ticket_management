"""Template views for the server-rendered frontend."""

import json

from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views.generic import TemplateView

from apps.users.models import User


class LoginView(TemplateView):
    """Render the login page."""

    template_name = "pages/login.html"


class DashboardView(TemplateView):
    """Render the ticket list dashboard."""

    template_name = "pages/dashboard.html"


class TicketCreateView(TemplateView):
    """Render the ticket creation form."""

    template_name = "pages/ticket_form.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        context = super().get_context_data(**kwargs)
        context["is_edit"] = False
        context["breadcrumbs"] = [
            {"label": "Dashboard", "url": "/dashboard/"},
            {"label": "Create Ticket"},
        ]
        return context


class TicketEditView(TemplateView):
    """Render the ticket edit form."""

    template_name = "pages/ticket_form.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        context = super().get_context_data(**kwargs)
        ticket_id = self.kwargs["ticket_id"]
        context["is_edit"] = True
        context["ticket_id"] = ticket_id
        context["breadcrumbs"] = [
            {"label": "Dashboard", "url": "/dashboard/"},
            {"label": f"Ticket #{ticket_id}", "url": f"/tickets/{ticket_id}/"},
            {"label": "Edit"},
        ]
        return context


class TicketDetailView(TemplateView):
    """Render the ticket detail page."""

    template_name = "pages/ticket_detail.html"

    def get_context_data(self, **kwargs: object) -> dict[str, object]:
        context = super().get_context_data(**kwargs)
        ticket_id = self.kwargs["ticket_id"]
        agents = User.objects.filter(
            role__in=[User.Role.AGENT, User.Role.ADMIN],
            is_active=True,
        ).values("id", "name", "email")
        context["ticket_id"] = ticket_id
        context["agents_json"] = json.dumps(list(agents))
        context["breadcrumbs"] = [
            {"label": "Dashboard", "url": "/dashboard/"},
            {"label": f"Ticket #{ticket_id}"},
        ]
        return context


def home_redirect(request: HttpRequest) -> HttpResponse:
    """Redirect root URL to dashboard."""
    return redirect("dashboard")
