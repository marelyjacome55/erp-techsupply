"""Módulo Ventas: endpoints de la API."""
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends

from app.components.auth.security import current_user, require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import crud_router
from app.core.deps import get_conn
from app.modules.ventas import schemas as s, service

router = APIRouter(prefix="/ventas")
TAG = "Ventas"
VENDEDOR = [Depends(require_roles("vendedor"))]
FACTURADOR = [Depends(require_roles("vendedor", "contador"))]
ALMACEN = [Depends(require_roles("almacenista"))]
ENTREGA = [Depends(require_roles("almacenista", "vendedor"))]
LECTURA = [Depends(current_user)]

router.include_router(crud_router(
    resource=Resource("cotizacion", filterable=("cliente_id", "estado"), sortable=("fecha", "folio", "vigencia", "id"),
                      default_sort="-fecha", searchable=("folio",), read_only=True, detail=False),
    prefix="/cotizaciones", tag=TAG, read_schema=s.CotizacionOut))
router.include_router(crud_router(
    resource=Resource("orden_venta", filterable=("cliente_id", "estado", "vendedor_id"),
                      sortable=("fecha", "folio", "id"), default_sort="-fecha", searchable=("folio",),
                      read_only=True, detail=False),
    prefix="/ordenes", tag=TAG, read_schema=s.OrdenVentaOut))
router.include_router(crud_router(
    resource=Resource("v_factura", filterable=("cliente_id", "pagada", "orden_venta_id"),
                      sortable=("fecha", "folio", "total", "saldo", "id"), default_sort="-fecha",
                      searchable=("folio", "cliente"), read_only=True),
    prefix="/facturas", tag=TAG, read_schema=s.FacturaOut))
router.include_router(crud_router(
    resource=Resource("pago", filterable=("factura_id", "medio"), sortable=("fecha", "monto", "id"),
                      default_sort="-fecha", read_only=True),
    prefix="/pagos", tag=TAG, read_schema=s.PagoOut))
router.include_router(crud_router(
    resource=Resource("envio", filterable=("orden_venta_id", "estado", "ruta_id"), sortable=("remision", "id"),
                      default_sort="-remision", searchable=("remision", "guia"), read_only=True),
    prefix="/envios", tag=TAG, read_schema=s.EnvioOut))


# ----- cotizaciones -----
@router.post("/cotizaciones", response_model=s.CotizacionDetalleOut, status_code=201, dependencies=VENDEDOR, tags=[TAG],
             summary="Crear una cotización")
def crear_cotizacion(payload: s.CotizacionIn, conn: psycopg.Connection = Depends(get_conn)):
    cot = service.crear_cotizacion(conn, payload.cliente_id, payload.vigencia, [l.model_dump() for l in payload.lineas])
    conn.commit()
    return cot


@router.post("/cotizaciones/marcar-vencidas", dependencies=VENDEDOR, tags=[TAG],
             summary="Marcar como vencidas las cotizaciones abiertas con vigencia pasada")
def marcar_vencidas(conn: psycopg.Connection = Depends(get_conn)):
    n = service.marcar_vencidas(conn)
    conn.commit()
    return {"vencidas": n}


@router.get("/cotizaciones/{cotizacion_id}", response_model=s.CotizacionDetalleOut, dependencies=LECTURA, tags=[TAG],
            summary="Detalle de una cotización")
