"""Reglas puras de ventas: no necesitan base de datos."""
from datetime import date
from decimal import Decimal as D

import pytest

from app.modules.ventas import reglas as r
from app.modules.ventas.schemas import OrdenVentaIn
from uuid import uuid4


def test_totales_con_descuento_e_iva():
    lineas = [
        {"cantidad": 10, "precio_unitario": D("80.00"), "descuento": D("50.00")},  # 750
        {"cantidad": 2, "precio_unitario": D("650.00")},                           # 1300
    ]
    assert r.totales(lineas) == (D("2050.00"), D("328.00"), D("2378.00"))


def test_comision_es_el_dos_por_ciento_del_subtotal():
    assert r.comision(D("2050.00")) == D("41.00")
    assert r.comision(D("100"), D("0.05")) == D("5.00")


@pytest.mark.parametrize("limite,adeudo,venta,excede", [
    (1000, 0, 1000, False),   # justo en el límite: se permite
    (1000, 0, "1000.01", True),
    (1000, 600, 500, True),
    (0, 0, 1, True),          # sin crédito autorizado no se vende a crédito
])
def test_control_de_credito(limite, adeudo, venta, excede):
    assert r.supera_credito(D(limite), D(adeudo), D(venta)) is excede


def test_flujo_de_estados_de_la_orden():
    assert r.puede_pasar("confirmada", "facturada") and r.puede_pasar("facturada", "enviada")
    assert r.puede_pasar("enviada", "entregada") and r.puede_pasar("confirmada", "cancelada")
    assert not r.puede_pasar("facturada", "cancelada")  # ya hay factura: no se cancela
    assert not r.puede_pasar("confirmada", "enviada")   # no se salta la factura
    assert not r.puede_pasar("entregada", "confirmada")
    assert not r.puede_pasar("inexistente", "facturada")


def test_vigencia_de_cotizacion():
    hoy = date(2026, 12, 17)
    assert r.cotizacion_vigente(date(2026, 12, 17), hoy)
    assert not r.cotizacion_vigente(date(2026, 12, 16), hoy)


@pytest.mark.parametrize("dias,cubeta", [(0, "0-30"), (30, "0-30"), (31, "31-60"), (61, "61-90"), (91, "90+")])
def test_antiguedad_de_saldos(dias, cubeta):
    assert r.antiguedad(dias) == cubeta


def test_orden_rechaza_productos_repetidos():
    pid = str(uuid4())
    with pytest.raises(ValueError, match="más de una vez"):
        OrdenVentaIn(cliente_id=str(uuid4()), lineas=[{"producto_id": pid, "cantidad": 1}, {"producto_id": pid, "cantidad": 2}])
