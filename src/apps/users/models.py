"""User models."""

from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models

from apps.core.models import SystemBaseModel


class UserManager(BaseUserManager):
    """Manager for email-based user creation."""

    def create_user(
        self,
        email: str,
        name: str,
        password: str | None = None,
        **extra_fields: object,
    ) -> "User":
        """Create and return a regular user."""
        if not email:
            raise ValueError("Users must have an email address.")
        if not name:
            raise ValueError("Users must have a name.")

        email = self.normalize_email(email)
        user = self.model(email=email, name=name, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        name: str,
        password: str | None = None,
        **extra_fields: object,
    ) -> "User":
        """Create and return a superuser."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("role", User.Role.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email, name, password, **extra_fields)


class User(AbstractUser, SystemBaseModel):
    """Custom user with email login and role-based access."""

    class Role(models.TextChoices):
        REQUESTOR = "requestor", "Requestor"
        AGENT = "agent", "Agent"
        ADMIN = "admin", "Admin"

    username = None  # type: ignore[assignment]
    name = models.CharField(max_length=255)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["name"]

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    @property
    def is_requestor(self) -> bool:
        return self.role == self.Role.REQUESTOR

    @property
    def is_agent(self) -> bool:
        return self.role == self.Role.AGENT

    @property
    def is_admin(self) -> bool:
        return self.role == self.Role.ADMIN
