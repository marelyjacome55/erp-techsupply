"""Reglas puras de contabilidad: no necesitan base de datos."""
from decimal import Decimal as D

import pytest

from app.core.dinero import iva, redondear
from app.modules.contabilidad import reglas as r
from app.modules.contabilidad.schemas import AsientoIn, CuentaIn


def suma(lineas, lado):
    return sum(l[lado] for l in lineas)


def test_iva_y_redondeo():
    assert iva(D("1000")) == D("160.00")
    assert iva(D("0.03")) == D("0.00")
    assert redondear(D("2.005")) == D("2.01")  # redondeo comercial, no bancario


@pytest.mark.parametrize("lineas", [
    r.asiento_compra(D("1400")),
    r.asiento_devolucion_compra(D("350")),
    r.asiento_venta(D("1000"), D("160")),
    r.asiento_costo_ventas(D("700")),
    r.asiento_cobro(D("500")),
    r.asiento_pago_proveedor(D("500")),
])
def test_toda_poliza_automatica_cuadra_y_es_valida(lineas):
    assert suma(lineas, "debe") == suma(lineas, "haber")
    r.validar_asiento(lineas)


def test_poliza_de_compra_tiene_las_cuentas_correctas():
    lineas = {l["cuenta"]: l for l in r.asiento_compra(D("1400"))}
    assert lineas["115"]["debe"] == D("1400.00")
    assert lineas["118"]["debe"] == D("224.00")
    assert lineas["201"]["haber"] == D("1624.00")


def test_devolucion_es_la_compra_al_reves():
    compra, dev = r.asiento_compra(D("100")), r.asiento_devolucion_compra(D("100"))
    en_compra = {l["cuenta"]: (l["debe"], l["haber"]) for l in compra}
    en_dev = {l["cuenta"]: (l["haber"], l["debe"]) for l in dev}
    assert en_compra == en_dev


def test_venta_sin_iva_omite_la_linea_en_cero():
    assert [l["cuenta"] for l in r.asiento_venta(D("100"), D("0"))] == ["105", "401"]


@pytest.mark.parametrize("lineas,mensaje", [
    ([{"cuenta": "105", "debe": D("10"), "haber": D("0")}], "al menos dos"),
    ([{"cuenta": "105", "debe": D("10"), "haber": D("0")}, {"cuenta": "401", "debe": D("0"), "haber": D("9")}], "descuadrado"),
    ([{"cuenta": "105", "debe": D("10"), "haber": D("10")}, {"cuenta": "401", "debe": D("0"), "haber": D("0")}], "no en ambos"),
    ([{"cuenta": "105", "debe": D("0"), "haber": D("0")}, {"cuenta": "401", "debe": D("5"), "haber": D("0")}], "no en ambos"),
    ([{"cuenta": "105", "debe": D("-1"), "haber": D("0")}, {"cuenta": "401", "debe": D("0"), "haber": D("-1")}], "negativos"),
])
def test_asientos_invalidos(lineas, mensaje):
    with pytest.raises(ValueError, match=mensaje):
        r.validar_asiento(lineas)


def test_saldo_segun_naturaleza():
    assert r.saldo_cuenta("deudora", D("100"), D("30")) == D("70")
    assert r.saldo_cuenta("acreedora", D("30"), D("100")) == D("70")


def fila(codigo, tipo, naturaleza, debe, haber):
    return {"codigo": codigo, "nombre": codigo, "tipo": tipo, "naturaleza": naturaleza, "debe": D(debe), "haber": D(haber)}


def test_estados_financieros_cuadran():
    # capital 5,000 en bancos; compra de inventario por 600 de contado; venta de 1,000 + IVA 160 al crédito; costo 600
    filas = [
        fila("102", "activo", "deudora", "5000", "600"), fila("105", "activo", "deudora", "1160", "0"),
        fila("115", "activo", "deudora", "600", "600"), fila("208", "pasivo", "acreedora", "0", "160"),
        fila("301", "capital", "acreedora", "0", "5000"), fila("401", "ingreso", "acreedora", "0", "1000"),
        fila("501", "gasto", "deudora", "600", "0"),
    ]
    e = r.estados_financieros(filas, filas)
    assert e["estado_resultados"]["utilidad"] == D("400")
    b = e["balance_general"]
    assert b["total_activo"] == D("5560") and b["total_pasivo_capital"] == D("5560") and b["cuadra"]


@pytest.mark.parametrize("texto,dias", [("30 días", 30), ("Neto 45", 45), ("Contado", 30), (None, 30), ("9999 días", 365)])
def test_dias_de_credito(texto, dias):
    assert r.dias_credito(texto) == dias


# ----- validación de esquemas -----
def test_cuenta_con_naturaleza_incoherente_se_rechaza():
    with pytest.raises(ValueError, match="naturaleza"):
        CuentaIn(codigo="105", nombre="Clientes", tipo="activo", naturaleza="acreedora")
    assert CuentaIn(codigo="105", nombre="Clientes", tipo="activo", naturaleza="deudora").nivel == 1


def test_asiento_no_acepta_fecha_futura_ni_campos_extra():
    base = {"descripcion": "Prueba", "lineas": [{"cuenta": "102", "debe": "1"}, {"cuenta": "401", "haber": "1"}]}
    with pytest.raises(ValueError):
        AsientoIn(**base, fecha="2999-01-01")
    with pytest.raises(ValueError):
        AsientoIn(**base, otro="x")
