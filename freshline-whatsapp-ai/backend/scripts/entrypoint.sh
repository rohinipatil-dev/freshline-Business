#!/bin/sh
# Run DB migrations, seed catalog if empty, then start the API.
set -e
python -m src.db.migrate

# First boot: import the bundled Excel catalog when the table is empty.
python - <<'PY'
import os, glob
from src.db.db_connection import get_connection, close_pool
try:
    with get_connection() as conn:
        count = conn.execute("SELECT count(*) FROM catalog").fetchone()[0]
    if count == 0:
        files = sorted(glob.glob("data/*.xlsx"))
        if files:
            from src.db.import_catalog import import_catalog
            stats = import_catalog(files[0])
            print(f"Seeded catalog: {stats['imported']} SKUs from {files[0]}")
        else:
            print("Catalog empty and no data/*.xlsx found - skipping seed")
    else:
        print(f"Catalog already has {count} products - skipping seed")
finally:
    close_pool()
PY

exec uvicorn src.main:app --host 0.0.0.0 --port 8000
