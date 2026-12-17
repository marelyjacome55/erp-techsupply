"""Pruebas de integración de RR. HH. y Reportería.

Requieren TEST_DATABASE_URL (base de PRUEBA con los scripts 01 a 05).
"""
import os
import random
from datetime import date, timedelta
from decimal import Decimal as D

import pytest

from app.core.fechas import hoy
from tests.test_compras_inventario_integration import API, crear, mover, nuevo_almacen, nuevo_producto
from tests.test_ventas_contabilidad_integration import nuevo_cliente, pedido

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="Define TEST_DATABASE_URL para correr estas pruebas"
)


def nuevo_empleado(client, h, prefijo, salario="3000", contrato=None, n=1):
    depto = crear(client, h, "/departamentos", {"nombre": f"Depto {prefijo} {n}"})
    return crear(client, h, "/empleados", {
        "nombre": f"Empleado {prefijo} {n}", "puesto": "Analista", "departamento_id": depto["id"], "salario": salario,
        **({"fecha_contrato": contrato.isoformat()} if contrato else {})})


def periodo_pasado():
    return f"{random.randint(1995, 2019)}-{random.randint(1, 12):02d}"


def lunes_del_proximo_anio(semanas=0):
    d = date(hoy().year + 1, 3, 1)
    return d + timedelta(days=(7 - d.weekday()) % 7 + 7 * semanas)


def fila(datos, empleado):
    return next(f for f in datos["filas"] if f["empleado_id"] == empleado["id"])


# ------------------------- asistencia y nómina -------------------------
def test_nomina_con_faltas_genera_su_poliza(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_rrhh = usuario_con_rol("rrhh")
    periodo = periodo_pasado()
    anio, mes = int(periodo[:4]), int(periodo[5:])
    e = nuevo_empleado(client, h, prefijo, "3000", contrato=date(1990, 1, 1))
    for dia in (3, 4):  # dos faltas y un día presente
        r = client.post(f"{API}/rrhh/asistencia", headers=h_rrhh,
                        json={"empleado_id": e["id"], "fecha": date(anio, mes, dia).isoformat(), "estado": "falta"})
        assert r.status_code == 201, r.text
    client.post(f"{API}/rrhh/asistencia", headers=h_rrhh,
                json={"empleado_id": e["id"], "fecha": date(anio, mes, 5).isoformat(), "estado": "presente"})

    vista = client.get(f"{API}/rrhh/nomina-calculo", params={"periodo": periodo}, headers=h_rrhh).json()
    mia = fila(vista, e)
    assert (mia["faltas"], mia["sueldo"], mia["descuento_faltas"], mia["bruto"], mia["retenciones"], mia["neto"]) == (
        2, "3000.00", "200.00", "2800.00", "280.00", "2520.00")
    assert client.get(f"{API}/rrhh/nomina", params={"periodo": periodo, "empleado_id": e["id"]}, headers=h).json()["total"] == 0

    r = client.post(f"{API}/rrhh/nomina", headers=h_rrhh, json={"periodo": periodo})
    assert r.status_code == 201, r.text
    generada = r.json()
    recibo = client.get(f"{API}/rrhh/nomina", params={"periodo": periodo, "empleado_id": e["id"]}, headers=h).json()["items"][0]
    assert recibo["neto"] == "2520.00" and recibo["retenciones"] == "280.00" and recibo["asiento_id"]

    poliza = client.get(f"{API}/contabilidad/asientos/{recibo['asiento_id']}", headers=h).json()
    por_cuenta = {l["cuenta"]: l for l in poliza["lineas"]}
    assert poliza["referencia"] == f"NOMINA-{periodo}"
    assert por_cuenta["601"]["debe"] == generada["total_bruto"]
    assert por_cuenta["216"]["haber"] == generada["total_retenciones"] and por_cuenta["102"]["haber"] == generada["total_neto"]
    assert D(por_cuenta["601"]["debe"]) == D(por_cuenta["216"]["haber"]) + D(por_cuenta["102"]["haber"])

    repetida = client.post(f"{API}/rrhh/nomina", headers=h_rrhh, json={"periodo": periodo})
    assert repetida.status_code == 409 and "ya está generada" in repetida.json()["detail"]
    assert client.get(f"{API}/contabilidad/balanza", headers=h).json()["cuadra"] is True


def test_comisiones_de_ventas_entran_a_la_nomina(client, admin, prefijo):
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, precio="100", costo="50"), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 30)
    vendedor = nuevo_empleado(client, h, prefijo, "4000")
    c = nuevo_cliente(client, h, prefijo)
    r = client.post(f"{API}/ventas/ordenes", headers=h, json={**pedido(c, p, 10), "vendedor_id": vendedor["id"]})
    assert r.status_code == 201 and r.json()["comision"] == "20.00"
    sin_facturar = client.get(f"{API}/rrhh/nomina-calculo", params={"periodo": f"{hoy():%Y-%m}"}, headers=h).json()
    assert fila(sin_facturar, vendedor)["comisiones"] == "0.00"  # solo comisionan las ventas facturadas
    assert client.post(f"{API}/ventas/ordenes/{r.json()['id']}/facturar", headers=h).status_code == 200
    con = fila(client.get(f"{API}/rrhh/nomina-calculo", params={"periodo": f"{hoy():%Y-%m}"}, headers=h).json(), vendedor)
    assert (con["comisiones"], con["bruto"], con["retenciones"], con["neto"]) == ("20.00", "4020.00", "402.00", "3618.00")


