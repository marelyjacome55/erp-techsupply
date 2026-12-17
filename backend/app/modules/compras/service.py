"""Módulo Compras: operaciones de negocio (usan la base de datos)."""
from decimal import Decimal
from uuid import UUID

import psycopg

from app.components.events import publicar
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.core.folios import siguiente_folio
from app.modules.compras import reglas
from app.modules.compras.suscriptores import reabastecer_si_bajo
from app.modules.inventario.service import registrar_movimiento


# ---------------- requisiciones ----------------
def crear_requisicion(conn: psycopg.Connection, producto_id: UUID, cantidad: int) -> dict:
    prod = conn.execute("select activo from producto where id = %s", [producto_id]).fetchone()
    if prod is None or not prod["activo"]:
        raise ErrorDeNegocio("El producto no existe o está inactivo", 422)
    if conn.execute(
        "select 1 from requisicion where producto_id = %s and estado = 'pendiente'", [producto_id]
    ).fetchone():
        raise ErrorDeNegocio("Ya hay una requisición pendiente para este producto", 409)
    return conn.execute(
        "insert into requisicion (producto_id, cantidad_sugerida) values (%s, %s) returning *",
        [producto_id, cantidad],
    ).fetchone()


def cancelar_requisicion(conn: psycopg.Connection, requisicion_id: UUID) -> dict:
    fila = conn.execute("select * from requisicion where id = %s for update", [requisicion_id]).fetchone()
    if fila is None:
        raise NoEncontrado("Requisición no encontrada")
    if fila["estado"] != "pendiente":
        raise ErrorDeNegocio(f"La requisición está {fila['estado']}; solo se cancelan las pendientes", 409)
    return conn.execute(
        "update requisicion set estado = 'cancelada' where id = %s returning *", [requisicion_id]
    ).fetchone()


def generar_requisiciones_automaticas(conn: psycopg.Connection) -> dict:
    """Revisa todos los productos y crea requisición para los que están bajo su punto de reorden."""
    ids = [r["id"] for r in conn.execute("select id from v_stock_bajo").fetchall()]
    bajos = sum(1 for producto_id in ids if reabastecer_si_bajo(conn, producto_id))
    pendientes = conn.execute(
        "select * from requisicion where estado = 'pendiente' order by fecha, id"
    ).fetchall()
    return {"productos_bajo_minimo": bajos, "requisiciones_pendientes": pendientes}


# ---------------- órdenes de compra ----------------
def _datos_de_precio(conn, proveedor_id: UUID, producto_id: UUID) -> dict:
    fila = conn.execute(
        "select p.activo, p.costo, "
        "(select h.precio from historial_precio h where h.proveedor_id = %s and h.producto_id = p.id "
        " order by h.fecha desc, h.id desc limit 1) as ultimo "
        "from producto p where p.id = %s",
        [proveedor_id, producto_id],
    ).fetchone()
    if fila is None or not fila["activo"]:
        raise ErrorDeNegocio(f"El producto {producto_id} no existe o está inactivo", 422)
    return fila


def crear_orden(conn: psycopg.Connection, *, proveedor_id: UUID, requisicion_id: UUID | None, lineas: list[dict]) -> dict:
    prov = conn.execute("select activo from proveedor where id = %s", [proveedor_id]).fetchone()
    if prov is None:
        raise ErrorDeNegocio("El proveedor no existe", 422)
    if not prov["activo"]:
        raise ErrorDeNegocio("El proveedor está inactivo", 422)
    if requisicion_id:
        req = conn.execute("select * from requisicion where id = %s for update", [requisicion_id]).fetchone()
        if req is None:
            raise ErrorDeNegocio("La requisición no existe", 422)
        if req["estado"] != "pendiente":
            raise ErrorDeNegocio(f"La requisición está {req['estado']}", 409)
        if req["producto_id"] not in {l["producto_id"] for l in lineas}:
            raise ErrorDeNegocio("La orden debe incluir el producto de la requisición", 422)

    folio = siguiente_folio(conn, "OC", "seq_oc")
    orden = conn.execute(
        "insert into orden_compra (folio, proveedor_id, requisicion_id) values (%s, %s, %s) returning id",
        [folio, proveedor_id, requisicion_id],
    ).fetchone()
    for l in lineas:
        datos = _datos_de_precio(conn, proveedor_id, l["producto_id"])
        precio = l["precio_unitario"]
        if precio is None:
            precio = datos["ultimo"] if datos["ultimo"] is not None else datos["costo"]
        conn.execute(
            "insert into detalle_oc (orden_compra_id, producto_id, cantidad, precio_unitario) values (%s, %s, %s, %s)",
            [orden["id"], l["producto_id"], l["cantidad"], precio],
        )
        if datos["ultimo"] != precio:  # histórico de precios del proveedor
            conn.execute(
                "insert into historial_precio (proveedor_id, producto_id, precio) values (%s, %s, %s)",
                [proveedor_id, l["producto_id"], precio],
            )
    if requisicion_id:
        conn.execute("update requisicion set estado = 'ordenada' where id = %s", [requisicion_id])
    return detalle_orden(conn, orden["id"])


