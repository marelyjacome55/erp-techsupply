"""Módulo RR. HH.: endpoints de la API."""
from uuid import UUID

import psycopg
from fastapi import APIRouter, Depends, Query, Response

from app.components.auth.security import require_roles
from app.components.crud.resource import Resource
from app.components.crud.router import crud_router
from app.core.deps import get_conn
from app.modules.rrhh import schemas as s, service

router = APIRouter(prefix="/rrhh")
TAG = "Recursos Humanos"
LECTORES = ("rrhh", "gerente", "contador")
RRHH = [Depends(require_roles("rrhh"))]
APROBADORES = [Depends(require_roles("rrhh", "gerente"))]
LECTURA = [Depends(require_roles(*LECTORES))]

router.include_router(crud_router(
    resource=Resource("asistencia", filterable=("empleado_id", "estado", "fecha"), sortable=("fecha", "id"),
                      default_sort="-fecha", read_roles=("rrhh", "gerente"), write_roles=("rrhh",)),
    prefix="/asistencia", tag=TAG, read_schema=s.AsistenciaOut,
    create_schema=s.AsistenciaIn, update_schema=s.AsistenciaUpdate))
router.include_router(crud_router(
    resource=Resource("vacacion", filterable=("empleado_id", "aprobada"), sortable=("inicio", "id"),
                      default_sort="-inicio", read_roles=("rrhh", "gerente"), read_only=True),
    prefix="/vacaciones", tag=TAG, read_schema=s.VacacionOut))
router.include_router(crud_router(
    resource=Resource("v_nomina", searchable=("empleado",), filterable=("periodo", "empleado_id"),
                      sortable=("periodo", "empleado", "neto", "id"), default_sort="-periodo",
                      read_roles=LECTORES, read_only=True),
    prefix="/nomina", tag=TAG, read_schema=s.NominaOut))


@router.get("/asistencia-resumen", response_model=list[s.ResumenAsistenciaOut],
            dependencies=[Depends(require_roles("rrhh", "gerente"))], tags=[TAG], summary="Resumen de asistencia del mes")
def resumen_asistencia(periodo: s.Periodo = Query(..., description="AAAA-MM"), conn: psycopg.Connection = Depends(get_conn)):
    return service.resumen_asistencia(conn, periodo)


@router.post("/vacaciones", response_model=s.VacacionOut, status_code=201, dependencies=RRHH, tags=[TAG],
             summary="Solicitar vacaciones (valida saldo y traslapes)")
def solicitar(payload: s.VacacionIn, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.solicitar_vacaciones(conn, payload.empleado_id, payload.inicio, payload.fin)
    conn.commit()
    return fila


@router.post("/vacaciones/{vacacion_id}/aprobar", response_model=s.VacacionOut, dependencies=APROBADORES, tags=[TAG],
             summary="Aprobar una solicitud de vacaciones")
def aprobar(vacacion_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    fila = service.aprobar_vacaciones(conn, vacacion_id)
    conn.commit()
    return fila


@router.delete("/vacaciones/{vacacion_id}", status_code=204, dependencies=RRHH, tags=[TAG],
               summary="Cancelar una solicitud pendiente")
def cancelar(vacacion_id: UUID, conn: psycopg.Connection = Depends(get_conn)):
    service.cancelar_vacaciones(conn, vacacion_id)
    conn.commit()
    return Response(status_code=204)


@router.get("/empleados/{empleado_id}/vacaciones", response_model=s.SaldoVacacionesOut,
            dependencies=[Depends(require_roles("rrhh", "gerente"))], tags=[TAG], summary="Saldo de vacaciones del año")
def saldo(empleado_id: UUID, anio: int | None = Query(None, ge=2000, le=2100, description="Por defecto, el año en curso"),
          conn: psycopg.Connection = Depends(get_conn)):
    return service.saldo_vacaciones(conn, empleado_id, anio)


@router.get("/nomina-calculo", response_model=s.NominaCalculoOut, dependencies=LECTURA, tags=[TAG],
            summary="Calcular la nómina del mes sin guardarla (vista previa)")
def calcular(periodo: s.Periodo = Query(..., description="AAAA-MM"), conn: psycopg.Connection = Depends(get_conn)):
    return service.calcular_nomina(conn, periodo)


@router.post("/nomina", response_model=s.NominaCalculoOut, status_code=201, dependencies=RRHH, tags=[TAG],
             summary="Generar la nómina del mes y su póliza contable")
def generar(payload: s.NominaGenerarIn, conn: psycopg.Connection = Depends(get_conn)):
    datos = service.generar_nomina(conn, payload.periodo)
    conn.commit()
    return datos
