"""Módulo Compras: endpoints de la API."""
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends

from app.components.auth.security import current_user, require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import crud_router
from app.core.deps import get_conn
from app.modules.compras import schemas as s, service

router = APIRouter(prefix="/compras")
TAG = "Compras"
COMPRADOR = [Depends(require_roles("comprador"))]
APROBADOR = [Depends(require_roles("gerente"))]
RECEPTOR = [Depends(require_roles("almacenista", "comprador"))]
LECTURA = [Depends(current_user)]

# Consultas estándar de solo lectura, generadas con el CRUD genérico
router.include_router(crud_router(
    resource=Resource("requisicion", filterable=("estado", "producto_id"), sortable=("fecha", "id"),
                      default_sort="-fecha", read_only=True),
    prefix="/requisiciones", tag=TAG, read_schema=s.RequisicionOut))
router.include_router(crud_router(
    resource=Resource("orden_compra", searchable=("folio",), filterable=("estado", "proveedor_id"),
                      sortable=("fecha", "folio", "id"), default_sort="-fecha", read_only=True, detail=False),
    prefix="/ordenes", tag=TAG, read_schema=s.OrdenOut))
router.include_router(crud_router(
    resource=Resource("recepcion", filterable=("orden_compra_id", "almacen_id", "estado"),
                      sortable=("fecha", "id"), default_sort="-fecha", read_only=True),
    prefix="/recepciones", tag=TAG, read_schema=s.RecepcionOut))
router.include_router(crud_router(
    resource=Resource("devolucion_compra", filterable=("detalle_recepcion_id",),
                      sortable=("fecha", "id"), default_sort="-fecha", read_only=True),
    prefix="/devoluciones", tag=TAG, read_schema=s.DevolucionOut))
router.include_router(crud_router(
    resource=Resource("historial_precio", filterable=("proveedor_id", "producto_id"),
                      sortable=("fecha", "precio", "id"), default_sort="-fecha", read_only=True),
    prefix="/historial-precios", tag=TAG, read_schema=s.HistorialPrecioOut))


# ----- requisiciones -----
@router.post("/requisiciones", response_model=s.RequisicionOut, status_code=201, dependencies=COMPRADOR,
             tags=[TAG], summary="Crear una requisición manual")
def crear_requisicion(payload: s.RequisicionIn, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.crear_requisicion(conn, payload.producto_id, payload.cantidad_sugerida)
    conn.commit()
    return fila


@router.post("/requisiciones/generar-automaticas", response_model=s.RequisicionesAutomaticasOut,
             dependencies=[Depends(require_roles("comprador", "almacenista"))], tags=[TAG],
             summary="Crear requisiciones para todos los productos bajo su punto de reorden")
def generar_automaticas(conn: psycopg.Connection = Depends(get_conn)):
    datos = service.generar_requisiciones_automaticas(conn)
    conn.commit()
    return datos


@router.post("/requisiciones/{requisicion_id}/cancelar", response_model=s.RequisicionOut,
             dependencies=COMPRADOR, tags=[TAG], summary="Cancelar una requisición pendiente")
def cancelar_requisicion(requisicion_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.cancelar_requisicion(conn, requisicion_id)
    conn.commit()
    return fila


# ----- órdenes de compra -----
@router.post("/ordenes", response_model=s.OrdenDetalleOut, status_code=201, dependencies=COMPRADOR,
             tags=[TAG], summary="Emitir una orden de compra")
def crear_orden(payload: s.OrdenIn, conn: psycopg.Connection = Depends(get_conn)):
    """Si una línea no trae precio se usa el último precio del proveedor o, en su defecto, el costo del producto."""
    datos = service.crear_orden(
        conn, proveedor_id=payload.proveedor_id, requisicion_id=payload.requisicion_id,
        lineas=[l.model_dump() for l in payload.lineas],
    )
    conn.commit()
    return datos


@router.get("/ordenes/{orden_id}", response_model=s.OrdenDetalleOut, dependencies=LECTURA, tags=[TAG],
            summary="Detalle de una orden: líneas, pendientes y recepciones")
def detalle_orden(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.detalle_orden(conn, orden_id)


@router.post("/ordenes/{orden_id}/aprobar", response_model=s.OrdenDetalleOut, dependencies=APROBADOR,
             tags=[TAG], summary="Aprobar una orden de compra")
def aprobar_orden(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    datos = service.cambiar_estado_orden(conn, orden_id, "aprobada")
    conn.commit()
    return datos


@router.post("/ordenes/{orden_id}/cancelar", response_model=s.OrdenDetalleOut, dependencies=COMPRADOR,
             tags=[TAG], summary="Cancelar una orden sin recepciones")
def cancelar_orden(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    datos = service.cambiar_estado_orden(conn, orden_id, "cancelada")
    conn.commit()
    return datos


@router.post("/ordenes/{orden_id}/recepciones", response_model=s.OrdenDetalleOut, status_code=201,
             dependencies=RECEPTOR, tags=[TAG], summary="Registrar la recepción de mercancía")
def registrar_recepcion(orden_id: UUID, payload: s.RecepcionIn, conn: psycopg.Connection = Depends(get_conn)):
    """Verifica cantidad contra lo pendiente. La mercancía dañada se rechaza y no entra al inventario."""
    datos = service.registrar_recepcion(
        conn, orden_id, almacen_id=payload.almacen_id, observaciones=payload.observaciones,
        lineas=[l.model_dump() for l in payload.lineas],
    )
    conn.commit()
    return datos


# ----- devoluciones y control de proveedores -----
@router.post("/devoluciones", response_model=s.DevolucionOut, status_code=201, dependencies=RECEPTOR,
             tags=[TAG], summary="Devolver al proveedor mercancía ya recibida")
def registrar_devolucion(payload: s.DevolucionIn, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.registrar_devolucion(conn, **payload.model_dump())
    conn.commit()
    return fila


@router.get("/proveedores/{proveedor_id}/desempeno", response_model=s.DesempenoOut, dependencies=LECTURA,
            tags=[TAG], summary="Cumplimiento y calidad de un proveedor")
def desempeno_proveedor(proveedor_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.desempeno_proveedor(conn, proveedor_id)