def detalle_orden(conn: psycopg.Connection, orden_id: UUID) -> dict:
    orden = conn.execute("select * from orden_compra where id = %s", [orden_id]).fetchone()
    if orden is None:
        raise NoEncontrado("Orden de compra no encontrada")
    lineas = conn.execute(
        "select d.id, d.producto_id, p.sku, p.nombre, d.cantidad, d.precio_unitario, "
        "d.cantidad * d.precio_unitario as subtotal, "
        "coalesce(sum(dr.cantidad_recibida) filter (where dr.estado_item <> 'danado'), 0)::int as aceptada "
        "from detalle_oc d join producto p on p.id = d.producto_id "
        "left join detalle_recepcion dr on dr.detalle_oc_id = d.id "
        "where d.orden_compra_id = %s group by d.id, p.id order by p.sku",
        [orden_id],
    ).fetchall()
    for l in lineas:
        l["pendiente"] = l["cantidad"] - l["aceptada"]
    recepciones = conn.execute(
        "select * from recepcion where orden_compra_id = %s order by fecha", [orden_id]
    ).fetchall()
    for r in recepciones:
        r["lineas"] = conn.execute(
            "select id, detalle_oc_id, cantidad_recibida, estado_item from detalle_recepcion "
            "where recepcion_id = %s order by id",
            [r["id"]],
        ).fetchall()
    orden["lineas"] = lineas
    orden["recepciones"] = recepciones
    orden["total"] = reglas.total_orden((l["cantidad"], l["precio_unitario"]) for l in lineas)
    return orden


def cambiar_estado_orden(conn: psycopg.Connection, orden_id: UUID, destino: str) -> dict:
    orden = conn.execute("select * from orden_compra where id = %s for update", [orden_id]).fetchone()
    if orden is None:
        raise NoEncontrado("Orden de compra no encontrada")
    if not reglas.puede_pasar(orden["estado"], destino):
        raise ErrorDeNegocio(f"Una orden '{orden['estado']}' no puede pasar a '{destino}'", 409)
    if destino == "cancelada" and conn.execute(
        "select 1 from recepcion where orden_compra_id = %s", [orden_id]
    ).fetchone():
        raise ErrorDeNegocio("La orden ya tiene recepciones registradas; no se puede cancelar", 409)
    conn.execute("update orden_compra set estado = %s where id = %s", [destino, orden_id])
    return detalle_orden(conn, orden_id)


# ---------------- recepción ----------------
def registrar_recepcion(
    conn: psycopg.Connection, orden_id: UUID, *, almacen_id: UUID, observaciones: str | None, lineas: list[dict]
) -> dict:
    orden = conn.execute("select * from orden_compra where id = %s for update", [orden_id]).fetchone()
    if orden is None:
        raise NoEncontrado("Orden de compra no encontrada")
    if orden["estado"] not in ("aprobada", "parcial"):
        raise ErrorDeNegocio(
            f"La orden está '{orden['estado']}'; solo se recibe contra órdenes aprobadas o parciales", 409
        )
    abiertas = conn.execute(
        "select d.id, d.producto_id, d.cantidad, d.precio_unitario, "
        "coalesce(sum(dr.cantidad_recibida) filter (where dr.estado_item <> 'danado'), 0)::int as aceptada "
        "from detalle_oc d left join detalle_recepcion dr on dr.detalle_oc_id = d.id "
        "where d.orden_compra_id = %s group by d.id",
        [orden_id],
    ).fetchall()
    por_id = {a["id"]: a for a in abiertas}
    errores = reglas.errores_recepcion(
        {i: a["cantidad"] - a["aceptada"] for i, a in por_id.items()},
        [(l["detalle_oc_id"], l["cantidad_recibida"]) for l in lineas],
    )
    if errores:
        raise ErrorDeNegocio("; ".join(errores), 422)

    hay_diferencias = any(l["estado_item"] != "bueno" for l in lineas)
    recepcion = conn.execute(
        "insert into recepcion (orden_compra_id, almacen_id, estado, observaciones) values (%s, %s, %s, %s) returning id",
        [orden_id, almacen_id, "con_diferencias" if hay_diferencias else "conforme", observaciones],
    ).fetchone()

    aceptado_total = Decimal(0)
    for l in lineas:
        base = por_id[l["detalle_oc_id"]]
        det = conn.execute(
            "insert into detalle_recepcion (recepcion_id, detalle_oc_id, cantidad_recibida, estado_item) "
            "values (%s, %s, %s, %s) returning id",
            [recepcion["id"], l["detalle_oc_id"], l["cantidad_recibida"], l["estado_item"]],
        ).fetchone()
        if l["estado_item"] == "danado":
            # Lo dañado se rechaza: no entra al inventario y queda registrado como devolución al proveedor
            conn.execute(
                "insert into devolucion_compra (detalle_recepcion_id, cantidad, motivo) values (%s, %s, %s)",
                [det["id"], l["cantidad_recibida"], "Rechazado en recepción: mercancía dañada"],
            )
        else:
            registrar_movimiento(
                conn, producto_id=base["producto_id"], almacen_id=almacen_id, tipo="entrada",
                cantidad=l["cantidad_recibida"], referencia=orden["folio"],
            )
            aceptado_total += Decimal(l["cantidad_recibida"]) * base["precio_unitario"]

    nuevas = conn.execute(
        "select d.cantidad, coalesce(sum(dr.cantidad_recibida) filter (where dr.estado_item <> 'danado'), 0)::int as aceptada "
        "from detalle_oc d left join detalle_recepcion dr on dr.detalle_oc_id = d.id "
        "where d.orden_compra_id = %s group by d.id",
        [orden_id],
    ).fetchall()
    estado = reglas.estado_orden(reglas.LineaOrden(n["cantidad"], n["aceptada"]) for n in nuevas)
    conn.execute("update orden_compra set estado = %s where id = %s", [estado, orden_id])

    # Contabilidad (cuentas por pagar) se suscribe a este evento
    publicar(
        "recepcion.registrada", conn, recepcion_id=recepcion["id"], orden_id=orden_id,
        folio=orden["folio"], proveedor_id=orden["proveedor_id"], monto=aceptado_total.quantize(Decimal("0.01")),
    )
    return detalle_orden(conn, orden_id)


