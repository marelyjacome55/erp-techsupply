"""Módulo Ventas: operaciones de negocio (usan la base de datos)."""
from datetime import date
from decimal import Decimal
from uuid import UUID

import psycopg

from app.components.events import publicar
from app.core.dinero import CERO, iva
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.core.folios import siguiente_folio
from app.modules.inventario.service import registrar_movimiento
from app.modules.ventas import reglas
from app.core.fechas import hoy


# ----- utilidades -----
def _cliente(conn: psycopg.Connection, cliente_id: UUID, *, bloquear: bool = False) -> dict:
    fila = conn.execute(
        f"select * from cliente where id = %s{' for update' if bloquear else ''}", [cliente_id]
    ).fetchone()
    if fila is None:
        raise ErrorDeNegocio("El cliente no existe", 422)
    if not fila["activo"]:
        raise ErrorDeNegocio("El cliente está dado de baja", 409)
    return fila


def _productos(conn: psycopg.Connection, lineas: list[dict]) -> dict:
    ids = [l["producto_id"] for l in lineas]
    filas = conn.execute("select id, sku, nombre, precio, costo, activo from producto where id = any(%s)", [ids]).fetchall()
    por_id = {f["id"]: f for f in filas}
    for i in ids:
        if i not in por_id:
            raise ErrorDeNegocio("Un producto de la venta no existe", 422)
        if not por_id[i]["activo"]:
            raise ErrorDeNegocio(f"El producto {por_id[i]['sku']} está dado de baja", 409)
    return por_id


def _con_precio(lineas: list[dict], productos: dict) -> list[dict]:
    """Completa el precio de lista y valida que el descuento no supere el importe."""
    salida = []
    for l in lineas:
        precio = l.get("precio_unitario")
        precio = productos[l["producto_id"]]["precio"] if precio is None else precio
        descuento = l.get("descuento") or CERO
        if descuento > precio * l["cantidad"]:
            raise ErrorDeNegocio(f"El descuento de {productos[l['producto_id']]['sku']} supera su importe", 422)
        salida.append({**l, "precio_unitario": precio, "descuento": descuento})
    return salida


def _con_totales(fila: dict, lineas: list[dict]) -> dict:
    fila["subtotal"], fila["impuestos"], fila["total"] = reglas.totales(lineas)
    return fila


def _reservar(conn: psycopg.Connection, producto: dict, cantidad: int) -> UUID:
    """Aparta existencia en el almacén con más disponible. Devuelve el almacén."""
    fila = conn.execute(
        "update stock set reservado = reservado + %s where id = ("
        "  select id from stock where producto_id = %s and cantidad - reservado >= %s "
        "  order by cantidad - reservado desc limit 1 for update) returning almacen_id",
        [cantidad, producto["id"], cantidad],
    ).fetchone()
    if fila is None:
        raise ErrorDeNegocio(f"Stock insuficiente de {producto['sku']} para apartar {cantidad} piezas", 409)
    return fila["almacen_id"]


def _liberar(conn: psycopg.Connection, producto_id: UUID, almacen_id: UUID, cantidad: int) -> None:
    conn.execute(
        "update stock set reservado = greatest(reservado - %s, 0) where producto_id = %s and almacen_id = %s",
        [cantidad, producto_id, almacen_id],
    )
    publicar("stock.cambiado", conn, producto_id=producto_id, almacen_id=almacen_id, tipo="liberacion")


# ----- crédito -----
def credito_cliente(conn: psycopg.Connection, cliente_id: UUID) -> dict:
    c = conn.execute("select id, nombre, limite_credito from cliente where id = %s", [cliente_id]).fetchone()
    if c is None:
        raise NoEncontrado("Cliente no encontrado")
    facturado = conn.execute(
        "select coalesce(sum(saldo), 0) as s from v_factura where cliente_id = %s", [cliente_id]).fetchone()["s"]
    base = conn.execute(
        "select coalesce(sum(d.cantidad * d.precio_unitario - d.descuento), 0) as s from orden_venta o "
        "join detalle_ov d on d.orden_venta_id = o.id where o.cliente_id = %s and o.estado = 'confirmada'", [cliente_id]
    ).fetchone()["s"]
    pendiente = base + iva(base)
    adeudo = facturado + pendiente
    return {"cliente_id": c["id"], "cliente": c["nombre"], "limite_credito": c["limite_credito"],
            "saldo_facturado": facturado, "pendiente_de_facturar": pendiente, "adeudo_total": adeudo,
            "credito_disponible": c["limite_credito"] - adeudo}


