"""Esquemas de validación y respuesta de Recursos Humanos."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.core.schemas import Entrada, Salida, parcial
from app.core.fechas import hoy

Periodo = Annotated[str, Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$", description="Mes en formato AAAA-MM")]


class AsistenciaIn(Entrada):
    empleado_id: UUID
    fecha: date
    estado: Literal["presente", "falta", "retardo"]

    @field_validator("fecha")
    @classmethod
    def no_futura(cls, v):
        if v > hoy():
            raise ValueError("No se puede registrar asistencia de una fecha futura")
        return v


AsistenciaUpdate = parcial(AsistenciaIn, "AsistenciaUpdate")


class AsistenciaOut(Salida):
    id: UUID
    empleado_id: UUID
    fecha: date
    estado: str


class ResumenAsistenciaOut(Salida):
    empleado_id: UUID
    empleado: str
    presentes: int
    retardos: int
    faltas: int


class VacacionIn(Entrada):
    empleado_id: UUID
    inicio: date
    fin: date

    @model_validator(mode="after")
    def rango_valido(self):
        if self.fin < self.inicio:
            raise ValueError("La fecha final no puede ser anterior a la inicial")
        if self.inicio.year != self.fin.year:
            raise ValueError("Divide la solicitud: no puede cruzar de un año a otro")
        return self


class VacacionOut(Salida):
    id: UUID
    empleado_id: UUID
    inicio: date
    fin: date
    aprobada: bool
    dias: int | None = None


class SaldoVacacionesOut(Salida):
    empleado_id: UUID
    empleado: str
    anios_antiguedad: int
    dias_derecho: int
    dias_aprobados: int
    dias_pendientes: int
    dias_disponibles: int


class NominaGenerarIn(Entrada):
    periodo: Periodo


class FilaNominaOut(Salida):
    empleado_id: UUID
    empleado: str
    faltas: int
    sueldo: Decimal
    comisiones: Decimal
    descuento_faltas: Decimal
    bruto: Decimal
    retenciones: Decimal
    neto: Decimal


class NominaCalculoOut(Salida):
    periodo: str
    filas: list[FilaNominaOut]
    total_bruto: Decimal
    total_retenciones: Decimal
    total_neto: Decimal


class NominaOut(Salida):
    id: UUID
    empleado_id: UUID
    empleado: str
    puesto: str
    periodo: str
    sueldo: Decimal
    comisiones: Decimal
    descuento_faltas: Decimal
    retenciones: Decimal
    neto: Decimal
    asiento_id: UUID | None = None
