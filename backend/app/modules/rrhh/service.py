"""Módulo RR. HH.: operaciones de negocio (usan la base de datos)."""
from datetime import date
from uuid import UUID

import psycopg

from app.components.events import publicar
from app.core.dinero import CERO
from app.core.errors import ErrorDeNegocio, NoEncontrado
from app.modules.rrhh import reglas
from app.core.fechas import hoy

ESTADOS_QUE_COMISIONAN = ("facturada", "enviada", "entregada")


# ----- asistencia -----
def resumen_asistencia(conn: psycopg.Connection, periodo: str) -> list[dict]:
    inicio, fin = reglas.limites_periodo(periodo)
    return conn.execute(
        "select e.id as empleado_id, e.nombre as empleado, "
        "count(a.id) filter (where a.estado = 'presente')::int as presentes, "
        "count(a.id) filter (where a.estado = 'retardo')::int as retardos, "
        "count(a.id) filter (where a.estado = 'falta')::int as faltas "
        "from empleado e left join asistencia a on a.empleado_id = e.id and a.fecha between %s and %s "
        "where e.activo group by e.id order by e.nombre", [inicio, fin],
    ).fetchall()


# ----- vacaciones -----
def _empleado(conn: psycopg.Connection, empleado_id: UUID) -> dict:
    e = conn.execute("select * from empleado where id = %s", [empleado_id]).fetchone()
    if e is None:
        raise NoEncontrado("Empleado no encontrado")
    return e


def saldo_vacaciones(conn: psycopg.Connection, empleado_id: UUID, anio: int | None = None) -> dict:
    e = _empleado(conn, empleado_id)
    anio = anio or hoy().year
    filas = conn.execute(
        "select inicio, fin, aprobada from vacacion where empleado_id = %s and extract(year from inicio) = %s",
        [empleado_id, anio]).fetchall()
    aprobados = sum(reglas.dias_habiles(f["inicio"], f["fin"]) for f in filas if f["aprobada"])
    pendientes = sum(reglas.dias_habiles(f["inicio"], f["fin"]) for f in filas if not f["aprobada"])
    anios = reglas.anios_cumplidos(e["fecha_contrato"], hoy())
    derecho = reglas.dias_vacaciones(anios)
    return {"empleado_id": e["id"], "empleado": e["nombre"], "anios_antiguedad": anios, "dias_derecho": derecho,
            "dias_aprobados": aprobados, "dias_pendientes": pendientes,
            "dias_disponibles": derecho - aprobados - pendientes}


def solicitar_vacaciones(conn: psycopg.Connection, empleado_id: UUID, inicio: date, fin: date) -> dict:
    e = _empleado(conn, empleado_id)
    if not e["activo"]:
        raise ErrorDeNegocio("El empleado está dado de baja", 409)
    if inicio < hoy():
        raise ErrorDeNegocio("No se pueden solicitar vacaciones en fechas pasadas", 422)
    dias = reglas.dias_habiles(inicio, fin)
    if dias == 0:
        raise ErrorDeNegocio("El rango solo contiene fines de semana", 422)
    conn.execute("select id from empleado where id = %s for update", [empleado_id])  # evita solicitudes simultáneas
    for v in conn.execute("select inicio, fin from vacacion where empleado_id = %s", [empleado_id]).fetchall():
        if reglas.se_traslapan(inicio, fin, v["inicio"], v["fin"]):
            raise ErrorDeNegocio(f"Se traslapa con otra solicitud ({v['inicio']} a {v['fin']})", 409)
    saldo = saldo_vacaciones(conn, empleado_id, inicio.year)
    if dias > saldo["dias_disponibles"]:
        raise ErrorDeNegocio(f"Solo quedan {saldo['dias_disponibles']} días disponibles y pides {dias}", 409)
    fila = conn.execute(
        "insert into vacacion (empleado_id, inicio, fin) values (%s, %s, %s) returning *", [empleado_id, inicio, fin]
    ).fetchone()
    fila["dias"] = dias
    return fila


