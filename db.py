"""
db.py - Pooled PostgreSQL helper using psycopg2 ThreadedConnectionPool.
Reuses warm SSL connections to Neon so pages load in <1s instead of 10s+,
and automatically recovers if Neon auto-suspends an idle connection.
"""

import threading
import psycopg2
from psycopg2 import pool
from psycopg2.extensions import connection
from psycopg2.extras import RealDictCursor
from config import Config
from typing import Any, Callable, Mapping, Sequence

_pool = None
_cache_clearers: list[Callable[[], None]] = []


def register_cache_clear(fn: Callable[[], None]) -> None:
    """Register a callback to clear in-memory caches after DB writes."""
    if fn not in _cache_clearers:
        _cache_clearers.append(fn)


def clear_caches() -> None:
    """Invoke all registered cache-clear callbacks."""
    for fn in _cache_clearers:
        fn()


def warmup_pool_async() -> None:
    """Warm up the PostgreSQL connection pool in the background."""
    def _warm() -> None:
        try:
            _get_pool()
        except Exception:
            pass
    threading.Thread(target=_warm, daemon=True).start()


def _get_pool():
    global _pool
    if _pool is None:
        if not Config.DATABASE_URL:
            raise RuntimeError("DATABASE_URL environment variable is not set.")
        _pool = pool.ThreadedConnectionPool(
            minconn=1,
            maxconn=4,
            dsn=Config.DATABASE_URL,
            connect_timeout=10,
            keepalives=1,
            keepalives_idle=30,
            keepalives_interval=10,
            keepalives_count=5,
        )
    return _pool


def get_connection():
    """Borrow a warm connection from the pool."""
    return _get_pool().getconn()


def release_connection(conn: connection | None, broken: bool = False) -> None:
    """Return a connection to the pool (or close it if broken)."""
    if conn is not None:
        _get_pool().putconn(conn, close=broken)


def _run_select(
    query: str,
    params: Sequence[Any] | Mapping[str, Any] | None,
    fetch_mode: str,
) -> Any:
    for attempt in range(2):
        conn = None
        broken = False
        try:
            conn = get_connection()
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params or ())
                return cur.fetchall() if fetch_mode == "all" else cur.fetchone()
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            broken = True
            if attempt == 1:
                raise
        finally:
            release_connection(conn, broken=broken)


def fetch_all(
    query: str, params: Sequence[Any] | Mapping[str, Any] | None = None
) -> Any:
    return _run_select(query, params, "all")


def fetch_one(
    query: str, params: Sequence[Any] | Mapping[str, Any] | None = None
) -> Any:
    return _run_select(query, params, "one")


def execute_write(
    query: str, params: Sequence[Any] | Mapping[str, Any] | None = None
) -> tuple[bool, str | None]:
    for attempt in range(2):
        conn = None
        broken = False
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(query, params or ())
            conn.commit()
            clear_caches()
            return True, None
        except (psycopg2.OperationalError, psycopg2.InterfaceError):
            broken = True
            if attempt == 1:
                return False, "Database connection was interrupted. Please try again."
        except psycopg2.Error as err:
            if conn:
                conn.rollback()
            return False, format_db_error(err)
        finally:
            release_connection(conn, broken=broken)
    return False, "Database connection was interrupted. Please try again."


def format_db_error(err: psycopg2.Error) -> str:
    if err.pgcode == "23503":
        return "Cannot complete action because of a Foreign Key constraint (related records exist or parent is missing)."
    if err.pgcode == "23505":
        return "A record with this unique value (email, phone, or GST) already exists."
    if err.pgcode == "23514":
        return f"Validation failed on database CHECK constraint: {err.pgerror}"
    return f"Database error: {err.pgerror or str(err)}"