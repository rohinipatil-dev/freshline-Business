# Migrations

SQL migrations live in `backend/src/db/migrations/` and are applied in
numeric order.

| File | Purpose |
|---|---|
| `001_init.sql` | Creates customers, addresses, orders, order_items, catalog |
| `002_catalog_import.sql` | Seeds the catalog from the Freshline product export |

## Conventions

- Numbered, immutable files: never edit an applied migration; add a new one.
- Every migration must be idempotent-safe where practical (`ON CONFLICT DO NOTHING` for seeds).
- Schema changes must be reflected in `docs/db/schema.md` and the dataclass models in `backend/src/db/models/`.

## Applying

```bash
psql "$DATABASE_URL" -f backend/src/db/migrations/001_init.sql
psql "$DATABASE_URL" -f backend/src/db/migrations/002_catalog_import.sql
```
