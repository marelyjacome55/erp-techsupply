"""Esquemas de validación y respuesta de Ventas."""
from datetime import date
from decimal import Decimal
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator

from app.core.schemas import Dinero, Entrada, Salida


def _sin_repetidos(lineas):
    ids = [l.producto_id for l in lineas]
    if len(ids) != len(set(ids)):
        raise ValueError("Un producto aparece más de una vez")
    return lineas


class LineaCotizacionIn(Entrada):
    producto_id: UUID
    cantidad: int = Field(gt=0, le=1_000_000)
    precio_unitario: Dinero | None = Field(None, description="Si se omite se usa el precio de lista del producto")


class CotizacionIn(Entrada):
    cliente_id: UUID
    vigencia: date
    lineas: list[LineaCotizacionIn] = Field(min_length=1, max_length=100)

    _unicos = field_validator("lineas")(_sin_repetidos)


class LineaOrdenVentaIn(LineaCotizacionIn):
    descuento: Dinero = Decimal("0")


class OrdenVentaIn(Entrada):
    cliente_id: UUID
    vendedor_id: UUID | None = Field(None, description="Empleado que vendió (para su comisión)")
    lineas: list[LineaOrdenVentaIn] = Field(min_length=1, max_length=100)

    _unicos = field_validator("lineas")(_sin_repetidos)


class ConvertirIn(Entrada):
    vendedor_id: UUID | None = None


class EnvioIn(Entrada):
    ruta_id: UUID | None = Field(None, description="Si se omite, la ruta del cliente")
    guia: str | None = Field(None, max_length=100)


class PagoIn(Entrada):
    monto: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    medio: Literal["efectivo", "transferencia", "tarjeta"]


# ----- respuestas -----
class CotizacionOut(Salida):
    id: UUID
    folio: str
    cliente_id: UUID
    fecha: date
    vigencia: date
    estado: str


class LineaVentaOut(Salida):
    id: UUID
    producto_id: UUID
    sku: str
    nombre: str
    cantidad: int
    precio_unitario: Decimal
    descuento: Decimal = Decimal("0")
    subtotal: Decimal
    almacen_id: UUID | None = None


class CotizacionDetalleOut(CotizacionOut):
    subtotal: Decimal
    impuestos: Decimal
    total: Decimal
    lineas: list[LineaVentaOut]


class OrdenVentaOut(Salida):
    id: UUID
    folio: str
    cliente_id: UUID
    cotizacion_id: UUID | None = None
    vendedor_id: UUID | None = None
    fecha: date
    comision: Decimal
    estado: str


class FacturaOut(Salida):
    id: UUID
    folio: str
    orden_venta_id: UUID
    orden_folio: str
    cliente_id: UUID
    cliente: str
    fecha: date
    subtotal: Decimal
    impuestos: Decimal
    total: Decimal
    pagado: Decimal
    saldo: Decimal
    pagada: bool


class EnvioOut(Salida):
    id: UUID
    orden_venta_id: UUID
    ruta_id: UUID | None = None
    remision: str
    guia: str | None = None
    estado: str


class OrdenVentaDetalleOut(OrdenVentaOut):
    subtotal: Decimal
    impuestos: Decimal
    total: Decimal
    lineas: list[LineaVentaOut]
    factura: FacturaOut | None = None
    envio: EnvioOut | None = None


class PagoOut(Salida):
    id: UUID
    factura_id: UUID
    monto: Decimal
    fecha: date
    medio: str


class PagoRegistradoOut(PagoOut):
    saldo_restante: Decimal


class CreditoOut(Salida):
    cliente_id: UUID
    cliente: str
    limite_credito: Decimal
    saldo_facturado: Decimal
    pendiente_de_facturar: Decimal
    adeudo_total: Decimal
    credito_disponible: Decimal


class FacturaPendienteOut(Salida):
    folio: str
    cliente: str
    fecha: date
    dias: int
    antiguedad: str
    saldo: Decimal


class CuentasPorCobrarOut(Salida):
    total: Decimal
    por_antiguedad: dict[str, Decimal]
    facturas: list[FacturaPendienteOut]
