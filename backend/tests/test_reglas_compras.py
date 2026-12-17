"""Pruebas unitarias de las reglas de negocio de compras (funciones puras)."""
from decimal import Decimal

import pytest

from app.core.folios import formato_folio, siguiente_folio
from app.modules.compras import reglas
from app.modules.compras.reglas import LineaOrden


@pytest.mark.parametrize("origen,destino,ok", [
    ("emitida", "aprobada", True), ("emitida", "cancelada", True), ("emitida", "recibida", False),
    ("aprobada", "cancelada", True), ("aprobada", "aprobada", False),
    ("recibida", "cancelada", False), ("cancelada", "aprobada", False), ("parcial", "cancelada", False),
])
def test_transiciones_de_orden(origen, destino, ok):
    assert reglas.puede_pasar(origen, destino) is ok


def test_estado_segun_lo_aceptado():
    assert reglas.estado_orden([LineaOrden(10, 10), LineaOrden(5, 5)]) == "recibida"
    assert reglas.estado_orden([LineaOrden(10, 10), LineaOrden(5, 2)]) == "parcial"
    assert reglas.estado_orden([LineaOrden(10, 0)]) == "aprobada"
    assert reglas.estado_orden([LineaOrden(10, 12)]) == "recibida"


def test_errores_de_recepcion():
    pendientes = {"a": 5, "b": 2}
    assert reglas.errores_recepcion(pendientes, [("a", 5), ("b", 1)]) == []
    assert "solo hay 2 pendientes" in reglas.errores_recepcion(pendientes, [("b", 3)])[0]
    assert "no pertenece" in reglas.errores_recepcion(pendientes, [("x", 1)])[0]
    assert "más de una vez" in reglas.errores_recepcion(pendientes, [("a", 1), ("a", 1)])[0]


def test_total_de_orden():
    assert reglas.total_orden([(10, Decimal("50")), (3, Decimal("19.99"))]) == Decimal("559.97")
    assert reglas.total_orden([]) == Decimal("0.00")


@pytest.mark.parametrize("punto,disp,esperado", [(10, 7, 13), (10, 0, 20), (50, 20, 80), (10, 9, 11), (0, 0, 1)])
def test_cantidad_de_reposicion(punto, disp, esperado):
    assert reglas.cantidad_reposicion(punto, disp) == esperado


def test_porcentaje():
    assert reglas.porcentaje(8, 10) == Decimal("80.0")
    assert reglas.porcentaje(1, 3) == Decimal("33.3")
    assert reglas.porcentaje(0, 0) is None


def test_formato_de_folio():
    assert formato_folio("OC", 7, 2026) == "OC-2026-00007"


def test_secuencia_invalida_se_rechaza():
    with pytest.raises(ValueError):
        siguiente_folio(None, "OC", "seq_oc; drop table x")
