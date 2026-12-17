"""Módulo Inventario: constructor de la consulta de existencias (función pura)."""
from typing import Any

from app.components.crud.queries import escapar_like


def existencias(*, q: str | None, almacen_id: Any, solo_bajo: bool, limit: int, offset: int):
    """Devuelve (sql_página, params_página, sql_total, params_total)."""
    params: list[Any] = []
    unir_almacen = ""
    if almacen_id:
        unir_almacen = " and s.almacen_id = %s"
        params.append(almacen_id)
    donde = "where p.activo"
    if q:
        donde += " and (p.sku ilike %s or p.nombre ilike %s)"
        patron = f"%{escapar_like(q)}%"
        params += [patron, patron]
    base = (
        "select p.id as producto_id, p.sku, p.nombre, p.punto_reorden, "
        "coalesce(sum(s.cantidad), 0)::int as existencia, coalesce(sum(s.reservado), 0)::int as reservado "
        f"from producto p left join stock s on s.producto_id = p.id{unir_almacen} {donde} group by p.id"
    )
    externa = (
        "select *, existencia - reservado as disponible, "
        "(existencia - reservado) < punto_reorden as bajo_minimo "
        f"from ({base}) t"
    )
    if solo_bajo:
        externa += " where (existencia - reservado) < punto_reorden"
    return (
        f"{externa} order by sku limit %s offset %s",
        [*params, limit, offset],
        f"select count(*) as total from ({externa}) c",
        params,
    )