def test_permisos_y_validaciones_de_nomina(client, admin, usuario_con_rol):
    _, h = admin
    _, h_ven = usuario_con_rol("vendedor")
    _, h_con = usuario_con_rol("contador")
    futuro = f"{hoy().year + 1}-01"
    assert client.post(f"{API}/rrhh/nomina", headers=h, json={"periodo": futuro}).status_code == 422
    assert client.post(f"{API}/rrhh/nomina", headers=h, json={"periodo": "2026-13"}).status_code == 422
    assert client.post(f"{API}/rrhh/nomina", headers=h_con, json={"periodo": periodo_pasado()}).status_code == 403
    assert client.get(f"{API}/rrhh/nomina-calculo", params={"periodo": "2026-12"}, headers=h_ven).status_code == 403
    assert client.get(f"{API}/rrhh/nomina-calculo", params={"periodo": "2026-12"}, headers=h_con).status_code == 200  # contador lee


def test_asistencia_y_resumen(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_rrhh = usuario_con_rol("rrhh")
    e = nuevo_empleado(client, h, prefijo)
    dia = hoy()
    registrar = lambda dia, estado: client.post(f"{API}/rrhh/asistencia", headers=h_rrhh, json={
        "empleado_id": e["id"], "fecha": dia.isoformat(), "estado": estado})
    assert registrar(dia, "presente").status_code == 201
    assert registrar(dia, "falta").status_code == 409  # un registro por empleado y día
    assert registrar(dia + timedelta(days=1), "presente").status_code == 422  # fecha futura
    assert registrar(dia - timedelta(days=1), "retardo").status_code in (201, 409)
    resumen = client.get(f"{API}/rrhh/asistencia-resumen", params={"periodo": f"{dia:%Y-%m}"}, headers=h_rrhh).json()
    mio = next(f for f in resumen if f["empleado_id"] == e["id"])
    assert mio["presentes"] >= 1 and mio["faltas"] == 0


# ------------------------- vacaciones -------------------------
def test_vacaciones_con_saldo_traslapes_y_aprobacion(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_rrhh = usuario_con_rol("rrhh")
    e = nuevo_empleado(client, h, prefijo, contrato=hoy() - timedelta(days=740))  # 2 años cumplidos → 14 días
    saldo = client.get(f"{API}/rrhh/empleados/{e['id']}/vacaciones", headers=h_rrhh).json()
    assert (saldo["anios_antiguedad"], saldo["dias_derecho"], saldo["dias_disponibles"]) == (2, 14, 14)

    pedir = lambda inicio, fin: client.post(f"{API}/rrhh/vacaciones", headers=h_rrhh, json={
        "empleado_id": e["id"], "inicio": inicio.isoformat(), "fin": fin.isoformat()})
    sem1, sem2, sem3 = lunes_del_proximo_anio(0), lunes_del_proximo_anio(1), lunes_del_proximo_anio(2)
    viernes = lambda lunes: lunes + timedelta(days=4)

    primera = pedir(sem1, viernes(sem1))
    assert primera.status_code == 201 and primera.json()["dias"] == 5 and primera.json()["aprobada"] is False
    traslape = pedir(sem1 + timedelta(days=2), viernes(sem2))
    assert traslape.status_code == 409 and "traslapa" in traslape.json()["detail"]
    exceso = pedir(sem2, viernes(sem3))  # 10 días hábiles, solo quedan 9
    assert exceso.status_code == 409 and "Solo quedan 9" in exceso.json()["detail"]
    segunda = pedir(sem2, viernes(sem2))
    assert segunda.status_code == 201
    anio = sem1.year
    saldo = client.get(f"{API}/rrhh/empleados/{e['id']}/vacaciones", params={"anio": anio}, headers=h_rrhh).json()
    assert (saldo["dias_pendientes"], saldo["dias_aprobados"], saldo["dias_disponibles"]) == (10, 0, 4)
    assert client.get(f"{API}/rrhh/empleados/{e['id']}/vacaciones", headers=h_rrhh).json()["dias_disponibles"] == 14  # año en curso

    aprobada = client.post(f"{API}/rrhh/vacaciones/{primera.json()['id']}/aprobar", headers=h_rrhh)
    assert aprobada.status_code == 200 and aprobada.json()["aprobada"] is True
    assert client.get(f"{API}/rrhh/empleados/{e['id']}/vacaciones", params={"anio": anio}, headers=h_rrhh).json()["dias_aprobados"] == 5
    assert client.post(f"{API}/rrhh/vacaciones/{primera.json()['id']}/aprobar", headers=h_rrhh).status_code == 409
    assert client.delete(f"{API}/rrhh/vacaciones/{primera.json()['id']}", headers=h_rrhh).status_code == 409  # ya aprobada
    assert client.delete(f"{API}/rrhh/vacaciones/{segunda.json()['id']}", headers=h_rrhh).status_code == 204
    assert client.get(f"{API}/rrhh/vacaciones", params={"empleado_id": e["id"]}, headers=h).json()["total"] == 1


def test_vacaciones_validaciones(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_rrhh = usuario_con_rol("rrhh")
    e = nuevo_empleado(client, h, prefijo)
    sabado = lunes_del_proximo_anio() + timedelta(days=5)
    pedir = lambda inicio, fin: client.post(f"{API}/rrhh/vacaciones", headers=h_rrhh, json={
        "empleado_id": e["id"], "inicio": inicio.isoformat(), "fin": fin.isoformat()})
    assert pedir(sabado, sabado + timedelta(days=1)).status_code == 422  # solo fin de semana
    ayer = hoy() - timedelta(days=1)
    assert pedir(ayer, ayer).status_code == 422  # en el pasado
    assert pedir(sabado + timedelta(days=2), sabado).status_code == 422  # fin antes de inicio
    assert pedir(date(hoy().year + 1, 12, 28), date(hoy().year + 2, 1, 3)).status_code == 422  # cruza de año
    fantasma = client.post(f"{API}/rrhh/vacaciones", headers=h_rrhh, json={
        "empleado_id": "00000000-0000-0000-0000-000000000000", "inicio": sabado.isoformat(), "fin": sabado.isoformat()})
    assert fantasma.status_code == 404
    _, h_ven = usuario_con_rol("vendedor")
    assert client.post(f"{API}/rrhh/vacaciones", headers=h_ven, json={}).status_code == 403


# ------------------------- reportes -------------------------
def test_reportes_en_json_csv_y_pdf(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_ven = usuario_con_rol("vendedor")
    p, a = nuevo_producto(client, h, prefijo, precio="100", costo="50"), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 30)
    c = nuevo_cliente(client, h, prefijo)
    orden = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(c, p, 10)).json()
    client.post(f"{API}/ventas/ordenes/{orden['id']}/facturar", headers=h)

    # rentabilidad: 10 × 100 = 1000 de ingreso, 500 de costo → 50 % de margen
    datos = client.get(f"{API}/reportes/rentabilidad", params={"desde": hoy().isoformat()}, headers=h).json()
    mio = next(x for x in datos["productos"] if x["sku"] == p["sku"])
    assert (mio["unidades"], mio["ingresos"], mio["costo"], mio["utilidad"], mio["margen_pct"]) == (
        10, "1000.00", "500.00", "500.00", "50.0")
    csv = client.get(f"{API}/reportes/rentabilidad", params={"formato": "csv"}, headers=h)
    assert csv.status_code == 200 and csv.headers["content-type"].startswith("text/csv")
    assert "attachment" in csv.headers["content-disposition"] and p["sku"] in csv.content.decode("utf-8-sig")
    assert csv.content.decode("utf-8-sig").splitlines()[0].startswith("SKU,Producto,Unidades")
    pdf = client.get(f"{API}/reportes/rentabilidad", params={"formato": "pdf"}, headers=h)
    assert pdf.headers["content-type"] == "application/pdf" and pdf.content.startswith(b"%PDF")

    for ruta, extra in [("rotacion", {}), ("cuentas-por-cobrar", {}), ("balanza", {}), ("nomina", {"periodo": "2026-12"})]:
        for formato, inicio in (("json", None), ("csv", b"\xef\xbb\xbf"), ("pdf", b"%PDF")):
            r = client.get(f"{API}/reportes/{ruta}", params={**extra, "formato": formato}, headers=h)
            assert r.status_code == 200, (ruta, formato, r.text)
            assert inicio is None or r.content.startswith(inicio), (ruta, formato)

    assert client.get(f"{API}/reportes/rentabilidad", params={"formato": "xml"}, headers=h).status_code == 422
    assert client.get(f"{API}/reportes/rentabilidad", params={"desde": "2026-12-31", "hasta": "2026-01-01"}, headers=h).status_code == 422
    assert client.get(f"{API}/reportes/rentabilidad", headers=h_ven).status_code == 403
    assert client.get(f"{API}/reportes/rentabilidad").status_code == 401


def test_tablero_de_indicadores(client, admin, usuario_con_rol, prefijo):
    _, h = admin
    _, h_ven = usuario_con_rol("vendedor")
    p, a = nuevo_producto(client, h, prefijo, precio="100", costo="50", punto_reorden=100), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 5)  # queda por debajo de su mínimo
    r = client.get(f"{API}/reportes/tablero", headers=h)
    assert r.status_code == 200, r.text
    t = r.json()
    for clave in ("ventas_mes", "por_cobrar", "por_pagar", "valor_inventario", "productos_bajo_minimo",
                  "alertas_abiertas", "ordenes_venta", "ordenes_compra", "resultado_mes", "mejores_productos"):
        assert clave in t, clave
    assert t["productos_bajo_minimo"] >= 1 and t["alertas_abiertas"] >= 1 and D(t["valor_inventario"]) >= D("250")
    assert set(t["resultado_mes"]) == {"ingresos", "gastos", "utilidad", "margen_operativo_pct"}
    assert client.get(f"{API}/reportes/tablero", headers=h_ven).status_code == 403


def test_las_fechas_usan_la_zona_horaria_de_la_empresa(client, admin, prefijo):
    """Regresión: la base de datos va en UTC; una venta de la noche no debe quedar fechada «mañana»."""
    _, h = admin
    p, a = nuevo_producto(client, h, prefijo, precio="100", costo="50"), nuevo_almacen(client, h, prefijo)
    mover(client, h, p, a, "entrada", 5)
    orden = client.post(f"{API}/ventas/ordenes", headers=h, json=pedido(nuevo_cliente(client, h, prefijo), p, 2)).json()
    assert orden["fecha"] == hoy().isoformat()
    facturada = client.post(f"{API}/ventas/ordenes/{orden['id']}/facturar", headers=h).json()
    assert facturada["factura"]["fecha"] == hoy().isoformat()
    dia = hoy().isoformat()
    r = client.get(f"{API}/reportes/rentabilidad", params={"desde": dia, "hasta": dia}, headers=h).json()
    assert p["sku"] in [x["sku"] for x in r["productos"]]  # la venta de hoy cuenta como de hoy
