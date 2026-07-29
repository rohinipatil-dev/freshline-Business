"""Azure Postgres connection management (psycopg 3 + connection pool)."""

from contextlib import contextmanager

from psycopg_pool import ConnectionPool

from src.config.settings import get_settings

_pool: ConnectionPool | None = None


def get_pool() -> ConnectionPool:
    """Return the process-wide connection pool, creating it on first use."""
    global _pool
    if _pool is None:
        settings = get_settings()
        if not settings.database_url:
            raise RuntimeError("DATABASE_URL is not set")
        _pool = ConnectionPool(
            conninfo=settings.database_url,
            min_size=1,
            max_size=10,
            open=True,
        )
    return _pool


@contextmanager
def get_connection():
    """Yield a pooled connection; commits on success, rolls back on error.

    Usage:
        with get_connection() as conn:
            rows = conn.execute("SELECT * FROM catalog").fetchall()
    """
    pool = get_pool()
    with pool.connection() as conn:
        yield conn


def close_pool() -> None:
    """Close the pool (call on application shutdown)."""
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
