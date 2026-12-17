"""Pruebas de integración de Ventas y Contabilidad (flujos de negocio completos).

Requieren TEST_DATABASE_URL (base de PRUEBA con los scripts 01, 02, 03 y 04).
Como los asientos y movimientos no se borran, cada prueba compara contra saldos «antes» y «después».
"""
import os
import random
import uuid
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from app.core.db import get_pool
from app.core.fechas import hoy
from tests.test_compras_inventario_integration import (
    API, crear, existencia, mover, nuevo_almacen, nuevo_producto, nuevo_proveedor, total,
)

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="Define TEST_DATABASE_URL para correr estas pruebas"
)

CUENTAS = ("102", "105", "115", "118", "201", "208", "401", "501")


def saldos(client, h):
    """Saldo actual de las cuentas que mueven los flujos (por el libro mayor)."""
    return {c: D(client.get(f"{API}/contabilidad/mayor", params={"cuenta": c}, headers=h).json()["saldo_final"]) for c in CUENTAS}


def cambios(client, h, antes):
    ahora = saldos(client, h)
    return {c: ahora[c] - antes[c] for c in CUENTAS if ahora[c] != antes[c]}


def nuevo_cliente(client, h, prefijo, limite="100000"):
    return crear(client, h, "/clientes", {"nombre": f"Cliente {prefijo}", "limite_credito": limite})


def pedido(cliente, producto, cantidad, **extra):
    return {"cliente_id": cliente["id"], "lineas": [{"producto_id": producto["id"], "cantidad": cantidad, **extra}]}


def item(client, h, producto):
    return client.get(f"{API}/inventario/existencias", params={"q": producto["sku"]}, headers=h).json()["items"][0]


@pytest.fixture
def escenario(client, admin, prefijo):
    """Producto de 100 (costo 50) con 20 piezas, un almacén y un cliente con crédito."""
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, precio="100", costo="50"), nuevo_almacen(client, h, prefijo)
    assert mover(client, h, p, a, "entrada", 20).status_code == 201
    return {"p": p, "a": a, "c": nuevo_cliente(client, h, prefijo), "h": h}


