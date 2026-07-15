"""Shared abstract models."""

from django.conf import settings
from django.db import models


class ActiveQuerySet(models.QuerySet):
    """QuerySet that excludes archived records by default."""

    def active(self) -> "ActiveQuerySet":
        return self.filter(archive_status=False)

    def archived(self) -> "ActiveQuerySet":
        return self.filter(archive_status=True)


class ActiveManager(models.Manager.from_queryset(ActiveQuerySet)):  # type: ignore[misc]
    """Default manager returning only non-archived records."""

    def get_queryset(self) -> ActiveQuerySet:
        return super().get_queryset().active()


class SystemBaseModel(models.Model):
    """Abstract base with audit fields and soft-delete support."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    archive_status = models.BooleanField(default=False)

    objects = ActiveManager()
    all_objects = models.Manager()  # noqa: DJ012

    class Meta:
        abstract = True
