"""Módulo Reportería: endpoints de la API (todos usan el componente C-03)."""
from datetime import date

import psycopg
from fastapi import APIRouter, Depends, Query

from app.components.auth.security import require_roles
from app.components.reporting import Columna as C, Formato, responder, serializable
from app.core.deps import get_conn
from app.core.errors import ErrorDeNegocio
from app.modules.contabilidad import service as contabilidad
from app.modules.inventario import service as inventario
from app.modules.reportes import service
from app.modules.rrhh.schemas import Periodo
from app.modules.ventas import service as ventas

router = APIRouter(prefix="/reportes", tags=["Reportes"])
GERENCIA = [Depends(require_roles("gerente", "contador"))]
FORMATO = Query("json", description="json (en pantalla), csv (Excel) o pdf")


def _rango(desde: date | None, hasta: date | None) -> str:
    if desde and hasta and desde > hasta:
        raise ErrorDeNegocio("La fecha inicial no puede ser posterior a la final", 422)
    return f"Del {desde or 'inicio'} al {hasta or 'hoy'}"


@router.get("/tablero", dependencies=GERENCIA, summary="Tablero de indicadores clave (KPI)")
def tablero(conn: psycopg.Connection = Depends(get_conn)):
    return serializable(service.tablero(conn))


@router.get("/rotacion", dependencies=[Depends(require_roles("gerente", "contador", "almacenista"))],
            summary="Rotación de inventario y clasificación ABC")
def rotacion(dias: int = Query(90, ge=1, le=730), formato: Formato = FORMATO, conn: psycopg.Connection = Depends(get_conn)):
    filas = inventario.analisis_abc_rotacion(conn, dias)
    columnas = [C("sku", "SKU"), C("nombre", "Producto"), C("unidades_salidas", "Salidas", True),
                C("existencia", "Existencia", True), C("rotacion", "Rotación", True),
                C("valor_consumo", "Valor de consumo", True), C("porcentaje_acumulado", "% acumulado", True), C("clase", "Clase")]
    return responder(formato, "rotacion", "Rotación de inventario y análisis ABC", columnas, filas,
                     subtitulo=f"Últimos {dias} días")


@router.get("/rentabilidad", dependencies=GERENCIA, summary="Rentabilidad y margen por producto")
def rentabilidad(desde: date | None = None, hasta: date | None = None, formato: Formato = FORMATO,
                 conn: psycopg.Connection = Depends(get_conn)):
    subtitulo = _rango(desde, hasta)
    datos = service.rentabilidad(conn, desde, hasta)
    columnas = [C("sku", "SKU"), C("nombre", "Producto"), C("unidades", "Unidades", True), C("ingresos", "Ingresos", True),
                C("costo", "Costo", True), C("utilidad", "Utilidad", True), C("margen_pct", "Margen %", True)]
    filas = datos["productos"] + [{"sku": "TOTAL", "nombre": "", **datos["total"]}]
    return responder(formato, "rentabilidad", "Rentabilidad por producto", columnas, filas,
                     subtitulo=subtitulo, datos_json=datos)


@router.get("/cuentas-por-cobrar", dependencies=GERENCIA, summary="Cuentas por cobrar con antigüedad de saldos")
def cuentas_por_cobrar(formato: Formato = FORMATO, conn: psycopg.Connection = Depends(get_conn)):
    datos = ventas.cuentas_por_cobrar(conn)
    columnas = [C("folio", "Factura"), C("cliente", "Cliente"), C("fecha", "Fecha"), C("dias", "Días", True),
                C("antiguedad", "Antigüedad"), C("saldo", "Saldo", True)]
    return responder(formato, "cuentas-por-cobrar", "Cuentas por cobrar", columnas, datos["facturas"],
                     subtitulo=f"Total pendiente: {datos['total']}", datos_json=datos)


@router.get("/balanza", dependencies=GERENCIA, summary="Balanza de comprobación")
def balanza(desde: date | None = None, hasta: date | None = None, formato: Formato = FORMATO,
            conn: psycopg.Connection = Depends(get_conn)):
    subtitulo = _rango(desde, hasta)
    datos = contabilidad.balanza(conn, desde, hasta)
    columnas = [C("codigo", "Cuenta"), C("nombre", "Nombre"), C("tipo", "Tipo"), C("debe", "Debe", True),
                C("haber", "Haber", True), C("saldo", "Saldo", True)]
    return responder(formato, "balanza", "Balanza de comprobación", columnas, datos["filas"],
                     subtitulo=subtitulo, datos_json=datos)


@router.get("/nomina", dependencies=[Depends(require_roles("rrhh", "gerente", "contador"))], summary="Nómina de un mes")
def nomina(periodo: Periodo = Query(..., description="AAAA-MM"), formato: Formato = FORMATO,
           conn: psycopg.Connection = Depends(get_conn)):
    filas = conn.execute("select * from v_nomina where periodo = %s order by empleado", [periodo]).fetchall()
    columnas = [C("empleado", "Empleado"), C("puesto", "Puesto"), C("sueldo", "Sueldo", True),
                C("comisiones", "Comisiones", True), C("descuento_faltas", "Desc. faltas", True),
                C("retenciones", "Retenciones", True), C("neto", "Neto", True)]
    return responder(formato, f"nomina-{periodo}", f"Nómina {periodo}", columnas, filas)
