"""Módulo Inventario: operaciones de negocio (usan la base de datos)."""
from decimal import Decimal
from uuid import UUID

import psycopg

from app.components.events import publicar
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.modules.inventario import analisis


def registrar_movimiento(
    conn: psycopg.Connection, *, producto_id: UUID, almacen_id: UUID, tipo: str, cantidad: int, referencia: str | None = None
) -> dict:
    """Registra un movimiento. El trigger de la base actualiza el stock y rechaza salidas sin existencia."""
    fila = conn.execute(
        "insert into movimiento (producto_id, almacen_id, tipo, cantidad, referencia) "
        "values (%s, %s, %s, %s, %s) returning *",
        [producto_id, almacen_id, tipo, cantidad, referencia],
    ).fetchone()
    publicar("stock.cambiado", conn, producto_id=producto_id, almacen_id=almacen_id, tipo=tipo)
    return fila


# ----- conteos cíclicos -----
def detalle_conteo(conn: psycopg.Connection, conteo_id: UUID) -> dict:
    conteo = conn.execute("select * from conteo where id = %s", [conteo_id]).fetchone()
    if conteo is None:
        raise NoEncontrado("Conteo no encontrado")
    conteo["lineas"] = conn.execute(
        "select * from detalle_conteo where conteo_id = %s order by producto_id", [conteo_id]
    ).fetchall()
    return conteo


def crear_conteo(conn: psycopg.Connection, almacen_id: UUID, lineas: list[dict]) -> dict:
    conteo = conn.execute("insert into conteo (almacen_id) values (%s) returning id", [almacen_id]).fetchone()
    for linea in lineas:
        conn.execute(
            "insert into detalle_conteo (conteo_id, producto_id, stock_teorico, stock_fisico) "
            "values (%s, %s, coalesce((select cantidad from stock where producto_id = %s and almacen_id = %s), 0), %s)",
            [conteo["id"], linea["producto_id"], linea["producto_id"], almacen_id, linea["stock_fisico"]],
        )
    return detalle_conteo(conn, conteo["id"])


def aplicar_conteo(conn: psycopg.Connection, conteo_id: UUID) -> dict:
    conteo = conn.execute("select * from conteo where id = %s for update", [conteo_id]).fetchone()
    if conteo is None:
        raise NoEncontrado("Conteo no encontrado")
    if conteo["estado"] != "abierto":
        raise ErrorDeNegocio("Este conteo ya fue aplicado", 409)
    diferencias = conn.execute(
        "select producto_id, diferencia from detalle_conteo where conteo_id = %s and diferencia <> 0", [conteo_id]
    ).fetchall()
    for d in diferencias:
        tipo, cantidad = analisis.ajuste_para(d["diferencia"])
        registrar_movimiento(
            conn, producto_id=d["producto_id"], almacen_id=conteo["almacen_id"], tipo=tipo,
            cantidad=cantidad, referencia=f"Conteo cíclico {str(conteo_id)[:8]}",
        )
    conn.execute("update conteo set estado = 'aplicado' where id = %s", [conteo_id])
    return detalle_conteo(conn, conteo_id)


# ----- alertas -----
def atender_alerta(conn: psycopg.Connection, alerta_id: UUID) -> dict:
    fila = conn.execute("update alerta set atendida = true where id = %s returning *", [alerta_id]).fetchone()
    if fila is None:
        raise NoEncontrado("Alerta no encontrada")
    return fila


# ----- análisis ABC y rotación -----
def analisis_abc_rotacion(conn: psycopg.Connection, dias: int) -> list[dict]:
    filas = conn.execute(
        "select p.id as producto_id, p.sku, p.nombre, p.costo, "
        "coalesce(sum(m.cantidad) filter (where m.tipo = 'salida' "
        "  and m.fecha >= now() - make_interval(days => %s)), 0)::int as unidades_salidas, "
        "coalesce((select sum(s.cantidad) from stock s where s.producto_id = p.id), 0)::int as existencia "
        "from producto p left join movimiento m on m.producto_id = p.id "
        "where p.activo group by p.id order by p.sku",
        [dias],
    ).fetchall()
    for f in filas:
        f["valor_consumo"] = (Decimal(f["unidades_salidas"]) * f["costo"]).quantize(Decimal("0.01"))
        f["rotacion"] = analisis.rotacion(f["unidades_salidas"], f["existencia"])
    clases = analisis.clasificar_abc([(f["producto_id"], f["valor_consumo"]) for f in filas])
    for f in filas:
        f["clase"], f["porcentaje_acumulado"] = clases[f["producto_id"]]
    return sorted(filas, key=lambda f: (-f["valor_consumo"], f["sku"]))
