"""Pruebas de integración de Compras e Inventario (flujos de negocio completos).

Requieren TEST_DATABASE_URL (base de PRUEBA con 01_schema.sql y 03_compras_inventario.sql).
Los movimientos de inventario no se pueden borrar (es una regla del sistema), así que los
datos de estas pruebas quedan en la base de prueba.
"""
import os
import uuid

import pytest

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="Define TEST_DATABASE_URL para correr estas pruebas"
)

API = "/api/v1"


def crear(client, h, ruta, datos):
    r = client.post(f"{API}{ruta}", json=datos, headers=h)
    assert r.status_code in (200, 201), r.text
    return r.json()


def nuevo_producto(client, h, prefijo, n=1, **extra):
    datos = {"sku": f"{prefijo}-{n}", "nombre": f"Producto {prefijo} {n}", "categoria": "Cat", "linea": "L",
             "precio": "100", "costo": "50", **extra}
    return crear(client, h, "/productos", datos)


def nuevo_almacen(client, h, prefijo):
    return crear(client, h, "/almacenes", {"codigo": f"{prefijo}-A", "ubicacion": "Bodega de prueba"})


def nuevo_proveedor(client, h, prefijo):
    return crear(client, h, "/proveedores", {"nombre": f"Proveedor {prefijo}"})


def mover(client, h, producto, almacen, tipo, cantidad, referencia=None):
    return client.post(f"{API}/inventario/movimientos", headers=h, json={
        "producto_id": producto["id"], "almacen_id": almacen["id"], "tipo": tipo,
        "cantidad": cantidad, "referencia": referencia})


def existencia(client, h, producto):
    r = client.get(f"{API}/inventario/existencias", params={"q": producto["sku"]}, headers=h).json()
    return r["items"][0]["existencia"]


def total(client, h, ruta, **params):
    return client.get(f"{API}{ruta}", params=params, headers=h).json()["total"]


# ------------------------- inventario -------------------------
def test_movimientos_y_reglas_de_existencia(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo), nuevo_almacen(client, h, prefijo)
    assert mover(client, h, p, a, "entrada", 15).status_code == 201
    assert existencia(client, h, p) == 15
    sin_stock = mover(client, h, p, a, "salida", 100)
    assert sin_stock.status_code == 409 and "Stock insuficiente" in sin_stock.json()["detail"]
    assert mover(client, h, p, a, "ajuste_salida", 2).status_code == 422  # sin motivo
    assert mover(client, h, p, a, "ajuste_salida", 2, "Merma por humedad").status_code == 201
    assert existencia(client, h, p) == 13
    historial = client.get(f"{API}/inventario/movimientos", params={"producto_id": p["id"]}, headers=h).json()
    assert historial["total"] == 2


def test_stock_bajo_genera_requisicion_y_alerta_sin_duplicar(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, punto_reorden=10), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 15)
    assert total(client, h, "/compras/requisiciones", producto_id=p["id"]) == 0
    mover(client, h, p, a, "salida", 8)  # quedan 7 < 10
    reqs = client.get(f"{API}/compras/requisiciones", params={"producto_id": p["id"]}, headers=h).json()
    assert reqs["total"] == 1 and reqs["items"][0]["cantidad_sugerida"] == 13 and reqs["items"][0]["estado"] == "pendiente"
    assert total(client, h, "/inventario/alertas", producto_id=p["id"], atendida="false") == 1
    mover(client, h, p, a, "salida", 1)  # sigue bajo: no se duplica nada
    assert total(client, h, "/compras/requisiciones", producto_id=p["id"]) == 1
    assert total(client, h, "/inventario/alertas", producto_id=p["id"], atendida="false") == 1
    mover(client, h, p, a, "entrada", 20)  # se recupera: la alerta se cierra
    assert total(client, h, "/inventario/alertas", producto_id=p["id"], atendida="false") == 0


def test_generar_requisiciones_automaticas(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, punto_reorden=5), nuevo_almacen(client, h, prefijo)
    r = client.post(f"{API}/compras/requisiciones/generar-automaticas", headers=h)
    assert r.status_code == 200
    mios = [x for x in r.json()["requisiciones_pendientes"] if x["producto_id"] == p["id"]]
    assert len(mios) == 1 and mios[0]["cantidad_sugerida"] == 10
    r2 = client.post(f"{API}/compras/requisiciones/generar-automaticas", headers=h).json()
    assert len([x for x in r2["requisiciones_pendientes"] if x["producto_id"] == p["id"]]) == 1


