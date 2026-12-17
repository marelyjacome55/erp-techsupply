"""C-02 Búsqueda avanzada y C-07 CRUD: constructores de SQL.

Son funciones puras (no tocan la base): reciben datos y devuelven (sql, parámetros).
Los nombres de tablas y columnas solo salen de listas definidas en el código,
nunca del usuario; aun así se validan. Los valores siempre viajan como parámetros.
"""
import re
from collections.abc import Mapping
from typing import Any

from app.components.crud.resource import Resource

_IDENT = re.compile(r"^[a-z_][a-z0-9_]*$")


class ConsultaInvalida(ValueError):
    """La petición pide algo que el recurso no permite (columna, orden, filtro)."""


def ident(nombre: str) -> str:
    if not _IDENT.match(nombre):
        raise ValueError(f"Identificador no permitido: {nombre!r}")
    return f'"{nombre}"'


def _escapar_like(texto: str) -> str:
    return texto.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


def condiciones(r: Resource, q: str | None, filtros: Mapping[str, str]) -> tuple[str, list[Any]]:
    partes: list[str] = []
    params: list[Any] = []
    if q and r.searchable:
        partes.append("(" + " or ".join(f"{ident(c)}::text ilike %s" for c in r.searchable) + ")")
        params += [f"%{_escapar_like(q)}%"] * len(r.searchable)
    for columna, valor in filtros.items():
        if columna not in r.filterable:
            raise ConsultaInvalida(f"No se puede filtrar por '{columna}'")
        partes.append(f"{ident(columna)}::text = %s")
        params.append(valor)
    return (" where " + " and ".join(partes) if partes else ""), params


def orden(r: Resource, sort: str | None) -> str:
    campo = sort or r.default_sort
    descendente = campo.startswith("-")
    nombre = campo[1:] if descendente else campo
    if nombre not in r.sortable:
        raise ConsultaInvalida(
            f"No se puede ordenar por '{nombre}'. Opciones: {', '.join(r.sortable)}"
        )
    return f" order by {ident(nombre)} {'desc' if descendente else 'asc'}, \"id\""


def seleccionar_pagina(
    r: Resource, *, q: str | None, filtros: Mapping[str, str], sort: str | None, limit: int, offset: int
) -> tuple[str, list[Any]]:
    donde, params = condiciones(r, q, filtros)
    sql = f"select * from {ident(r.table)}{donde}{orden(r, sort)} limit %s offset %s"
    return sql, [*params, limit, offset]


def contar(r: Resource, *, q: str | None, filtros: Mapping[str, str]) -> tuple[str, list[Any]]:
    donde, params = condiciones(r, q, filtros)
    return f"select count(*) as total from {ident(r.table)}{donde}", params


def por_id(r: Resource) -> str:
    return f'select * from {ident(r.table)} where "id" = %s'


def insertar(r: Resource, datos: Mapping[str, Any]) -> tuple[str, list[Any]]:
    if not datos:
        return f"insert into {ident(r.table)} default values returning *", []
    columnas = ", ".join(ident(c) for c in datos)
    marcas = ", ".join(["%s"] * len(datos))
    return f"insert into {ident(r.table)} ({columnas}) values ({marcas}) returning *", list(datos.values())


def actualizar(r: Resource, id_: Any, datos: Mapping[str, Any]) -> tuple[str, list[Any]]:
    if not datos:
        raise ConsultaInvalida("No hay campos para actualizar")
    asignaciones = ", ".join(f"{ident(c)} = %s" for c in datos)
    return (
        f'update {ident(r.table)} set {asignaciones} where "id" = %s returning *',
        [*datos.values(), id_],
    )


def eliminar(r: Resource) -> str:
    if r.soft_delete:
        return f'update {ident(r.table)} set "activo" = false where "id" = %s returning "id"'
    return f'delete from {ident(r.table)} where "id" = %s returning "id"'
