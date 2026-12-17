"""Esquemas de validación y respuesta de Contabilidad."""
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal
from uuid import UUID

from pydantic import Field, field_validator, model_validator

from app.core.schemas import Dinero, Entrada, Salida, Texto, parcial
from app.core.fechas import hoy

Codigo = Annotated[str, Field(pattern=r"^[0-9]{3,10}$", description="Solo dígitos, p. ej. 105")]
NATURALEZA_DE = {"activo": "deudora", "gasto": "deudora", "pasivo": "acreedora", "capital": "acreedora", "ingreso": "acreedora"}


class CuentaIn(Entrada):
    codigo: Codigo
    nombre: Texto
    tipo: Literal["activo", "pasivo", "capital", "ingreso", "gasto"]
    naturaleza: Literal["deudora", "acreedora"]
    nivel: int = Field(1, ge=1, le=6)

    @model_validator(mode="after")
    def naturaleza_coherente(self):
        if NATURALEZA_DE[self.tipo] != self.naturaleza:
            raise ValueError(f"Una cuenta de {self.tipo} tiene naturaleza {NATURALEZA_DE[self.tipo]}")
        return self


CuentaUpdate = parcial(CuentaIn, "CuentaUpdate")


class CuentaOut(Salida):
    id: UUID
    codigo: str
    nombre: str
    tipo: str
    naturaleza: str
    nivel: int


class PeriodoOut(Salida):
    id: UUID
    nombre: str
    inicio: date
    fin: date
    cerrado: bool


class LineaAsientoIn(Entrada):
    cuenta: Codigo
    debe: Dinero = Decimal("0")
    haber: Dinero = Decimal("0")


class AsientoIn(Entrada):
    descripcion: str = Field(min_length=3, max_length=300)
    fecha: date | None = None
    referencia: str | None = Field(None, max_length=100)
    lineas: list[LineaAsientoIn] = Field(min_length=2, max_length=50)

    @field_validator("fecha")
    @classmethod
    def no_futura(cls, v):
        if v and v > hoy():
            raise ValueError("La fecha del asiento no puede ser futura")
        return v


class AsientoOut(Salida):
    id: UUID
    numero: str
    periodo_id: UUID
    fecha: date
    descripcion: str
    referencia: str | None = None


class LineaAsientoOut(Salida):
    cuenta: str
    nombre: str
    debe: Decimal
    haber: Decimal


class AsientoDetalleOut(AsientoOut):
    lineas: list[LineaAsientoOut]
    total: Decimal


class MovimientoMayorOut(Salida):
    fecha: date
    numero: str
    descripcion: str
    debe: Decimal
    haber: Decimal
    saldo: Decimal


class MayorOut(Salida):
    cuenta: str
    nombre: str
    naturaleza: str
    movimientos: list[MovimientoMayorOut]
    saldo_final: Decimal


class FilaBalanzaOut(Salida):
    codigo: str
    nombre: str
    tipo: str
    debe: Decimal
    haber: Decimal
    saldo: Decimal


class BalanzaOut(Salida):
    filas: list[FilaBalanzaOut]
    total_debe: Decimal
    total_haber: Decimal
    cuadra: bool


class PresupuestoIn(Entrada):
    departamento_id: UUID
    ejercicio: int = Field(ge=2000, le=2100)
    monto: Dinero


PresupuestoUpdate = parcial(PresupuestoIn, "PresupuestoUpdate")


class PresupuestoOut(Salida):
    id: UUID
    departamento_id: UUID
    ejercicio: int
    monto: Decimal


class CuentaPagarOut(Salida):
    id: UUID
    proveedor_id: UUID
    proveedor: str
    recepcion_id: UUID
    folio: str
    fecha: date
    vencimiento: date
    monto: Decimal
    pagado: Decimal
    saldo: Decimal
    vencida: bool


class PagoProveedorIn(Entrada):
    monto: Decimal = Field(gt=0, max_digits=14, decimal_places=2)
    medio: Literal["efectivo", "transferencia", "tarjeta"]


class PagoProveedorOut(Salida):
    id: UUID
    cuenta_pagar_id: UUID
    monto: Decimal
    fecha: date
    medio: str
    saldo_restante: Decimal