def test_conteo_ciclico_ajusta_el_inventario(client, admin, prefijo):
    _, h = admin
    p1, p2 = nuevo_producto(client, h, prefijo, 1), nuevo_producto(client, h, prefijo, 2)
    a = nuevo_almacen(client, h, prefijo)
    mover(client, h, p1, a, "entrada", 10)
    conteo = crear(client, h, "/inventario/conteos", {"almacen_id": a["id"], "lineas": [
        {"producto_id": p1["id"], "stock_fisico": 7}, {"producto_id": p2["id"], "stock_fisico": 2}]})
    difs = {l["producto_id"]: l["diferencia"] for l in conteo["lineas"]}
    assert difs == {p1["id"]: -3, p2["id"]: 2} and conteo["estado"] == "abierto"
    assert existencia(client, h, p1) == 10  # aún no se aplica
    aplicado = client.post(f"{API}/inventario/conteos/{conteo['id']}/aplicar", headers=h)
    assert aplicado.status_code == 200 and aplicado.json()["estado"] == "aplicado"
    assert existencia(client, h, p1) == 7 and existencia(client, h, p2) == 2
    assert client.post(f"{API}/inventario/conteos/{conteo['id']}/aplicar", headers=h).status_code == 409


def test_analisis_abc_y_rotacion(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, costo="50"), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 20)
    mover(client, h, p, a, "salida", 5)
    filas = client.get(f"{API}/inventario/analisis", params={"dias": 30}, headers=h).json()
    mia = next(f for f in filas if f["sku"] == p["sku"])
    assert mia["unidades_salidas"] == 5 and mia["valor_consumo"] == "250.00" and mia["existencia"] == 15
    assert mia["rotacion"] == "0.33" and mia["clase"] in ("A", "B", "C")
    assert client.get(f"{API}/inventario/analisis", params={"dias": 0}, headers=h).status_code == 422


