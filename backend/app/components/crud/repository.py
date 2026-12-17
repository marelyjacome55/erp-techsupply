"""C-07 CRUD genérico: repositorio (patrón DAO) que ejecuta las consultas de un recurso."""
from collections.abc import Mapping
from typing import Any

import psycopg

from app.components.crud import queries
from app.components.crud.resource import Resource


class CrudRepository:
    def __init__(self, resource: Resource, conn: psycopg.Connection) -> None:
        self._r = resource
        self._conn = conn

    def listar(
        self, *, q: str | None, filtros: Mapping[str, str], sort: str | None, limit: int, offset: int
    ) -> tuple[list[dict], int]:
        sql, params = queries.seleccionar_pagina(
            self._r, q=q, filtros=filtros, sort=sort, limit=limit, offset=offset
        )
        items = self._conn.execute(sql, params).fetchall()
        sql_total, params_total = queries.contar(self._r, q=q, filtros=filtros)
        total = self._conn.execute(sql_total, params_total).fetchone()["total"]
        return items, total

    def obtener(self, id_: Any) -> dict | None:
        return self._conn.execute(queries.por_id(self._r), [id_]).fetchone()

    def crear(self, datos: Mapping[str, Any]) -> dict:
        sql, params = queries.insertar(self._r, datos)
        return self._conn.execute(sql, params).fetchone()

    def actualizar(self, id_: Any, datos: Mapping[str, Any]) -> dict | None:
        sql, params = queries.actualizar(self._r, id_, datos)
        return self._conn.execute(sql, params).fetchone()

    def eliminar(self, id_: Any) -> bool:
        return self._conn.execute(queries.eliminar(self._r), [id_]).fetchone() is not None