# ------------------------- ventas + contabilidad -------------------------
def test_flujo_completo_de_venta(client, escenario, usuario_con_rol):
    p, c, h = escenario["p"], escenario["c"], escenario["h"]
    _, h_ven = usuario_con_rol("vendedor")
    _, h_alm = usuario_con_rol("almacenista")
    antes = saldos(client, h)

    # cotización → orden: aparta el stock y calcula IVA y comisión
    vigencia = (hoy() + timedelta(days=7)).isoformat()
    r = client.post(f"{API}/ventas/cotizaciones", headers=h_ven, json={**pedido(c, p, 10), "vigencia": vigencia})
    assert r.status_code == 201, r.text
    cot = r.json()
    assert cot["folio"].startswith("CT-") and cot["estado"] == "abierta"
    assert (cot["subtotal"], cot["impuestos"], cot["total"]) == ("1000.00", "160.00", "1160.00")

    r = client.post(f"{API}/ventas/cotizaciones/{cot['id']}/convertir", headers=h_ven)
    assert r.status_code == 201, r.text
    orden = r.json()
    assert orden["folio"].startswith("OV-") and orden["estado"] == "confirmada" and orden["comision"] == "20.00"
    assert orden["lineas"][0]["almacen_id"] == escenario["a"]["id"]
    assert client.get(f"{API}/ventas/cotizaciones/{cot['id']}", headers=h).json()["estado"] == "aceptada"
    assert client.post(f"{API}/ventas/cotizaciones/{cot['id']}/convertir", headers=h_ven).status_code == 409
    it = item(client, h, p)
    assert (it["existencia"], it["reservado"], it["disponible"]) == (20, 10, 10)
    credito = client.get(f"{API}/ventas/clientes/{c['id']}/credito", headers=h).json()
    assert credito["pendiente_de_facturar"] == "1160.00" and credito["credito_disponible"] == "98840.00"

    # factura: IVA 16 % y póliza automática (clientes / ventas / IVA trasladado)
    assert client.post(f"{API}/ventas/ordenes/{orden['id']}/envio", headers=h_alm).status_code == 409  # sin factura
    r = client.post(f"{API}/ventas/ordenes/{orden['id']}/facturar", headers=h_ven)
    assert r.status_code == 200, r.text
    fact = r.json()["factura"]
    assert r.json()["estado"] == "facturada" and fact["folio"].startswith("FA-") and fact["total"] == "1160.00"
    assert client.post(f"{API}/ventas/ordenes/{orden['id']}/facturar", headers=h_ven).status_code == 409
    assert client.post(f"{API}/ventas/ordenes/{orden['id']}/cancelar", headers=h_ven).status_code == 409
    assert cambios(client, h, antes) == {"105": D("1160"), "401": D("1000"), "208": D("160")}

    # envío: la mercancía sale, se libera la reserva y se registra el costo de ventas
    r = client.post(f"{API}/ventas/ordenes/{orden['id']}/envio", headers=h_alm, json={"guia": "GUIA-1"})
    assert r.status_code == 201 and r.json()["remision"].startswith("RM-") and r.json()["estado"] == "preparado"
    envio = r.json()
    assert client.post(f"{API}/ventas/ordenes/{orden['id']}/envio", headers=h_alm).status_code == 409
    assert client.post(f"{API}/ventas/envios/{envio['id']}/despachar", headers=h_ven).status_code == 403
    assert client.post(f"{API}/ventas/envios/{envio['id']}/entregar", headers=h_alm).status_code == 409  # aún no sale
    assert client.post(f"{API}/ventas/envios/{envio['id']}/despachar", headers=h_alm).json()["estado"] == "en_camino"
    assert client.post(f"{API}/ventas/envios/{envio['id']}/despachar", headers=h_alm).status_code == 409
    it = item(client, h, p)
    assert (it["existencia"], it["reservado"], it["disponible"]) == (10, 0, 10)
    assert cambios(client, h, antes)["501"] == D("500") and cambios(client, h, antes)["115"] == D("-500")
    assert client.post(f"{API}/ventas/envios/{envio['id']}/entregar", headers=h_alm).json()["estado"] == "entregado"
    assert client.get(f"{API}/ventas/ordenes/{orden['id']}", headers=h).json()["estado"] == "entregada"

    # cobro: parcial y luego el resto; no se puede cobrar de más
    pagar = lambda monto: client.post(f"{API}/ventas/facturas/{fact['id']}/pagos", headers=h_ven,
                                      json={"monto": monto, "medio": "transferencia"})
    r = pagar("500")
    assert r.status_code == 201 and r.json()["saldo_restante"] == "660.00"
    pendientes = client.get(f"{API}/ventas/cuentas-por-cobrar", headers=h).json()
    assert [f for f in pendientes["facturas"] if f["folio"] == fact["folio"]][0]["saldo"] == "660.00"
    exceso = pagar("1000")
    assert exceso.status_code == 409 and "excede" in exceso.json()["detail"]
    assert pagar("660").json()["saldo_restante"] == "0.00"
    assert pagar("1").status_code == 409
    assert client.get(f"{API}/ventas/facturas/{fact['id']}", headers=h).json()["pagada"] is True
    assert total(client, h, "/ventas/facturas", cliente_id=c["id"], pagada="false") == 0

    # resultado contable final: cobrado en bancos, ingreso, IVA y costo; todo cuadra
    final = cambios(client, h, antes)
    assert final == {"102": D("1160"), "401": D("1000"), "208": D("160"), "501": D("500"), "115": D("-500")}
    assert client.get(f"{API}/contabilidad/balanza", headers=h).json()["cuadra"] is True
    assert client.get(f"{API}/contabilidad/estados-financieros", headers=h).json()["balance_general"]["cuadra"] is True


def test_control_de_credito_cuenta_lo_pendiente_de_facturar(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, precio="100"), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 50)
    chico = nuevo_cliente(client, h, prefijo, limite="500")
    r = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(chico, p, 10))
    assert r.status_code == 409 and "Límite de crédito excedido" in r.json()["detail"]
    assert existencia(client, h, p) == 50 and item(client, h, p)["reservado"] == 0  # nada quedó apartado

    medio = nuevo_cliente(client, h, prefijo, limite="1500")
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(medio, p, 10)).status_code == 201  # 1,160
    segunda = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(medio, p, 1))  # 116 → 1,276 ≤ 1,500
    assert segunda.status_code == 201
    tercera = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(medio, p, 3))  # +348 → 1,624 > 1,500
    assert tercera.status_code == 409


