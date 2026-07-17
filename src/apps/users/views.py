"""User API views."""

from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView

from apps.users.serializers import EmailTokenObtainPairSerializer


class EmailTokenObtainPairView(TokenObtainPairView):
    """Issue JWT access and refresh tokens for email-based login."""

    permission_classes = [AllowAny]
    serializer_class = EmailTokenObtainPairSerializer
