"""Módulo Seguridad: alta y administración de usuarios del ERP."""
from uuid import UUID

import psycopg

from app.components.auth.port import AuthPort
from app.components.crud.queries import escapar_like
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.modules.seguridad import reglas

_SELECT = (
    "select u.id, u.email, u.nombre, u.activo, "
    "coalesce(array_agg(r.nombre order by r.nombre) filter (where r.nombre is not null), '{}') as roles "
    "from usuario u left join usuario_rol ur on ur.usuario_id = u.id left join rol r on r.id = ur.rol_id "
)


def listar(conn: psycopg.Connection, q: str | None, limit: int, offset: int) -> tuple[list[dict], int]:
    filtro, params = "", []
    if q:
        filtro = "where u.email ilike %s or u.nombre ilike %s "
        params = [f"%{escapar_like(q)}%"] * 2
    items = conn.execute(f"{_SELECT}{filtro}group by u.id order by u.email limit %s offset %s", [*params, limit, offset]).fetchall()
    total = conn.execute(f"select count(*) as n from usuario u {filtro}", params).fetchone()["n"]
    return items, total


def obtener(conn: psycopg.Connection, usuario_id: UUID | str) -> dict:
    fila = conn.execute(f"{_SELECT}where u.id = %s group by u.id", [usuario_id]).fetchone()
    if fila is None:
        raise NoEncontrado("Usuario no encontrado")
    return fila


def roles_disponibles(conn: psycopg.Connection) -> list[str]:
    return [r["nombre"] for r in conn.execute("select nombre from rol order by nombre").fetchall()]


def _exigir_roles_validos(conn: psycopg.Connection, roles: list[str]) -> None:
    existentes = {r["nombre"] for r in conn.execute("select nombre from rol where nombre = any(%s)", [roles]).fetchall()}
    faltan = sorted(set(roles) - existentes)
    if faltan:
        raise ErrorDeNegocio(f"Rol inexistente: {', '.join(faltan)}", 422)


def _asignar_roles(conn: psycopg.Connection, usuario_id: str, roles: list[str]) -> None:
    conn.execute("delete from usuario_rol where usuario_id = %s and rol_id not in (select id from rol where nombre = any(%s))",
                 [usuario_id, roles])
    conn.execute("insert into usuario_rol (usuario_id, rol_id) select %s, id from rol where nombre = any(%s) on conflict do nothing",
                 [usuario_id, roles])


def crear(conn: psycopg.Connection, auth: AuthPort, *, email: str, nombre: str, password: str, roles: list[str]) -> dict:
    _exigir_roles_validos(conn, roles)
    if conn.execute("select 1 from usuario where lower(email) = %s", [email.lower()]).fetchone():
        raise ErrorDeNegocio("Ya existe un usuario con ese correo", 409)
    nuevo_id = auth.crear_usuario(email, password)  # primero la cuenta de acceso; si lo demás falla se deshace
    try:
        conn.execute("insert into usuario (id, email, nombre) values (%s, %s, %s)", [nuevo_id, email, nombre])
        _asignar_roles(conn, nuevo_id, roles)
        conn.commit()
    except Exception:
        conn.rollback()
        auth.eliminar_usuario(nuevo_id)
        raise
    return obtener(conn, nuevo_id)


def actualizar(conn: psycopg.Connection, usuario_id: UUID, actor_id: str, cambios: dict) -> dict:
    actual = obtener(conn, usuario_id)
    if "roles" in cambios and cambios["roles"] is not None:
        _exigir_roles_validos(conn, cambios["roles"])
    roles_nuevos = cambios.get("roles") if cambios.get("roles") is not None else actual["roles"]
    activo_nuevo = cambios.get("activo") if cambios.get("activo") is not None else actual["activo"]
    admins = conn.execute(
        "select count(*) as n from usuario u join usuario_rol ur on ur.usuario_id = u.id join rol r on r.id = ur.rol_id "
        "where r.nombre = %s and u.activo", [reglas.ADMIN]).fetchone()["n"]
    reglas.validar_cambio(
        actor_id=str(actor_id), objetivo_id=str(usuario_id),
        era_admin_activo=reglas.ADMIN in actual["roles"] and actual["activo"],
        sera_admin_activo=reglas.ADMIN in roles_nuevos and activo_nuevo,
        activo_nuevo=cambios.get("activo"), admins_activos=admins)
    if cambios.get("nombre") is not None or cambios.get("activo") is not None:
        conn.execute("update usuario set nombre = coalesce(%s, nombre), activo = coalesce(%s, activo) where id = %s",
                     [cambios.get("nombre"), cambios.get("activo"), usuario_id])
    if cambios.get("roles") is not None:
        _asignar_roles(conn, str(usuario_id), cambios["roles"])
    conn.commit()
    return obtener(conn, usuario_id)