def test_stock_insuficiente_y_cancelacion_libera_la_reserva(client, escenario):
    p, c, h = escenario["p"], escenario["c"], escenario["h"]
    primera = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 20))
    assert primera.status_code == 201 and item(client, h, p)["disponible"] == 0
    sin_stock = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 1))
    assert sin_stock.status_code == 409 and "Stock insuficiente" in sin_stock.json()["detail"]

    cancelada = client.post(f"{API}/ventas/ordenes/{primera.json()['id']}/cancelar", headers=h)
    assert cancelada.status_code == 200 and cancelada.json()["estado"] == "cancelada"
    assert item(client, h, p)["disponible"] == 20
    assert client.post(f"{API}/ventas/ordenes/{primera.json()['id']}/cancelar", headers=h).status_code == 409
    assert client.post(f"{API}/ventas/ordenes/{primera.json()['id']}/facturar", headers=h).status_code == 409
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 20)).status_code == 201


def test_descuentos_y_precio_pactado(client, escenario):
    p, c, h = escenario["p"], escenario["c"], escenario["h"]
    r = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 10, precio_unitario="90", descuento="50"))
    assert r.status_code == 201, r.text
    o = r.json()  # 10 × 90 − 50 = 850 → IVA 136 → 986
    assert (o["subtotal"], o["impuestos"], o["total"], o["comision"]) == ("850.00", "136.00", "986.00", "17.00")
    exagerado = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 1, descuento="101"))
    assert exagerado.status_code == 422


def test_validaciones_y_permisos_de_ventas(client, escenario, usuario_con_rol):
    p, c, h = escenario["p"], escenario["c"], escenario["h"]
    _, h_alm = usuario_con_rol("almacenista")
    _, h_ven = usuario_con_rol("vendedor")
    repetido = {"cliente_id": c["id"], "lineas": [{"producto_id": p["id"], "cantidad": 1}] * 2}
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=repetido).status_code == 422
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido({"id": str(uuid.uuid4())}, p, 1)).status_code == 422
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, {"id": str(uuid.uuid4())}, 1)).status_code == 422
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 0)).status_code == 422
    ayer = (hoy() - timedelta(days=1)).isoformat()
    assert client.post(f"{API}/ventas/cotizaciones", headers=h, json={**pedido(c, p, 1), "vigencia": ayer}).status_code == 422
    assert client.post(f"{API}/ventas/ordenes", headers=h_alm, json=pedido(c, p, 1)).status_code == 403
    assert client.post(f"{API}/ventas/ordenes", json=pedido(c, p, 1)).status_code == 401
    assert client.get(f"{API}/ventas/ordenes/{uuid.uuid4()}", headers=h).status_code == 404
    assert client.get(f"{API}/contabilidad/balanza", headers=h_ven).status_code == 403  # contabilidad es reservada
    inactivo = crear(client, h, "/clientes", {"nombre": "Baja", "limite_credito": "1000", "activo": False})
    assert client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(inactivo, p, 1)).status_code == 409


def test_cotizacion_vencida_no_se_convierte(client, escenario):
    p, c, h = escenario["p"], escenario["c"], escenario["h"]
    vigencia = (hoy() + timedelta(days=2)).isoformat()
    cot = client.post(f"{API}/ventas/cotizaciones", headers=h, json={**pedido(c, p, 1), "vigencia": vigencia}).json()
    with get_pool().connection() as conn:  # el tiempo pasa: la vigencia queda atrás
        conn.execute("update cotizacion set vigencia = %s where id = %s", [hoy() - timedelta(days=1), cot["id"]])
    r = client.post(f"{API}/ventas/cotizaciones/{cot['id']}/convertir", headers=h)
    assert r.status_code == 409 and "vencida" in r.json()["detail"]
    assert client.post(f"{API}/ventas/cotizaciones/marcar-vencidas", headers=h).json()["vencidas"] >= 1
    assert client.get(f"{API}/ventas/cotizaciones/{cot['id']}", headers=h).json()["estado"] == "vencida"