# ----- cotizaciones -----
def detalle_cotizacion(conn: psycopg.Connection, cotizacion_id: UUID) -> dict:
    cot = conn.execute("select * from cotizacion where id = %s", [cotizacion_id]).fetchone()
    if cot is None:
        raise NoEncontrado("Cotización no encontrada")
    cot["lineas"] = conn.execute(
        "select d.id, d.producto_id, p.sku, p.nombre, d.cantidad, d.precio_unitario, "
        "d.cantidad * d.precio_unitario as subtotal from detalle_cotizacion d join producto p on p.id = d.producto_id "
        "where d.cotizacion_id = %s order by p.sku", [cotizacion_id]).fetchall()
    return _con_totales(cot, cot["lineas"])


def crear_cotizacion(conn: psycopg.Connection, cliente_id: UUID, vigencia: date, lineas: list[dict]) -> dict:
    _cliente(conn, cliente_id)
    if not reglas.cotizacion_vigente(vigencia, hoy()):
        raise ErrorDeNegocio("La vigencia no puede estar en el pasado", 422)
    lineas = _con_precio(lineas, _productos(conn, lineas))
    cot = conn.execute(
        "insert into cotizacion (folio, cliente_id, vigencia) values (%s, %s, %s) returning id",
        [siguiente_folio(conn, "CT", "seq_cotizacion"), cliente_id, vigencia]).fetchone()
    for l in lineas:
        conn.execute(
            "insert into detalle_cotizacion (cotizacion_id, producto_id, cantidad, precio_unitario) values (%s, %s, %s, %s)",
            [cot["id"], l["producto_id"], l["cantidad"], l["precio_unitario"]])
    return detalle_cotizacion(conn, cot["id"])


def marcar_vencidas(conn: psycopg.Connection) -> int:
    return conn.execute(
        "update cotizacion set estado = 'vencida' where estado = 'abierta' and vigencia < current_date"
    ).rowcount


def convertir_cotizacion(conn: psycopg.Connection, cotizacion_id: UUID, vendedor_id: UUID | None) -> dict:
    cot = conn.execute("select * from cotizacion where id = %s for update", [cotizacion_id]).fetchone()
    if cot is None:
        raise NoEncontrado("Cotización no encontrada")
    if cot["estado"] != "abierta":
        raise ErrorDeNegocio(f"La cotización está {cot['estado']}; solo se convierte una abierta", 409)
    if not reglas.cotizacion_vigente(cot["vigencia"], hoy()):
        raise ErrorDeNegocio("La cotización está vencida", 409)
    lineas = conn.execute(
        "select producto_id, cantidad, precio_unitario from detalle_cotizacion where cotizacion_id = %s", [cotizacion_id]
    ).fetchall()
    orden = crear_orden(conn, cot["cliente_id"], lineas, vendedor_id=vendedor_id, cotizacion_id=cotizacion_id)
    conn.execute("update cotizacion set estado = 'aceptada' where id = %s", [cotizacion_id])
    return orden


# ----- órdenes de venta -----
def detalle_orden(conn: psycopg.Connection, orden_id: UUID) -> dict:
    orden = conn.execute("select * from orden_venta where id = %s", [orden_id]).fetchone()
    if orden is None:
        raise NoEncontrado("Orden de venta no encontrada")
    lineas = conn.execute(
        "select d.id, d.producto_id, p.sku, p.nombre, d.cantidad, d.precio_unitario, d.descuento, d.almacen_id, "
        "d.cantidad * d.precio_unitario - d.descuento as subtotal from detalle_ov d join producto p on p.id = d.producto_id "
        "where d.orden_venta_id = %s order by p.sku", [orden_id]).fetchall()
    orden["lineas"] = lineas
    orden["factura"] = conn.execute("select * from v_factura where orden_venta_id = %s", [orden_id]).fetchone()
    orden["envio"] = conn.execute("select * from envio where orden_venta_id = %s", [orden_id]).fetchone()
    return _con_totales(orden, lineas)


