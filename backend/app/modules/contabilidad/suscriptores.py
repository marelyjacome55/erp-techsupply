"""Contabilidad reacciona a hechos de otros módulos (patrón Observer).

Compras y Ventas solo publican eventos; no conocen a Contabilidad. Aquí se
convierten en pólizas, cuentas por pagar y cobros, dentro de la misma transacción.
"""
from datetime import date, timedelta
from decimal import Decimal

import psycopg

from app.components.events import suscribir
from app.core.dinero import iva
from app.modules.contabilidad import reglas
from app.modules.contabilidad.service import registrar_asiento
from app.core.fechas import hoy


def al_recibir_mercancia(conn: psycopg.Connection, *, recepcion_id, folio, proveedor_id, monto: Decimal, **_) -> None:
    """Recepción aceptada → póliza de compra y cuenta por pagar (vence según las condiciones del proveedor)."""
    if monto <= 0:  # todo llegó dañado: no hay nada que registrar
        return
    registrar_asiento(conn, f"Compra {folio}", reglas.asiento_compra(monto), referencia=folio)
    condiciones = conn.execute("select condiciones_pago from proveedor where id = %s", [proveedor_id]).fetchone()
    dias = reglas.dias_credito(condiciones["condiciones_pago"] if condiciones else None)
    conn.execute(
        "insert into cuenta_pagar (proveedor_id, recepcion_id, folio, vencimiento, monto) values (%s, %s, %s, %s, %s)",
        [proveedor_id, recepcion_id, folio, hoy() + timedelta(days=dias), monto + iva(monto)],
    )


def al_devolver_a_proveedor(conn: psycopg.Connection, *, devolucion_id, folio, monto: Decimal, **_) -> None:
    """Devolución → póliza inversa y baja de la cuenta por pagar de esa recepción."""
    registrar_asiento(conn, f"Devolución de compra {folio}", reglas.asiento_devolucion_compra(monto), referencia=folio)
    conn.execute(
        "update cuenta_pagar set monto = monto - %s where recepcion_id = ("
        "  select dr.recepcion_id from devolucion_compra d join detalle_recepcion dr on dr.id = d.detalle_recepcion_id"
        "  where d.id = %s)", [monto + iva(monto), devolucion_id],
    )


def al_facturar(conn: psycopg.Connection, *, folio, subtotal: Decimal, impuestos: Decimal, **_) -> None:
    registrar_asiento(conn, f"Venta {folio}", reglas.asiento_venta(subtotal, impuestos), referencia=folio)


def al_despachar(conn: psycopg.Connection, *, folio, costo: Decimal, **_) -> None:
    if costo > 0:
        registrar_asiento(conn, f"Costo de ventas {folio}", reglas.asiento_costo_ventas(costo), referencia=folio)


def al_cobrar(conn: psycopg.Connection, *, folio, monto: Decimal, **_) -> None:
    registrar_asiento(conn, f"Cobro de factura {folio}", reglas.asiento_cobro(monto), referencia=folio)


def al_generar_nomina(conn: psycopg.Connection, *, periodo, bruto: Decimal, retenciones: Decimal, neto: Decimal, **_) -> None:
    """Nómina generada → una póliza del mes, enlazada a cada recibo que aún no tiene póliza."""
    if bruto <= 0:
        return
    asiento = registrar_asiento(conn, f"Nómina {periodo}", reglas.asiento_nomina(bruto, retenciones, neto),
                                referencia=f"NOMINA-{periodo}")
    conn.execute("update nomina set asiento_id = %s where periodo = %s and asiento_id is null", [asiento["id"], periodo])


def registrar() -> None:
    suscribir("recepcion.registrada", al_recibir_mercancia)
    suscribir("devolucion.registrada", al_devolver_a_proveedor)
    suscribir("venta.facturada", al_facturar)
    suscribir("venta.despachada", al_despachar)
    suscribir("pago.registrado", al_cobrar)
    suscribir("nomina.generada", al_generar_nomina)
