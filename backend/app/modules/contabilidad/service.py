"""Módulo Contabilidad: operaciones de negocio (usan la base de datos)."""
import calendar
from datetime import date
from decimal import Decimal
from uuid import UUID

import psycopg

from app.core.dinero import CERO
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.core.folios import siguiente_folio
from app.modules.contabilidad import reglas
from app.core.fechas import hoy


def periodo_para(conn: psycopg.Connection, fecha: date) -> UUID:
    """Devuelve el periodo contable de la fecha; si no existe, crea el del mes."""
    fila = conn.execute("select id from periodo where %s between inicio and fin order by inicio limit 1", [fecha]).fetchone()
    if fila:
        return fila["id"]
    ultimo = calendar.monthrange(fecha.year, fecha.month)[1]
    return conn.execute(
        "insert into periodo (nombre, inicio, fin) values (%s, %s, %s) returning id",
        [f"{fecha:%Y-%m}", fecha.replace(day=1), fecha.replace(day=ultimo)],
    ).fetchone()["id"]


def registrar_asiento(
    conn: psycopg.Connection, descripcion: str, lineas: list[dict], *, fecha: date | None = None, referencia: str | None = None
) -> dict:
    """Crea una póliza. Las líneas traen el código de cuenta, debe y haber."""
    try:
        reglas.validar_asiento(lineas)
    except ValueError as exc:
        raise ErrorDeNegocio(str(exc), 422) from exc
    fecha = fecha or hoy()
    codigos = sorted({l["cuenta"] for l in lineas})
    cuentas = {c["codigo"]: c["id"] for c in conn.execute(
        "select id, codigo from plan_cuenta where codigo = any(%s)", [codigos]).fetchall()}
    faltan = [c for c in codigos if c not in cuentas]
    if faltan:
        raise ErrorDeNegocio(f"Cuenta inexistente en el plan de cuentas: {', '.join(faltan)}", 422)

    asiento = conn.execute(
        "insert into asiento (numero, periodo_id, fecha, descripcion, referencia) values (%s, %s, %s, %s, %s) returning *",
        [siguiente_folio(conn, "AS", "seq_asiento"), periodo_para(conn, fecha), fecha, descripcion, referencia],
    ).fetchone()
    for l in lineas:
        conn.execute(
            "insert into linea_asiento (asiento_id, cuenta_id, debe, haber) values (%s, %s, %s, %s)",
            [asiento["id"], cuentas[l["cuenta"]], l["debe"], l["haber"]],
        )
    return asiento


def detalle_asiento(conn: psycopg.Connection, asiento_id: UUID) -> dict:
    asiento = conn.execute("select * from asiento where id = %s", [asiento_id]).fetchone()
    if asiento is None:
        raise NoEncontrado("Asiento no encontrado")
    asiento["lineas"] = conn.execute(
        "select c.codigo as cuenta, c.nombre, l.debe, l.haber from linea_asiento l "
        "join plan_cuenta c on c.id = l.cuenta_id where l.asiento_id = %s order by l.haber, c.codigo", [asiento_id]
    ).fetchall()
    asiento["total"] = sum((l["debe"] for l in asiento["lineas"]), CERO)
    return asiento


def cerrar_periodo(conn: psycopg.Connection, periodo_id: UUID) -> dict:
    fila = conn.execute("select * from periodo where id = %s for update", [periodo_id]).fetchone()
    if fila is None:
        raise NoEncontrado("Periodo no encontrado")
    if fila["cerrado"]:
        raise ErrorDeNegocio("El periodo ya está cerrado", 409)
    return conn.execute("update periodo set cerrado = true where id = %s returning *", [periodo_id]).fetchone()


# ----- reportes -----
def _filas_balanza(conn: psycopg.Connection, desde: date | None, hasta: date | None) -> list[dict]:
    return conn.execute(
        "select c.codigo, c.nombre, c.tipo, c.naturaleza, coalesce(sum(l.debe), 0.00) as debe, coalesce(sum(l.haber), 0.00) as haber "
        "from plan_cuenta c left join ("
        "  select li.cuenta_id, li.debe, li.haber from linea_asiento li join asiento a on a.id = li.asiento_id "
        "  where (%(desde)s::date is null or a.fecha >= %(desde)s) and (%(hasta)s::date is null or a.fecha <= %(hasta)s)"
        ") l on l.cuenta_id = c.id group by c.id order by c.codigo",
        {"desde": desde, "hasta": hasta},
    ).fetchall()