def detalle_cotizacion(cotizacion_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.detalle_cotizacion(conn, cotizacion_id)


@router.post("/cotizaciones/{cotizacion_id}/convertir", response_model=s.OrdenVentaDetalleOut, status_code=201,
             dependencies=VENDEDOR, tags=[TAG], summary="Aceptar la cotización y generar la orden de venta (aparta stock)")
def convertir(cotizacion_id: UUID, payload: s.ConvertirIn | None = None, conn: psycopg.Connection = Depends(get_conn)):
    orden = service.convertir_cotizacion(conn, cotizacion_id, payload.vendedor_id if payload else None)
    conn.commit()
    return orden


# ----- órdenes de venta -----
@router.post("/ordenes", response_model=s.OrdenVentaDetalleOut, status_code=201, dependencies=VENDEDOR, tags=[TAG],
             summary="Crear una orden de venta (valida crédito y aparta stock)")
def crear_orden(payload: s.OrdenVentaIn, conn: psycopg.Connection = Depends(get_conn)):
    orden = service.crear_orden(conn, payload.cliente_id, [l.model_dump() for l in payload.lineas],
                                vendedor_id=payload.vendedor_id)
    conn.commit()
    return orden


@router.get("/ordenes/{orden_id}", response_model=s.OrdenVentaDetalleOut, dependencies=LECTURA, tags=[TAG],
            summary="Detalle de una orden de venta")
def detalle_orden(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.detalle_orden(conn, orden_id)


@router.post("/ordenes/{orden_id}/cancelar", response_model=s.OrdenVentaDetalleOut, dependencies=VENDEDOR, tags=[TAG],
             summary="Cancelar una orden confirmada (libera el stock apartado)")
def cancelar(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    orden = service.cancelar_orden(conn, orden_id)
    conn.commit()
    return orden


@router.post("/ordenes/{orden_id}/facturar", response_model=s.OrdenVentaDetalleOut, dependencies=FACTURADOR, tags=[TAG],
             summary="Facturar la orden (IVA 16 %) y generar su asiento contable")
def facturar(orden_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    orden = service.facturar(conn, orden_id)
    conn.commit()
    return orden


@router.post("/ordenes/{orden_id}/envio", response_model=s.EnvioOut, status_code=201, dependencies=ENTREGA, tags=[TAG],
             summary="Preparar el envío de una orden facturada (genera la remisión)")
def crear_envio(orden_id: UUID, payload: s.EnvioIn | None = None, conn: psycopg.Connection = Depends(get_conn)):
    envio = service.crear_envio(conn, orden_id, payload.ruta_id if payload else None, payload.guia if payload else None)
    conn.commit()
    return envio


# ----- envíos y cobros -----
@router.post("/envios/{envio_id}/despachar", response_model=s.EnvioOut, dependencies=ALMACEN, tags=[TAG],
             summary="Despachar: la mercancía sale del almacén y se contabiliza el costo de ventas")
def despachar(envio_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    envio = service.despachar_envio(conn, envio_id)
    conn.commit()
    return envio


@router.post("/envios/{envio_id}/entregar", response_model=s.EnvioOut, dependencies=ENTREGA, tags=[TAG],
             summary="Confirmar la entrega al cliente")
def entregar(envio_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    envio = service.entregar_envio(conn, envio_id)
    conn.commit()
    return envio


@router.post("/facturas/{factura_id}/pagos", response_model=s.PagoRegistradoOut, status_code=201, dependencies=FACTURADOR,
             tags=[TAG], summary="Registrar el pago de una factura")
def pagar(factura_id: UUID, payload: s.PagoIn, conn: psycopg.Connection = Depends(get_conn)):
    pago = service.registrar_pago(conn, factura_id, payload.monto, payload.medio)
    conn.commit()
    return pago


@router.get("/clientes/{cliente_id}/credito", response_model=s.CreditoOut, dependencies=LECTURA, tags=[TAG],
            summary="Crédito disponible de un cliente")
def credito(cliente_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.credito_cliente(conn, cliente_id)


@router.get("/cuentas-por-cobrar", response_model=s.CuentasPorCobrarOut,
            dependencies=[Depends(require_roles("vendedor", "contador", "gerente"))], tags=[TAG],
            summary="Facturas pendientes de cobro con antigüedad de saldos")
def cuentas_por_cobrar(conn: psycopg.Connection = Depends(get_conn)):
    return service.cuentas_por_cobrar(conn)