# ------------------------- compras → contabilidad -------------------------
def test_recepcion_genera_cuenta_por_pagar_y_poliza(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo), nuevo_almacen(client, h, prefijo)
    prov = crear(client, h, "/proveedores", {"nombre": f"Prov {prefijo}", "condiciones_pago": "45 días"})
    antes = saldos(client, h)

    orden = crear(client, h, "/compras/ordenes", {
        "proveedor_id": prov["id"], "lineas": [{"producto_id": p["id"], "cantidad": 100, "precio_unitario": "10"}]})
    client.post(f"{API}/compras/ordenes/{orden['id']}/aprobar", headers=h)
    recibir = lambda n, estado="bueno": client.post(f"{API}/compras/ordenes/{orden['id']}/recepciones", headers=h, json={
        "almacen_id": a["id"], "lineas": [{"detalle_oc_id": orden["lineas"][0]["id"], "cantidad_recibida": n, "estado_item": estado}]})

    # lo dañado no se contabiliza ni genera deuda
    assert recibir(5, "danado").status_code == 201
    assert total(client, h, "/contabilidad/cuentas-por-pagar", proveedor_id=prov["id"]) == 0
    assert cambios(client, h, antes) == {}

    r = recibir(95)
    assert r.status_code == 201, r.text
    cxp = client.get(f"{API}/contabilidad/cuentas-por-pagar", params={"proveedor_id": prov["id"]}, headers=h).json()
    assert cxp["total"] == 1
    cuenta = cxp["items"][0]  # 95 × 10 = 950 + 152 de IVA
    assert cuenta["monto"] == "1102.00" and cuenta["saldo"] == "1102.00" and cuenta["vencida"] is False
    assert cuenta["vencimiento"] == (hoy() + timedelta(days=45)).isoformat()
    assert cambios(client, h, antes) == {"115": D("950"), "118": D("152"), "201": D("1102")}

    # devolución de 5 piezas buenas: baja la deuda (50 + 8 de IVA)
    linea = r.json()["recepciones"][-1]["lineas"][0]["id"]
    d = client.post(f"{API}/compras/devoluciones", headers=h,
                    json={"detalle_recepcion_id": linea, "cantidad": 5, "motivo": "Defecto de fábrica"})
    assert d.status_code == 201, d.text
    cuenta = client.get(f"{API}/contabilidad/cuentas-por-pagar/{cuenta['id']}", headers=h).json()
    assert cuenta["monto"] == "1044.00"
    assert cambios(client, h, antes) == {"115": D("900"), "118": D("144"), "201": D("1044")}

    # pago al proveedor
    pagar = lambda m: client.post(f"{API}/contabilidad/cuentas-por-pagar/{cuenta['id']}/pagos", headers=h,
                                  json={"monto": m, "medio": "transferencia"})
    assert pagar("1000").json()["saldo_restante"] == "44.00"
    assert pagar("100").status_code == 409
    assert pagar("44").json()["saldo_restante"] == "0.00"
    assert pagar("1").status_code == 409
    assert cambios(client, h, antes) == {"115": D("900"), "118": D("144"), "102": D("-1044")}
    assert client.get(f"{API}/contabilidad/balanza", headers=h).json()["cuadra"] is True


# ------------------------- contabilidad -------------------------
def asiento(client, h, lineas, **extra):
    return client.post(f"{API}/contabilidad/asientos", headers=h,
                       json={"descripcion": "Asiento de prueba", "lineas": lineas, **extra})


