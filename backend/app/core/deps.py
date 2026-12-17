"""Dependencias compartidas de FastAPI."""
from collections.abc import Iterator

import psycopg
from fastapi import Depends

from app.components.auth.security import CurrentUser, current_user
from app.core.db import get_pool


def get_conn(user: CurrentUser = Depends(current_user)) -> Iterator[psycopg.Connection]:
    """Entrega una conexión con transacción propia para la petición.

    Registra al usuario en la sesión (app.usuario_id) para que los triggers
    de auditoría sepan quién hizo cada cambio. Si ocurre un error, se hace rollback.
    """
    with get_pool().connection() as conn:
        conn.execute("select set_config('app.usuario_id', %s, true)", [user.id])
        yield conn
