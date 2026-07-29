"""Simple SQL migration runner.

Applies numbered .sql files from src/db/migrations/ in order, tracking
applied migrations in a schema_migrations table.

Usage:
    python -m src.db.migrate
"""

from pathlib import Path

from src.db.db_connection import close_pool, get_connection
from src.utils.logger import get_logger

logger = get_logger(__name__)

MIGRATIONS_DIR = Path(__file__).parent / "migrations"


def run_migrations() -> list[str]:
    """Apply all pending migrations. Returns the list of applied filenames."""
    applied: list[str] = []
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                filename VARCHAR(255) PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
            """
        )
        done = {
            row[0]
            for row in conn.execute("SELECT filename FROM schema_migrations").fetchall()
        }

        for sql_file in sorted(MIGRATIONS_DIR.glob("*.sql")):
            if sql_file.name in done:
                logger.info("skip %s (already applied)", sql_file.name)
                continue
            logger.info("applying %s", sql_file.name)
            conn.execute(sql_file.read_text(encoding="utf-8"))
            conn.execute(
                "INSERT INTO schema_migrations (filename) VALUES (%s)",
                (sql_file.name,),
            )
            applied.append(sql_file.name)

    return applied


if __name__ == "__main__":
    try:
        names = run_migrations()
        print(f"Applied {len(names)} migration(s): {names or 'none pending'}")
    finally:
        close_pool()