def test_asientos_manuales_y_libro_mayor(client, admin, usuario_con_rol):
    _, h = admin
    _, h_con = usuario_con_rol("contador")
    _, h_ven = usuario_con_rol("vendedor")
    antes = saldos(client, h)

    cuadrado = [{"cuenta": "102", "debe": "250"}, {"cuenta": "401", "haber": "250"}]
    r = asiento(client, h_con, cuadrado, referencia="PRUEBA")
    assert r.status_code == 201, r.text
    assert r.json()["numero"].startswith("AS-") and r.json()["total"] == "250.00" and len(r.json()["lineas"]) == 2
    assert cambios(client, h, antes) == {"102": D("250"), "401": D("250")}

    descuadrado = asiento(client, h_con, [{"cuenta": "102", "debe": "100"}, {"cuenta": "401", "haber": "90"}])
    assert descuadrado.status_code == 422 and "descuadrado" in descuadrado.json()["detail"]
    assert asiento(client, h_con, [{"cuenta": "102", "debe": "1"}, {"cuenta": "999", "haber": "1"}]).status_code == 422
    assert asiento(client, h_con, cuadrado, fecha="2999-01-01").status_code == 422
    assert asiento(client, h_ven, cuadrado).status_code == 403
    assert cambios(client, h, antes) == {"102": D("250"), "401": D("250")}  # lo inválido no dejó rastro

    m = client.get(f"{API}/contabilidad/mayor", params={"cuenta": "102", "desde": hoy().isoformat()}, headers=h).json()
    assert m["movimientos"][-1]["descripcion"] == "Asiento de prueba" and m["movimientos"][-1]["debe"] == "250.00"
    assert D(m["movimientos"][-1]["saldo"]) == D(m["saldo_final"])
    assert client.get(f"{API}/contabilidad/mayor", params={"cuenta": "98765"}, headers=h).status_code == 404

    e = client.get(f"{API}/contabilidad/estados-financieros", headers=h).json()
    assert e["balance_general"]["cuadra"] is True
    assert client.get(f"{API}/contabilidad/asientos", params={"q": "PRUEBA"}, headers=h).json()["total"] >= 1


def test_periodo_cerrado_no_admite_asientos(client, admin):
    _, h = admin
    dia = date(random.randint(1950, 1999), random.randint(1, 12), random.randint(1, 28))
    with get_pool().connection() as conn:
        pid = conn.execute("insert into periodo (nombre, inicio, fin) values (%s, %s, %s) returning id",
                           [f"T-{uuid.uuid4().hex[:10]}", dia, dia]).fetchone()["id"]
    cuadrado = [{"cuenta": "102", "debe": "5"}, {"cuenta": "401", "haber": "5"}]
    assert asiento(client, h, cuadrado, fecha=dia.isoformat()).status_code == 201
    assert client.post(f"{API}/contabilidad/periodos/{pid}/cerrar", headers=h).json()["cerrado"] is True
    assert client.post(f"{API}/contabilidad/periodos/{pid}/cerrar", headers=h).status_code == 409
    r = asiento(client, h, cuadrado, fecha=dia.isoformat())
    assert r.status_code == 409 and "cerrado" in r.json()["detail"].lower()


def test_plan_de_cuentas_y_presupuestos(client, admin, prefijo):
    _, h = admin
    codigo = "9" + "".join(random.choices("0123456789", k=6))
    cuenta = {"codigo": codigo, "nombre": f"Cuenta {prefijo}", "tipo": "gasto", "naturaleza": "deudora"}
    r = client.post(f"{API}/contabilidad/cuentas", headers=h, json=cuenta)
    assert r.status_code == 201, r.text
    assert client.post(f"{API}/contabilidad/cuentas", headers=h, json=cuenta).status_code == 409  # código repetido
    assert client.post(f"{API}/contabilidad/cuentas", headers=h, json={**cuenta, "naturaleza": "acreedora"}).status_code == 422
    assert client.delete(f"{API}/contabilidad/cuentas/{r.json()['id']}", headers=h).status_code == 204

    depto = crear(client, h, "/departamentos", {"nombre": f"Depto {prefijo}"})
    pres = {"departamento_id": depto["id"], "ejercicio": 2026, "monto": "50000"}
    assert client.post(f"{API}/contabilidad/presupuestos", headers=h, json=pres).status_code == 201
    assert client.post(f"{API}/contabilidad/presupuestos", headers=h, json=pres).status_code == 409  # uno por ejercicio
    assert client.post(f"{API}/contabilidad/presupuestos", headers=h, json={**pres, "monto": "-1"}).status_code == 422
