"""C-07 CRUD genérico: fábrica de routers (patrón Factory).

Con un Resource y sus esquemas de validación genera los endpoints estándar:
listar (con búsqueda, filtros, orden y paginación), obtener, crear, actualizar y eliminar.
Si el recurso es de solo lectura, únicamente genera listar y obtener.
"""
from typing import Generic, TypeVar
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import BaseModel

from app.components.auth.security import current_user, require_roles
from app.components.crud.queries import ConsultaInvalida
from app.components.crud.repository import CrudRepository
from app.components.crud.resource import Resource
from app.core.deps import get_conn

T = TypeVar("T")
_PARAMETROS_FIJOS = {"q", "sort", "limit", "offset"}


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int


def crud_router(
    *, resource: Resource, prefix: str, tag: str, read_schema, create_schema=None, update_schema=None
) -> APIRouter:
    router = APIRouter(prefix=prefix, tags=[tag])
    puede_leer = [Depends(require_roles(*resource.read_roles) if resource.read_roles else current_user)]
    nombre = resource.table.replace("_", " ")

    def repo(conn: psycopg.Connection) -> CrudRepository:
        return CrudRepository(resource, conn)

    @router.get("", response_model=Page[read_schema], dependencies=puede_leer, summary=f"Listar ({nombre})")
    def listar(
        request: Request,
        q: str | None = Query(None, max_length=100, description="Texto a buscar"),
        sort: str | None = Query(None, description="Columna; con '-' al inicio es descendente"),
        limit: int = Query(20, ge=1, le=100),
        offset: int = Query(0, ge=0),
        conn: psycopg.Connection = Depends(get_conn),
    ):
        desconocidos = set(request.query_params) - _PARAMETROS_FIJOS - set(resource.filterable)
        if desconocidos:
            raise HTTPException(422, f"Parámetro no reconocido: {', '.join(sorted(desconocidos))}")
        filtros = {k: v for k, v in request.query_params.items() if k in resource.filterable}
        try:
            items, total = repo(conn).listar(q=q, filtros=filtros, sort=sort, limit=limit, offset=offset)
        except ConsultaInvalida as exc:
            raise HTTPException(422, str(exc)) from exc
        return {"items": items, "total": total, "limit": limit, "offset": offset}

    if resource.detail:

        @router.get("/{item_id}", response_model=read_schema, dependencies=puede_leer, summary=f"Obtener ({nombre})")
        def obtener(item_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
            fila = repo(conn).obtener(item_id)
            if fila is None:
                raise HTTPException(404, "Registro no encontrado")
            return fila

    if resource.read_only:
        return router

    puede_escribir = [Depends(require_roles(*resource.write_roles))]

    @router.post("", response_model=read_schema, status_code=201, dependencies=puede_escribir, summary=f"Crear ({nombre})")
    def crear(payload: create_schema, conn: psycopg.Connection = Depends(get_conn)):
        fila = repo(conn).crear(payload.model_dump(exclude_unset=True))
        conn.commit()  # aquí se evalúan también las reglas diferidas de la base
        return fila

    @router.patch("/{item_id}", response_model=read_schema, dependencies=puede_escribir, summary=f"Actualizar ({nombre})")
    def actualizar(item_id: UUID, payload: update_schema, conn: psycopg.Connection = Depends(get_conn)):
        try:
            fila = repo(conn).actualizar(item_id, payload.model_dump(exclude_unset=True))
        except ConsultaInvalida as exc:
            raise HTTPException(422, str(exc)) from exc
        if fila is None:
            raise HTTPException(404, "Registro no encontrado")
        conn.commit()
        return fila

    @router.delete("/{item_id}", status_code=204, dependencies=puede_escribir, summary=f"Eliminar ({nombre})")
    def eliminar(item_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
        if not repo(conn).eliminar(item_id):
            raise HTTPException(404, "Registro no encontrado")
        conn.commit()
        return Response(status_code=204)

    return router