# ---------------- devoluciones ----------------
def registrar_devolucion(conn: psycopg.Connection, *, detalle_recepcion_id: UUID, cantidad: int, motivo: str) -> dict:
    fila = conn.execute(
        "select dr.id, dr.cantidad_recibida, dr.estado_item, r.almacen_id, d.producto_id, d.precio_unitario, "
        "oc.folio, oc.proveedor_id "
        "from detalle_recepcion dr join recepcion r on r.id = dr.recepcion_id "
        "join detalle_oc d on d.id = dr.detalle_oc_id join orden_compra oc on oc.id = d.orden_compra_id "
        "where dr.id = %s for update of dr",
        [detalle_recepcion_id],
    ).fetchone()
    if fila is None:
        raise NoEncontrado("La línea de recepción no existe")
    if fila["estado_item"] == "danado":
        raise ErrorDeNegocio("Esas piezas ya se devolvieron al proveedor al rechazarlas en la recepción", 409)
    devuelto = conn.execute(
        "select coalesce(sum(cantidad), 0)::int as n from devolucion_compra where detalle_recepcion_id = %s",
        [detalle_recepcion_id],
    ).fetchone()["n"]
    disponible = fila["cantidad_recibida"] - devuelto
    if cantidad > disponible:
        raise ErrorDeNegocio(f"Solo se pueden devolver {disponible} piezas de esta línea", 422)
    devolucion = conn.execute(
        "insert into devolucion_compra (detalle_recepcion_id, cantidad, motivo) values (%s, %s, %s) returning *",
        [detalle_recepcion_id, cantidad, motivo],
    ).fetchone()
    registrar_movimiento(
        conn, producto_id=fila["producto_id"], almacen_id=fila["almacen_id"], tipo="salida",
        cantidad=cantidad, referencia=f"Devolución {fila['folio']}",
    )
    publicar(
        "devolucion.registrada", conn, devolucion_id=devolucion["id"], folio=fila["folio"],
        proveedor_id=fila["proveedor_id"], monto=(Decimal(cantidad) * fila["precio_unitario"]).quantize(Decimal("0.01")),
    )
    return devolucion


# ---------------- control de proveedores ----------------
def desempeno_proveedor(conn: psycopg.Connection, proveedor_id: UUID) -> dict:
    if conn.execute("select 1 from proveedor where id = %s", [proveedor_id]).fetchone() is None:
        raise NoEncontrado("Proveedor no encontrado")
    f = conn.execute(
        "with lineas as ("
        "  select d.id, d.cantidad, oc.id as oc_id from detalle_oc d join orden_compra oc on oc.id = d.orden_compra_id "
        "  where oc.proveedor_id = %s and oc.estado <> 'cancelada'), "
        "rec as ("
        "  select detalle_oc_id, "
        "    sum(cantidad_recibida) filter (where estado_item <> 'danado') as aceptadas, "
        "    sum(cantidad_recibida) filter (where estado_item = 'danado') as rechazadas "
        "  from detalle_recepcion group by detalle_oc_id) "
        "select count(distinct l.oc_id)::int as ordenes, coalesce(sum(l.cantidad), 0)::int as pedidas, "
        "  coalesce(sum(r.aceptadas), 0)::int as aceptadas, coalesce(sum(r.rechazadas), 0)::int as rechazadas "
        "from lineas l left join rec r on r.detalle_oc_id = l.id",
        [proveedor_id],
    ).fetchone()
    return {
        "proveedor_id": proveedor_id,
        "ordenes": f["ordenes"],
        "unidades_pedidas": f["pedidas"],
        "unidades_aceptadas": f["aceptadas"],
        "unidades_rechazadas": f["rechazadas"],
        "cumplimiento_pct": reglas.porcentaje(f["aceptadas"], f["pedidas"]),
        "rechazo_pct": reglas.porcentaje(f["rechazadas"], f["aceptadas"] + f["rechazadas"]),
    }