def crear_orden(
    conn: psycopg.Connection, cliente_id: UUID, lineas: list[dict], *,
    vendedor_id: UUID | None = None, cotizacion_id: UUID | None = None,
) -> dict:
    cliente = _cliente(conn, cliente_id, bloquear=True)  # el candado evita que dos ventas rebasen el crédito a la vez
    productos = _productos(conn, lineas)
    lineas = _con_precio(lineas, productos)
    subtotal, impuestos, total = reglas.totales(lineas)

    credito = credito_cliente(conn, cliente_id)
    if reglas.supera_credito(cliente["limite_credito"], credito["adeudo_total"], total):
        raise ErrorDeNegocio(
            f"Límite de crédito excedido: límite {cliente['limite_credito']}, adeudo {credito['adeudo_total']}, "
            f"esta venta {total}", 409)

    orden = conn.execute(
        "insert into orden_venta (folio, cliente_id, cotizacion_id, vendedor_id, comision) values (%s, %s, %s, %s, %s) returning id",
        [siguiente_folio(conn, "OV", "seq_ov"), cliente_id, cotizacion_id, vendedor_id, reglas.comision(subtotal)],
    ).fetchone()
    for l in lineas:
        p = productos[l["producto_id"]]
        almacen_id = _reservar(conn, p, l["cantidad"])
        conn.execute(
            "insert into detalle_ov (orden_venta_id, producto_id, cantidad, precio_unitario, descuento, almacen_id, costo_unitario) "
            "values (%s, %s, %s, %s, %s, %s, %s)",
            [orden["id"], p["id"], l["cantidad"], l["precio_unitario"], l["descuento"], almacen_id, p["costo"]])
        publicar("stock.cambiado", conn, producto_id=p["id"], almacen_id=almacen_id, tipo="reserva")
    return detalle_orden(conn, orden["id"])


def _orden_bloqueada(conn: psycopg.Connection, orden_id: UUID) -> dict:
    orden = conn.execute("select * from orden_venta where id = %s for update", [orden_id]).fetchone()
    if orden is None:
        raise NoEncontrado("Orden de venta no encontrada")
    return orden


def _exigir(orden: dict, nuevo: str) -> None:
    if not reglas.puede_pasar(orden["estado"], nuevo):
        raise ErrorDeNegocio(f"La orden {orden['folio']} está {orden['estado']}; no puede pasar a {nuevo}", 409)


def cancelar_orden(conn: psycopg.Connection, orden_id: UUID) -> dict:
    orden = _orden_bloqueada(conn, orden_id)
    _exigir(orden, "cancelada")
    for d in conn.execute("select producto_id, almacen_id, cantidad from detalle_ov where orden_venta_id = %s", [orden_id]):
        _liberar(conn, d["producto_id"], d["almacen_id"], d["cantidad"])
    conn.execute("update orden_venta set estado = 'cancelada' where id = %s", [orden_id])
    return detalle_orden(conn, orden_id)


def facturar(conn: psycopg.Connection, orden_id: UUID) -> dict:
    orden = _orden_bloqueada(conn, orden_id)
    _exigir(orden, "facturada")
    lineas = conn.execute(
        "select cantidad, precio_unitario, descuento from detalle_ov where orden_venta_id = %s", [orden_id]).fetchall()
    subtotal, impuestos, total = reglas.totales(lineas)
    factura = conn.execute(
        "insert into factura (folio, orden_venta_id, subtotal, impuestos) values (%s, %s, %s, %s) returning id, folio",
        [siguiente_folio(conn, "FA", "seq_factura"), orden_id, subtotal, impuestos]).fetchone()
    conn.execute("update orden_venta set estado = 'facturada' where id = %s", [orden_id])
    publicar("venta.facturada", conn, factura_id=factura["id"], folio=factura["folio"], orden_id=orden_id,
             subtotal=subtotal, impuestos=impuestos, total=total)
    return detalle_orden(conn, orden_id)


# ----- envíos -----
def crear_envio(conn: psycopg.Connection, orden_id: UUID, ruta_id: UUID | None, guia: str | None) -> dict:
    orden = _orden_bloqueada(conn, orden_id)
    if orden["estado"] != "facturada":
        raise ErrorDeNegocio(f"Solo se prepara el envío de una orden facturada (ésta está {orden['estado']})", 409)
    if conn.execute("select 1 from envio where orden_venta_id = %s", [orden_id]).fetchone():
        raise ErrorDeNegocio("Esta orden ya tiene un envío", 409)
    if ruta_id is None:
        ruta_id = conn.execute("select ruta_id from cliente where id = %s", [orden["cliente_id"]]).fetchone()["ruta_id"]
    return conn.execute(
        "insert into envio (orden_venta_id, ruta_id, remision, guia) values (%s, %s, %s, %s) returning *",
        [orden_id, ruta_id, siguiente_folio(conn, "RM", "seq_remision"), guia]).fetchone()


