"""User serializers for authentication."""

from rest_framework_simplejwt.serializers import TokenObtainPairSerializer


class EmailTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Obtain JWT tokens using email and password."""

    username_field = "email"

    def validate(self, attrs: dict[str, object]) -> dict[str, str]:
        """Map email field to the username field expected by SimpleJWT."""
        attrs["username"] = attrs.get(self.username_field)
        data = super().validate(attrs)
        data["name"] = self.user.name
        data["email"] = self.user.email
        return data