def aprobar_vacaciones(conn: psycopg.Connection, vacacion_id: UUID) -> dict:
    v = conn.execute("select * from vacacion where id = %s for update", [vacacion_id]).fetchone()
    if v is None:
        raise NoEncontrado("Solicitud no encontrada")
    if v["aprobada"]:
        raise ErrorDeNegocio("La solicitud ya estaba aprobada", 409)
    v = conn.execute("update vacacion set aprobada = true where id = %s returning *", [vacacion_id]).fetchone()
    v["dias"] = reglas.dias_habiles(v["inicio"], v["fin"])
    return v


def cancelar_vacaciones(conn: psycopg.Connection, vacacion_id: UUID) -> None:
    v = conn.execute("select aprobada from vacacion where id = %s for update", [vacacion_id]).fetchone()
    if v is None:
        raise NoEncontrado("Solicitud no encontrada")
    if v["aprobada"]:
        raise ErrorDeNegocio("No se puede cancelar una solicitud ya aprobada", 409)
    conn.execute("delete from vacacion where id = %s", [vacacion_id])


# ----- nómina -----
def calcular_nomina(conn: psycopg.Connection, periodo: str) -> dict:
    """Calcula (sin guardar) la nómina del mes de todos los empleados activos."""
    inicio, fin = reglas.limites_periodo(periodo)
    empleados = conn.execute(
        "select e.id, e.nombre, e.salario, "
        "(select count(*) from asistencia a where a.empleado_id = e.id and a.estado = 'falta' "
        "   and a.fecha between %(i)s and %(f)s)::int as faltas, "
        "coalesce((select sum(o.comision) from orden_venta o where o.vendedor_id = e.id "
        "   and o.fecha between %(i)s and %(f)s and o.estado = any(%(e)s)), 0) as comisiones "
        "from empleado e where e.activo and e.fecha_contrato <= %(f)s order by e.nombre",
        {"i": inicio, "f": fin, "e": list(ESTADOS_QUE_COMISIONAN)},
    ).fetchall()
    filas = []
    for e in empleados:
        n = reglas.calcular_nomina(e["salario"], e["comisiones"], e["faltas"])
        filas.append({"empleado_id": e["id"], "empleado": e["nombre"], "faltas": e["faltas"], **n})
    t = reglas.totales_nomina(filas)
    return {"periodo": periodo, "filas": filas, "total_bruto": t["bruto"], "total_retenciones": t["retenciones"],
            "total_neto": t["neto"]}


def generar_nomina(conn: psycopg.Connection, periodo: str) -> dict:
    """Guarda la nómina del mes y publica el hecho; Contabilidad registra su póliza."""
    if periodo > f"{hoy():%Y-%m}":
        raise ErrorDeNegocio("No se puede generar la nómina de un mes futuro", 422)
    conn.execute("select pg_advisory_xact_lock(hashtext(%s))", [f"nomina-{periodo}"])  # una generación a la vez
    calculo = calcular_nomina(conn, periodo)
    ya = {r["empleado_id"] for r in conn.execute("select empleado_id from nomina where periodo = %s", [periodo]).fetchall()}
    nuevas = [f for f in calculo["filas"] if f["empleado_id"] not in ya]
    if not nuevas:
        raise ErrorDeNegocio(f"La nómina de {periodo} ya está generada (o no hay empleados activos)", 409)
    for f in nuevas:
        conn.execute(
            "insert into nomina (empleado_id, periodo, total, sueldo, comisiones, descuento_faltas, retenciones) "
            "values (%s, %s, %s, %s, %s, %s, %s)",
            [f["empleado_id"], periodo, f["neto"], f["sueldo"], f["comisiones"], f["descuento_faltas"], f["retenciones"]])
    t = reglas.totales_nomina(nuevas)
    publicar("nomina.generada", conn, periodo=periodo, bruto=t["bruto"], retenciones=t["retenciones"], neto=t["neto"])
    return {"periodo": periodo, "filas": nuevas, "total_bruto": t["bruto"], "total_retenciones": t["retenciones"],
            "total_neto": t["neto"]}
