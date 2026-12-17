"""Módulo Seguridad: gestión de usuarios y roles, y consulta de la bitácora de auditoría."""
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query

from app.components.auth.port import AuthPort
from app.components.auth.router import get_auth_port
from app.components.auth.security import CurrentUser, require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import Page, crud_router
from app.core.deps import get_conn
from app.core.schemas import Salida
from app.modules.seguridad import schemas as s, service
from typing import Any
from datetime import datetime

router = APIRouter()
TAG = "Seguridad"
SOLO_ADMIN = [Depends(require_roles())]  # sin roles adicionales: solo pasa el administrador


@router.get("/usuarios", response_model=Page[s.UsuarioOut], dependencies=SOLO_ADMIN, tags=[TAG], summary="Listar usuarios con sus roles")
def listar(q: str | None = Query(None, max_length=100), limit: int = Query(20, ge=1, le=100), offset: int = Query(0, ge=0),
           conn: psycopg.Connection = Depends(get_conn)):
    items, total = service.listar(conn, q, limit, offset)
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/usuarios/roles", response_model=list[str], dependencies=SOLO_ADMIN, tags=[TAG], summary="Roles disponibles")
def roles(conn: psycopg.Connection = Depends(get_conn)):
    return service.roles_disponibles(conn)


@router.post("/usuarios", response_model=s.UsuarioOut, status_code=201, dependencies=SOLO_ADMIN, tags=[TAG],
             summary="Dar de alta un usuario (crea su cuenta de acceso y le asigna roles)")
def crear(payload: s.UsuarioIn, conn: psycopg.Connection = Depends(get_conn), auth: AuthPort = Depends(get_auth_port)):
    return service.crear(conn, auth, **payload.model_dump())


@router.patch("/usuarios/{usuario_id}", response_model=s.UsuarioOut, tags=[TAG],
              summary="Cambiar nombre, estado o roles de un usuario")
def actualizar(usuario_id: UUID, payload: s.UsuarioPatch, conn: psycopg.Connection = Depends(get_conn),
               actor: CurrentUser = Depends(require_roles())):
    return service.actualizar(conn, usuario_id, actor.id, payload.model_dump(exclude_unset=True))


class AuditoriaOut(Salida):
    id: UUID
    tabla_origen: str
    registro_id: UUID
    usuario_id: UUID | None = None
    accion: str
    fecha: datetime
    valores_anteriores: Any = None
    valores_nuevos: Any = None


router.include_router(crud_router(
    resource=Resource("auditoria", filterable=("tabla_origen", "accion", "usuario_id", "registro_id"),
                      sortable=("fecha", "id"), default_sort="-fecha", read_roles=("gerente", "contador"), read_only=True),
    prefix="/auditoria", tag=TAG, read_schema=AuditoriaOut))
