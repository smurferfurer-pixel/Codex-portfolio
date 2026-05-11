# Database migrations

This project now uses Alembic for schema lifecycle management.

## Initialize local database schema

```bash
alembic upgrade head
```

## Create a new migration

```bash
alembic revision -m "describe change"
```

Then fill in `upgrade()` / `downgrade()` in the generated file under `alembic/versions/`.
