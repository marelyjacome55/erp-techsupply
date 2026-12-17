"""Conexión a PostgreSQL (Supabase) mediante un pool de conexiones."""
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.core.config import get_settings

_pool: ConnectionPool | None = None


def open_pool() -> ConnectionPool:
    """Crea el pool la primera vez (patrón Singleton) y lo reutiliza después."""
    global _pool
    if _pool is None:
        pool = ConnectionPool(
            get_settings().database_url,
            min_size=1,
            max_size=5,
            # prepare_threshold=None: compatible con los poolers de Supabase
            kwargs={"row_factory": dict_row, "prepare_threshold": None},
            open=False,
        )
        pool.open(wait=True, timeout=15)
        _pool = pool
    return _pool


def get_pool() -> ConnectionPool:
    return open_pool()


def close_pool() -> None:
    global _pool
    if _pool is not None:
        _pool.close()
        _pool = None