# ------------------------- compras -------------------------
def test_flujo_completo_de_compra(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_alm = usuario_con_rol("almacenista")
    p, a, prov = nuevo_producto(client, h, prefijo, costo="50"), nuevo_almacen(client, h, prefijo), nuevo_proveedor(client, h, prefijo)

    orden = crear(client, h, "/compras/ordenes", {"proveedor_id": prov["id"], "lineas": [{"producto_id": p["id"], "cantidad": 10}]})
    oc = f"{API}/compras/ordenes/{orden['id']}"
    linea = orden["lineas"][0]
    assert orden["folio"].startswith("OC-") and orden["estado"] == "emitida"
    assert linea["precio_unitario"] == "50.00" and orden["total"] == "500.00" and linea["pendiente"] == 10

    recibir = lambda lineas, hh=h: client.post(f"{oc}/recepciones", headers=hh, json={"almacen_id": a["id"], "lineas": lineas})
    ok = lambda n, estado="bueno": {"detalle_oc_id": linea["id"], "cantidad_recibida": n, "estado_item": estado}

    assert recibir([ok(1)]).status_code == 409  # todavía no está aprobada
    assert client.post(f"{oc}/aprobar", headers=h_alm).status_code == 403  # el almacenista no aprueba
    assert client.post(f"{oc}/aprobar", headers=h).json()["estado"] == "aprobada"
    assert client.post(f"{oc}/aprobar", headers=h).status_code == 409

    r = recibir([ok(4)], h_alm)
    assert r.status_code == 201 and r.json()["estado"] == "parcial" and existencia(client, h, p) == 4
    exceso = recibir([ok(7)])
    assert exceso.status_code == 422 and "pendientes" in exceso.json()["detail"]

    r = recibir([ok(2, "danado")])  # lo dañado no entra al inventario y se devuelve
    assert r.status_code == 201 and r.json()["estado"] == "parcial"
    assert r.json()["recepciones"][1]["estado"] == "con_diferencias" and existencia(client, h, p) == 4
    linea_danada = r.json()["recepciones"][1]["lineas"][0]["id"]
    assert total(client, h, "/compras/devoluciones", detalle_recepcion_id=linea_danada) == 1

    r = recibir([ok(6)])
    assert r.json()["estado"] == "recibida" and existencia(client, h, p) == 10
    assert r.json()["lineas"][0]["pendiente"] == 0
    linea_buena = r.json()["recepciones"][2]["lineas"][0]["id"]

    dev = lambda det, n: client.post(f"{API}/compras/devoluciones", headers=h,
                                     json={"detalle_recepcion_id": det, "cantidad": n, "motivo": "Falla de fábrica"})
    assert dev(linea_buena, 3).status_code == 201 and existencia(client, h, p) == 7
    assert dev(linea_buena, 4).status_code == 422  # solo quedaban 3 por devolver
    assert dev(linea_danada, 1).status_code == 409  # ya se había devuelto al rechazarla

    assert client.post(f"{oc}/cancelar", headers=h).status_code == 409  # ya recibida
    precios = client.get(f"{API}/compras/historial-precios", params={"proveedor_id": prov["id"]}, headers=h).json()
    assert precios["total"] == 1 and precios["items"][0]["precio"] == "50.00"
    d = client.get(f"{API}/compras/proveedores/{prov['id']}/desempeno", headers=h).json()
    assert (d["ordenes"], d["unidades_pedidas"], d["unidades_aceptadas"], d["unidades_rechazadas"]) == (1, 10, 10, 2)
    assert d["cumplimiento_pct"] == "100.0" and d["rechazo_pct"] == "16.7"


def test_orden_desde_requisicion_y_cancelacion(client, admin, prefijo):
    _, h = admin
    p, p2 = nuevo_producto(client, h, prefijo, 1), nuevo_producto(client, h, prefijo, 2)
    prov = nuevo_proveedor(client, h, prefijo)
    req = crear(client, h, "/compras/requisiciones", {"producto_id": p["id"], "cantidad_sugerida": 20})
    dup = client.post(f"{API}/compras/requisiciones", headers=h, json={"producto_id": p["id"], "cantidad_sugerida": 5})
    assert dup.status_code == 409

    sin_producto = client.post(f"{API}/compras/ordenes", headers=h, json={
        "proveedor_id": prov["id"], "requisicion_id": req["id"], "lineas": [{"producto_id": p2["id"], "cantidad": 1}]})
    assert sin_producto.status_code == 422

    datos = {"proveedor_id": prov["id"], "requisicion_id": req["id"],
             "lineas": [{"producto_id": p["id"], "cantidad": 20, "precio_unitario": "45.50"}]}
    orden = crear(client, h, "/compras/ordenes", datos)
    assert client.get(f"{API}/compras/requisiciones/{req['id']}", headers=h).json()["estado"] == "ordenada"
    assert client.post(f"{API}/compras/ordenes", headers=h, json=datos).status_code == 409  # requisición ya usada

    assert client.post(f"{API}/compras/ordenes/{orden['id']}/aprobar", headers=h).status_code == 200
    cancelada = client.post(f"{API}/compras/ordenes/{orden['id']}/cancelar", headers=h)
    assert cancelada.status_code == 200 and cancelada.json()["estado"] == "cancelada"
    assert client.post(f"{API}/compras/ordenes/{orden['id']}/aprobar", headers=h).status_code == 409

    nueva = crear(client, h, "/compras/ordenes", {"proveedor_id": prov["id"], "lineas": [{"producto_id": p["id"], "cantidad": 1}]})
    assert nueva["lineas"][0]["precio_unitario"] == "45.50"  # reutiliza el último precio pactado
    req2 = crear(client, h, "/compras/requisiciones", {"producto_id": p2["id"], "cantidad_sugerida": 3})
    assert client.post(f"{API}/compras/requisiciones/{req2['id']}/cancelar", headers=h).json()["estado"] == "cancelada"
    assert client.post(f"{API}/compras/requisiciones/{req2['id']}/cancelar", headers=h).status_code == 409


def test_validaciones_y_permisos_de_compras(client, admin, vendedor, prefijo):
    _, h = admin
    _, hv = vendedor
    p, prov = nuevo_producto(client, h, prefijo), nuevo_proveedor(client, h, prefijo)
    base = {"proveedor_id": prov["id"], "lineas": [{"producto_id": p["id"], "cantidad": 1}]}
    assert client.post(f"{API}/compras/ordenes", headers=hv, json=base).status_code == 403
    assert client.get(f"{API}/compras/ordenes", headers=hv).status_code == 200
    assert client.post(f"{API}/compras/ordenes", headers=h, json={**base, "lineas": []}).status_code == 422
    repetido = {**base, "lineas": base["lineas"] * 2}
    assert client.post(f"{API}/compras/ordenes", headers=h, json=repetido).status_code == 422
    assert client.post(f"{API}/compras/ordenes", headers=h, json={**base, "proveedor_id": str(uuid.uuid4())}).status_code == 422
    fantasma = {**base, "lineas": [{"producto_id": str(uuid.uuid4()), "cantidad": 1}]}
    assert client.post(f"{API}/compras/ordenes", headers=h, json=fantasma).status_code == 422
    assert client.get(f"{API}/compras/ordenes/{uuid.uuid4()}", headers=h).status_code == 404
    assert client.post(f"{API}/compras/devoluciones", headers=h, json={
        "detalle_recepcion_id": str(uuid.uuid4()), "cantidad": 1, "motivo": "Prueba"}).status_code == 404
