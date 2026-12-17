"""Módulo Inventario: endpoints de la API."""
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query

from app.components.auth.security import current_user, require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import Page, crud_router
from app.core.deps import get_conn
from app.modules.inventario import consultas, schemas as s, service

router = APIRouter(prefix="/inventario")
TAG = "Inventario"
ALMACENISTA = [Depends(require_roles("almacenista"))]
LECTURA = [Depends(current_user)]

# Consultas estándar de solo lectura, generadas con el CRUD genérico
router.include_router(crud_router(
    resource=Resource("movimiento", filterable=("producto_id", "almacen_id", "tipo", "referencia"),
                      sortable=("fecha", "cantidad", "id"), default_sort="-fecha", read_only=True),
    prefix="/movimientos", tag=TAG, read_schema=s.MovimientoOut))
router.include_router(crud_router(
    resource=Resource("stock", filterable=("producto_id", "almacen_id"), sortable=("cantidad", "id"),
                      read_only=True),
    prefix="/stock", tag=TAG, read_schema=s.StockOut))
router.include_router(crud_router(
    resource=Resource("alerta", searchable=("mensaje",), filterable=("producto_id", "tipo", "atendida"),
                      sortable=("fecha", "id"), default_sort="-fecha", read_only=True),
    prefix="/alertas", tag=TAG, read_schema=s.AlertaOut))
router.include_router(crud_router(
    resource=Resource("conteo", filterable=("almacen_id", "estado"), sortable=("fecha", "id"),
                      default_sort="-fecha", read_only=True, detail=False),
    prefix="/conteos", tag=TAG, read_schema=s.ConteoOut))


@router.post("/movimientos", response_model=s.MovimientoOut, status_code=201, dependencies=ALMACENISTA,
             tags=[TAG], summary="Registrar entrada, salida o ajuste")
def registrar_movimiento(payload: s.MovimientoIn, conn: psycopg.Connection = Depends(get_conn)):
    """Las salidas se rechazan (409) si no hay existencia disponible. Los ajustes exigen un motivo."""
    fila = service.registrar_movimiento(conn, **payload.model_dump())
    conn.commit()
    return fila


@router.get("/existencias", response_model=Page[s.ExistenciaOut], dependencies=LECTURA, tags=[TAG],
            summary="Existencias por producto")
def existencias(
    q: str | None = Query(None, max_length=100, description="Busca por SKU o nombre"),
    almacen_id: UUID | None = None,
    solo_bajo: bool = Query(False, description="Solo productos por debajo del punto de reorden"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    conn: psycopg.Connection = Depends(get_conn),
):
    sql, params, sql_total, params_total = consultas.existencias(
        q=q, almacen_id=almacen_id, solo_bajo=solo_bajo, limit=limit, offset=offset
    )
    items = conn.execute(sql, params).fetchall()
    total = conn.execute(sql_total, params_total).fetchone()["total"]
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.post("/conteos", response_model=s.ConteoDetalleOut, status_code=201, dependencies=ALMACENISTA,
             tags=[TAG], summary="Registrar un conteo cíclico")
def crear_conteo(payload: s.ConteoIn, conn: psycopg.Connection = Depends(get_conn)):
    """Captura lo contado físicamente; el sistema calcula el stock teórico y la diferencia."""
    datos = service.crear_conteo(conn, payload.almacen_id, [l.model_dump() for l in payload.lineas])
    conn.commit()
    return datos


@router.get("/conteos/{conteo_id}", response_model=s.ConteoDetalleOut, dependencies=LECTURA, tags=[TAG],
            summary="Detalle de un conteo")
def detalle_conteo(conteo_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    return service.detalle_conteo(conn, conteo_id)


@router.post("/conteos/{conteo_id}/aplicar", response_model=s.ConteoDetalleOut, dependencies=ALMACENISTA,
             tags=[TAG], summary="Aplicar las diferencias del conteo como ajustes de inventario")
def aplicar_conteo(conteo_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    datos = service.aplicar_conteo(conn, conteo_id)
    conn.commit()
    return datos


@router.post("/alertas/{alerta_id}/atender", response_model=s.AlertaOut,
             dependencies=[Depends(require_roles("almacenista", "comprador"))], tags=[TAG],
             summary="Marcar una alerta como atendida")
def atender_alerta(alerta_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.atender_alerta(conn, alerta_id)
    conn.commit()
    return fila


@router.get("/analisis", response_model=list[s.AnalisisOut], dependencies=LECTURA, tags=[TAG],
            summary="Análisis ABC y rotación de inventario")
def analisis(dias: int = Query(90, ge=1, le=730, description="Periodo analizado, en días"),
             conn: psycopg.Connection = Depends(get_conn)):
    """Clasifica los productos por valor de consumo (salidas × costo) y calcula su rotación."""
    return service.analisis_abc_rotacion(conn, dias)
