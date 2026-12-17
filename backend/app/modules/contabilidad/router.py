"""Módulo Contabilidad: endpoints de la API."""
from datetime import date
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query

from app.components.auth.security import require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import crud_router
from app.core.deps import get_conn
from app.modules.contabilidad import schemas as s, service

router = APIRouter(prefix="/contabilidad")
TAG = "Contabilidad"
LECTORES = ("contador", "gerente")
CONTADOR = [Depends(require_roles("contador"))]
LECTURA = [Depends(require_roles(*LECTORES))]

router.include_router(crud_router(
    resource=Resource("plan_cuenta", searchable=("codigo", "nombre"), filterable=("tipo", "naturaleza"),
                      sortable=("codigo", "nombre", "id"), default_sort="codigo",
                      read_roles=LECTORES, write_roles=("contador",)),
    prefix="/cuentas", tag=TAG, read_schema=s.CuentaOut, create_schema=s.CuentaIn, update_schema=s.CuentaUpdate))
router.include_router(crud_router(
    resource=Resource("periodo", filterable=("cerrado",), sortable=("inicio", "id"), default_sort="-inicio",
                      read_roles=LECTORES, read_only=True),
    prefix="/periodos", tag=TAG, read_schema=s.PeriodoOut))
router.include_router(crud_router(
    resource=Resource("asiento", searchable=("numero", "descripcion", "referencia"), filterable=("periodo_id", "fecha"),
                      sortable=("fecha", "numero", "id"), default_sort="-fecha", read_roles=LECTORES,
                      read_only=True, detail=False),
    prefix="/asientos", tag=TAG, read_schema=s.AsientoOut))
router.include_router(crud_router(
    resource=Resource("presupuesto", filterable=("departamento_id", "ejercicio"), sortable=("ejercicio", "monto", "id"),
                      default_sort="-ejercicio", read_roles=LECTORES, write_roles=("contador", "gerente")),
    prefix="/presupuestos", tag=TAG, read_schema=s.PresupuestoOut,
    create_schema=s.PresupuestoIn, update_schema=s.PresupuestoUpdate))
router.include_router(crud_router(
    resource=Resource("v_cuenta_pagar", searchable=("folio", "proveedor"), filterable=("proveedor_id", "vencida"),
                      sortable=("vencimiento", "saldo", "fecha", "id"), default_sort="vencimiento",
                      read_roles=LECTORES, read_only=True),
    prefix="/cuentas-por-pagar", tag=TAG, read_schema=s.CuentaPagarOut))


@router.post("/periodos/{periodo_id}/cerrar", response_model=s.PeriodoOut, dependencies=CONTADOR, tags=[TAG],
             summary="Cerrar un periodo (ya no admite asientos)")
def cerrar_periodo(periodo_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.cerrar_periodo(conn, periodo_id)
    conn.commit()
    return fila


@router.get("/asientos/{asiento_id}", response_model=s.AsientoDetalleOut, dependencies=LECTURA, tags=[TAG],
            summary="Detalle de un asiento con sus líneas")
def detalle_asiento(asiento_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.detalle_asiento(conn, asiento_id)


@router.post("/asientos", response_model=s.AsientoDetalleOut, status_code=201, dependencies=CONTADOR, tags=[TAG],
             summary="Registrar un asiento manual (debe = haber)")
def crear_asiento(payload: s.AsientoIn, conn: psycopg.Connection = Depends(get_conn)):
    asiento = service.registrar_asiento(
        conn, payload.descripcion, [l.model_dump() for l in payload.lineas],
        fecha=payload.fecha, referencia=payload.referencia)
    detalle = service.detalle_asiento(conn, asiento["id"])
    conn.commit()  # aquí la base verifica que el asiento cuadre
    return detalle


@router.get("/mayor", response_model=s.MayorOut, dependencies=LECTURA, tags=[TAG], summary="Libro mayor de una cuenta")
def mayor(cuenta: str = Query(..., pattern=r"^[0-9]{3,10}$", description="Código de cuenta, p. ej. 105"),
          desde: date | None = None, hasta: date | None = None, conn: psycopg.Connection = Depends(get_conn)):
    return service.mayor(conn, cuenta, desde, hasta)


@router.get("/balanza", response_model=s.BalanzaOut, dependencies=LECTURA, tags=[TAG], summary="Balanza de comprobación")
def balanza(desde: date | None = None, hasta: date | None = None, conn: psycopg.Connection = Depends(get_conn)):
    return service.balanza(conn, desde, hasta)


@router.get("/estados-financieros", dependencies=LECTURA, tags=[TAG],
            summary="Estado de resultados y balance general")
def estados_financieros(desde: date | None = None, hasta: date | None = None,
                        conn: psycopg.Connection = Depends(get_conn)):
    return service.estados_financieros(conn, desde, hasta)


@router.post("/cuentas-por-pagar/{cuenta_id}/pagos", response_model=s.PagoProveedorOut, status_code=201,
             dependencies=CONTADOR, tags=[TAG], summary="Pagar a un proveedor")
def pagar(cuenta_id: UUID, payload: s.PagoProveedorIn, conn: psycopg.Connection = Depends(get_conn)):
    pago = service.pagar_proveedor(conn, cuenta_id, payload.monto, payload.medio)
    conn.commit()
    return pago
