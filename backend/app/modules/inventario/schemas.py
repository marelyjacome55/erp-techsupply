"""Módulo Inventario: esquemas de validación."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.core.schemas import Entrada, Salida

TipoMovimiento = Literal["entrada", "salida", "ajuste_entrada", "ajuste_salida"]


class MovimientoIn(Entrada):
    producto_id: UUID
    almacen_id: UUID
    tipo: TipoMovimiento
    cantidad: int = Field(gt=0, le=1_000_000)
    referencia: str | None = Field(None, max_length=100)

    @model_validator(mode="after")
    def ajustes_requieren_motivo(self):
        if self.tipo.startswith("ajuste") and len((self.referencia or "").strip()) < 5:
            raise ValueError("Los ajustes requieren un motivo en 'referencia' (mínimo 5 caracteres)")
        return self


class MovimientoOut(Salida):
    id: UUID
    producto_id: UUID
    almacen_id: UUID
    tipo: str
    cantidad: int
    fecha: datetime
    referencia: str | None = None


class StockOut(Salida):
    id: UUID
    producto_id: UUID
    almacen_id: UUID
    cantidad: int
    reservado: int
    ubicacion: str | None = None


class ExistenciaOut(Salida):
    producto_id: UUID
    sku: str
    nombre: str
    punto_reorden: int
    existencia: int
    reservado: int
    disponible: int
    bajo_minimo: bool


class ConteoLineaIn(Entrada):
    producto_id: UUID
    stock_fisico: int = Field(ge=0, le=1_000_000)


class ConteoIn(Entrada):
    almacen_id: UUID
    lineas: list[ConteoLineaIn] = Field(min_length=1, max_length=500)

    @field_validator("lineas")
    @classmethod
    def sin_productos_repetidos(cls, lineas):
        ids = [l.producto_id for l in lineas]
        if len(ids) != len(set(ids)):
            raise ValueError("Un producto aparece más de una vez en el conteo")
        return lineas


class ConteoOut(Salida):
    id: UUID
    almacen_id: UUID
    fecha: date
    estado: str


class DetalleConteoOut(Salida):
    id: UUID
    producto_id: UUID
    stock_teorico: int
    stock_fisico: int
    diferencia: int


class ConteoDetalleOut(ConteoOut):
    lineas: list[DetalleConteoOut] = []


class AlertaOut(Salida):
    id: UUID
    producto_id: UUID | None = None
    tipo: str
    mensaje: str
    atendida: bool
    fecha: datetime


class AnalisisOut(Salida):
    producto_id: UUID
    sku: str
    nombre: str
    unidades_salidas: int
    valor_consumo: Decimal
    existencia: int
    rotacion: Decimal | None = None
    porcentaje_acumulado: Decimal
    clase: Literal["A", "B", "C"]
