# Database setup notes

## M2 migrations

```bash
python manage.py migrate
python manage.py seed_users
```

## Seed users

See [README.md](../README.md#seeded-users) for default accounts.

## Local reset

If migrating against a dirty database from pre-M2 experiments:

```bash
# Docker
docker compose down -v
docker compose up -d

# Then
python manage.py migrate
python manage.py seed_users
```