def _envio_bloqueado(conn: psycopg.Connection, envio_id: UUID) -> dict:
    envio = conn.execute("select * from envio where id = %s for update", [envio_id]).fetchone()
    if envio is None:
        raise NoEncontrado("Envío no encontrado")
    return envio


def despachar_envio(conn: psycopg.Connection, envio_id: UUID) -> dict:
    """La mercancía sale del almacén: se libera la reserva y se registra la salida de inventario."""
    envio = _envio_bloqueado(conn, envio_id)
    if envio["estado"] != "preparado":
        raise ErrorDeNegocio(f"El envío ya está {envio['estado']}", 409)
    orden = _orden_bloqueada(conn, envio["orden_venta_id"])
    _exigir(orden, "enviada")
    costo = CERO
    for d in conn.execute(
        "select producto_id, almacen_id, cantidad, costo_unitario from detalle_ov where orden_venta_id = %s", [orden["id"]]
    ).fetchall():
        _liberar(conn, d["producto_id"], d["almacen_id"], d["cantidad"])  # primero se libera; luego sale
        registrar_movimiento(conn, producto_id=d["producto_id"], almacen_id=d["almacen_id"], tipo="salida",
                             cantidad=d["cantidad"], referencia=f"Remisión {envio['remision']}")
        costo += d["cantidad"] * d["costo_unitario"]
    conn.execute("update envio set estado = 'en_camino' where id = %s", [envio_id])
    conn.execute("update orden_venta set estado = 'enviada' where id = %s", [orden["id"]])
    publicar("venta.despachada", conn, orden_id=orden["id"], folio=orden["folio"], remision=envio["remision"], costo=costo)
    return conn.execute("select * from envio where id = %s", [envio_id]).fetchone()


def entregar_envio(conn: psycopg.Connection, envio_id: UUID) -> dict:
    envio = _envio_bloqueado(conn, envio_id)
    if envio["estado"] != "en_camino":
        raise ErrorDeNegocio(f"Solo se entrega un envío en camino (éste está {envio['estado']})", 409)
    orden = _orden_bloqueada(conn, envio["orden_venta_id"])
    _exigir(orden, "entregada")
    conn.execute("update envio set estado = 'entregado' where id = %s", [envio_id])
    conn.execute("update orden_venta set estado = 'entregada' where id = %s", [orden["id"]])
    return conn.execute("select * from envio where id = %s", [envio_id]).fetchone()


# ----- cobros -----
def registrar_pago(conn: psycopg.Connection, factura_id: UUID, monto: Decimal, medio: str) -> dict:
    if conn.execute("select 1 from factura where id = %s for update", [factura_id]).fetchone() is None:
        raise NoEncontrado("Factura no encontrada")
    factura = conn.execute("select folio, saldo from v_factura where id = %s", [factura_id]).fetchone()
    if factura["saldo"] <= 0:
        raise ErrorDeNegocio(f"La factura {factura['folio']} ya está pagada", 409)
    if monto > factura["saldo"]:
        raise ErrorDeNegocio(f"El pago ({monto}) excede el saldo pendiente ({factura['saldo']})", 409)
    pago = conn.execute(
        "insert into pago (factura_id, monto, medio) values (%s, %s, %s) returning *", [factura_id, monto, medio]).fetchone()
    publicar("pago.registrado", conn, pago_id=pago["id"], folio=factura["folio"], monto=monto, medio=medio)
    pago["saldo_restante"] = factura["saldo"] - monto
    return pago


def cuentas_por_cobrar(conn: psycopg.Connection) -> dict:
    filas = conn.execute(
        "select folio, cliente, fecha, saldo, (current_date - fecha) as dias from v_factura where saldo > 0 order by fecha"
    ).fetchall()
    cubetas = {"0-30": CERO, "31-60": CERO, "61-90": CERO, "90+": CERO}
    for f in filas:
        f["antiguedad"] = reglas.antiguedad(f["dias"])
        cubetas[f["antiguedad"]] += f["saldo"]
    return {"total": sum(cubetas.values(), CERO), "por_antiguedad": cubetas, "facturas": filas}
