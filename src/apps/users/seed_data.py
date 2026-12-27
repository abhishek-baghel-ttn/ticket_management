"""Seed user definitions for local development."""

from typing import TypedDict

from apps.users.models import User

DEFAULT_SEED_PASSWORD = "changeme123"


class SeedUserData(TypedDict):
    """Shape of a seeded user record."""

    email: str
    name: str
    role: str
    is_staff: bool


SEED_USERS: list[SeedUserData] = [
    {
        "email": "requestor@example.com",
        "name": "Abhishek",
        "role": User.Role.REQUESTOR,
        "is_staff": False,
    },
    {
        "email": "priya.sharma@example.com",
        "name": "Priya Sharma",
        "role": User.Role.REQUESTOR,
        "is_staff": False,
    },
    {
        "email": "james.lee@example.com",
        "name": "James Lee",
        "role": User.Role.REQUESTOR,
        "is_staff": False,
    },
    {
        "email": "agent@example.com",
        "name": "Marcus Johnson",
        "role": User.Role.AGENT,
        "is_staff": False,
    },
    {
        "email": "admin@example.com",
        "name": "Sarah Mitchell",
        "role": User.Role.ADMIN,
        "is_staff": True,
    },
]