def balanza(conn: psycopg.Connection, desde: date | None = None, hasta: date | None = None) -> dict:
    filas = _filas_balanza(conn, desde, hasta)
    for f in filas:
        f["saldo"] = reglas.saldo_cuenta(f["naturaleza"], f["debe"], f["haber"])
    total_debe = sum((f["debe"] for f in filas), CERO)
    total_haber = sum((f["haber"] for f in filas), CERO)
    return {"filas": filas, "total_debe": total_debe, "total_haber": total_haber, "cuadra": total_debe == total_haber}


def estados_financieros(conn: psycopg.Connection, desde: date | None, hasta: date | None) -> dict:
    return reglas.estados_financieros(_filas_balanza(conn, None, hasta), _filas_balanza(conn, desde, hasta))


def mayor(conn: psycopg.Connection, codigo: str, desde: date | None, hasta: date | None) -> dict:
    cuenta = conn.execute("select * from plan_cuenta where codigo = %s", [codigo]).fetchone()
    if cuenta is None:
        raise NoEncontrado("Cuenta no encontrada")
    # El saldo corrido arranca con lo anterior a «desde»
    saldo = CERO
    if desde:
        previo = conn.execute(
            "select coalesce(sum(l.debe), 0) as debe, coalesce(sum(l.haber), 0) as haber from linea_asiento l "
            "join asiento a on a.id = l.asiento_id where l.cuenta_id = %s and a.fecha < %s", [cuenta["id"], desde]
        ).fetchone()
        saldo = reglas.saldo_cuenta(cuenta["naturaleza"], previo["debe"], previo["haber"])
    filas = conn.execute(
        "select a.fecha, a.numero, a.descripcion, l.debe, l.haber from linea_asiento l join asiento a on a.id = l.asiento_id "
        "where l.cuenta_id = %(c)s and (%(d)s::date is null or a.fecha >= %(d)s) and (%(h)s::date is null or a.fecha <= %(h)s) "
        "order by a.fecha, a.numero, l.id", {"c": cuenta["id"], "d": desde, "h": hasta},
    ).fetchall()
    for f in filas:
        saldo += reglas.saldo_cuenta(cuenta["naturaleza"], f["debe"], f["haber"])
        f["saldo"] = saldo
    return {"cuenta": cuenta["codigo"], "nombre": cuenta["nombre"], "naturaleza": cuenta["naturaleza"],
            "movimientos": filas, "saldo_final": saldo}


# ----- cuentas por pagar -----
def pagar_proveedor(conn: psycopg.Connection, cuenta_id: UUID, monto: Decimal, medio: str) -> dict:
    cuenta = conn.execute("select * from cuenta_pagar where id = %s for update", [cuenta_id]).fetchone()
    if cuenta is None:
        raise NoEncontrado("Cuenta por pagar no encontrada")
    saldo = cuenta["monto"] - cuenta["pagado"]
    if saldo <= 0:
        raise ErrorDeNegocio("Esta cuenta por pagar ya está liquidada", 409)
    if monto > saldo:
        raise ErrorDeNegocio(f"El pago ({monto}) excede el saldo pendiente ({saldo})", 409)
    pago = conn.execute(
        "insert into pago_proveedor (cuenta_pagar_id, monto, medio) values (%s, %s, %s) returning *", [cuenta_id, monto, medio]
    ).fetchone()
    conn.execute("update cuenta_pagar set pagado = pagado + %s where id = %s", [monto, cuenta_id])
    registrar_asiento(conn, f"Pago a proveedor {cuenta['folio']}", reglas.asiento_pago_proveedor(monto),
                      referencia=cuenta["folio"])
    pago["saldo_restante"] = saldo - monto
    return pago
