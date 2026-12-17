"""Módulo Compras: esquemas de validación."""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator

from app.core.schemas import Dinero, Entrada, Salida


class RequisicionIn(Entrada):
    producto_id: UUID
    cantidad_sugerida: int = Field(gt=0, le=1_000_000)


class RequisicionOut(Salida):
    id: UUID
    fecha: date
    producto_id: UUID
    cantidad_sugerida: int
    estado: str


class RequisicionesAutomaticasOut(Salida):
    productos_bajo_minimo: int
    requisiciones_pendientes: list[RequisicionOut]


class LineaOrdenIn(Entrada):
    producto_id: UUID
    cantidad: int = Field(gt=0, le=1_000_000)
    precio_unitario: Dinero | None = Field(None, description="Si se omite: último precio del proveedor o costo del producto")


class OrdenIn(Entrada):
    proveedor_id: UUID
    requisicion_id: UUID | None = None
    lineas: list[LineaOrdenIn] = Field(min_length=1, max_length=100)

    @field_validator("lineas")
    @classmethod
    def sin_productos_repetidos(cls, lineas):
        ids = [l.producto_id for l in lineas]
        if len(ids) != len(set(ids)):
            raise ValueError("Un producto aparece más de una vez en la orden")
        return lineas


class OrdenOut(Salida):
    id: UUID
    folio: str
    proveedor_id: UUID
    requisicion_id: UUID | None = None
    fecha: date
    estado: str


class LineaOrdenOut(Salida):
    id: UUID
    producto_id: UUID
    sku: str
    nombre: str
    cantidad: int
    precio_unitario: Decimal
    subtotal: Decimal
    aceptada: int
    pendiente: int


class RecepcionLineaOut(Salida):
    id: UUID
    detalle_oc_id: UUID
    cantidad_recibida: int
    estado_item: str


class RecepcionOut(Salida):
    id: UUID
    orden_compra_id: UUID
    almacen_id: UUID
    fecha: datetime
    estado: str
    observaciones: str | None = None
    lineas: list[RecepcionLineaOut] = []


class OrdenDetalleOut(OrdenOut):
    total: Decimal
    lineas: list[LineaOrdenOut]
    recepciones: list[RecepcionOut]


class RecepcionLineaIn(Entrada):
    detalle_oc_id: UUID
    cantidad_recibida: int = Field(gt=0, le=1_000_000)
    estado_item: Literal["bueno", "danado", "precio_distinto"] = "bueno"


class RecepcionIn(Entrada):
    almacen_id: UUID
    observaciones: str | None = Field(None, max_length=500)
    lineas: list[RecepcionLineaIn] = Field(min_length=1, max_length=100)


class DevolucionIn(Entrada):
    detalle_recepcion_id: UUID
    cantidad: int = Field(gt=0, le=1_000_000)
    motivo: str = Field(min_length=3, max_length=300)


class DevolucionOut(Salida):
    id: UUID
    detalle_recepcion_id: UUID
    cantidad: int
    motivo: str
    fecha: date


class HistorialPrecioOut(Salida):
    id: UUID
    proveedor_id: UUID
    producto_id: UUID
    precio: Decimal
    fecha: date


class DesempenoOut(Salida):
    proveedor_id: UUID
    ordenes: int
    unidades_pedidas: int
    unidades_aceptadas: int
    unidades_rechazadas: int
    cumplimiento_pct: Decimal | None = None
    rechazo_pct: Decimal | None = None
