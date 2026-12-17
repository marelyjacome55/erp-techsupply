"""Módulo Reportería: consultas de análisis (solo lectura)."""
from datetime import date

import psycopg

from app.core.dinero import CERO
from app.modules.contabilidad import service as contabilidad
from app.modules.reportes import reglas
from app.core.fechas import hoy

VENDIDO = ("facturada", "enviada", "entregada")


def rentabilidad(conn: psycopg.Connection, desde: date | None, hasta: date | None) -> dict:
    """Ingresos, costo y margen por producto, solo de ventas ya facturadas."""
    filas = conn.execute(
        "select p.id as producto_id, p.sku, p.nombre, sum(d.cantidad)::int as unidades, "
        "sum(d.cantidad * d.precio_unitario - d.descuento) as ingresos, sum(d.cantidad * d.costo_unitario) as costo "
        "from detalle_ov d join orden_venta o on o.id = d.orden_venta_id join producto p on p.id = d.producto_id "
        "where o.estado = any(%(e)s) and (%(d)s::date is null or o.fecha >= %(d)s) and (%(h)s::date is null or o.fecha <= %(h)s) "
        "group by p.id order by ingresos desc, p.sku", {"e": list(VENDIDO), "d": desde, "h": hasta},
    ).fetchall()
    for f in filas:
        reglas.con_utilidad(f)
    return {"productos": filas, "total": reglas.totales(filas)}


def _uno(conn: psycopg.Connection, sql: str, *params):
    return conn.execute(sql, list(params)).fetchone()["v"]


def tablero(conn: psycopg.Connection) -> dict:
    """Indicadores clave para la gerencia."""
    dia = hoy()
    mes = dia.replace(day=1)
    resultados = contabilidad.estados_financieros(conn, mes, dia)["estado_resultados"]
    ingresos = resultados["total_ingresos"]
    return {
        "fecha": dia,
        "ventas_mes": _uno(conn, "select coalesce(sum(subtotal), 0.00) as v from factura where fecha >= %s", mes),
        "facturas_mes": _uno(conn, "select count(*)::int as v from factura where fecha >= %s", mes),
        "por_cobrar": _uno(conn, "select coalesce(sum(saldo), 0.00) as v from v_factura where saldo > 0"),
        "por_pagar": _uno(conn, "select coalesce(sum(saldo), 0.00) as v from v_cuenta_pagar where saldo > 0"),
        "por_pagar_vencido": _uno(conn, "select coalesce(sum(saldo), 0.00) as v from v_cuenta_pagar where vencida"),
        "valor_inventario": _uno(
            conn, "select coalesce(sum(s.cantidad * p.costo), 0.00) as v from stock s join producto p on p.id = s.producto_id"),
        "productos_bajo_minimo": _uno(conn, "select count(*)::int as v from v_stock_bajo"),
        "alertas_abiertas": _uno(conn, "select count(*)::int as v from alerta where not atendida"),
        "ordenes_venta": {r["estado"]: r["n"] for r in conn.execute(
            "select estado, count(*)::int as n from orden_venta group by estado").fetchall()},
        "ordenes_compra": {r["estado"]: r["n"] for r in conn.execute(
            "select estado, count(*)::int as n from orden_compra group by estado").fetchall()},
        "resultado_mes": {
            "ingresos": ingresos, "gastos": resultados["total_gastos"], "utilidad": resultados["utilidad"],
            "margen_operativo_pct": reglas.margen_pct(ingresos, resultados["total_gastos"]) if ingresos else None,
        },
        "mejores_productos": rentabilidad(conn, mes, dia)["productos"][:5],
    }
