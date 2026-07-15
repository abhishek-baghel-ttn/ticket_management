"""URL routes for users API."""

from django.urls import URLPattern, path
from rest_framework_simplejwt.views import TokenRefreshView

from apps.users.views import EmailTokenObtainPairView

urlpatterns: list[URLPattern] = [
    path("token/", EmailTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
]
