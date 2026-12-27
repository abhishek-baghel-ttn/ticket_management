"""Seed development users from fixture data."""

from typing import Any

from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandParser

from apps.users.models import User
from apps.users.seed_data import DEFAULT_SEED_PASSWORD, SEED_USERS


class Command(BaseCommand):
    """Load seeded users via fixture or idempotent create/update."""

    help = "Seed development users (requestors, agent, admin) for local demos."

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--password",
            default=DEFAULT_SEED_PASSWORD,
            help="Password applied when creating or updating seeded users.",
        )

    def handle(self, *args: Any, **options: Any) -> None:
        password = options["password"]

        if User.objects.count() == 0:
            try:
                call_command("loaddata", "users", verbosity=0)
                self.stdout.write(
                    self.style.SUCCESS("Loaded users from fixtures/users.json")
                )
                self._print_seeded_users()
                return
            except Exception:
                self.stdout.write("Fixture load failed; falling back to create/update.")

        for user_data in SEED_USERS:
            user, created = User.objects.update_or_create(
                email=user_data["email"],
                defaults={
                    "name": user_data["name"],
                    "role": user_data["role"],
                    "is_staff": user_data["is_staff"],
                    "is_active": True,
                    "archive_status": False,
                },
            )
            user.set_password(password)
            user.save(update_fields=["password"])

            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} {user.email} ({user.role})")

        self.stdout.write(self.style.SUCCESS("Seed users ready."))
        self._print_seeded_users()

    def _print_seeded_users(self) -> None:
        emails = ", ".join(user["email"] for user in SEED_USERS)
        self.stdout.write(f"Seeded accounts: {emails}")
