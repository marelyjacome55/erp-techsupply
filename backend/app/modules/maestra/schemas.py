"""Módulo Gestión Maestra: esquemas de validación (entrada y salida de la API)."""
from datetime import date
from decimal import Decimal
from uuid import UUID

from pydantic import Field

from app.core.schemas import Dinero, Texto, parcial  # noqa: F401
from app.core.schemas import Entrada as _Entrada
from app.core.schemas import Salida as _Salida


class ProveedorIn(_Entrada):
    nombre: Texto
    contacto: str | None = Field(None, max_length=200)
    direccion: str | None = Field(None, max_length=300)
    condiciones_pago: str | None = Field(None, max_length=200)
    evaluacion: int | None = Field(None, ge=1, le=5)
    activo: bool = True


class ProveedorOut(ProveedorIn, _Salida):
    id: UUID


class ProductoIn(_Entrada):
    sku: Texto
    codigo_barras: str | None = Field(None, max_length=50)
    nombre: Texto
    categoria: Texto
    linea: Texto
    proveedor_id: UUID | None = None
    precio: Dinero
    costo: Dinero
    punto_reorden: int = Field(0, ge=0)
    activo: bool = True


class ProductoOut(ProductoIn, _Salida):
    id: UUID


class ClienteIn(_Entrada):
    nombre: Texto
    contacto: str | None = Field(None, max_length=200)
    direccion: str | None = Field(None, max_length=300)
    limite_credito: Dinero = Decimal("0")
    zona_entrega: str | None = Field(None, max_length=100)
    ruta_id: UUID | None = None
    activo: bool = True


class ClienteOut(ClienteIn, _Salida):
    id: UUID


class AlmacenIn(_Entrada):
    codigo: Texto
    ubicacion: Texto
    capacidad: int | None = Field(None, gt=0)


class AlmacenOut(AlmacenIn, _Salida):
    id: UUID


class RutaEntregaIn(_Entrada):
    nombre: Texto
    transportista: str | None = Field(None, max_length=200)


class RutaEntregaOut(RutaEntregaIn, _Salida):
    id: UUID


class DepartamentoIn(_Entrada):
    nombre: Texto
    descripcion: str | None = Field(None, max_length=300)


class DepartamentoOut(DepartamentoIn, _Salida):
    id: UUID


class EmpleadoIn(_Entrada):
    nombre: Texto
    puesto: Texto
    departamento_id: UUID
    salario: Dinero
    fecha_contrato: date | None = None
    datos_personales: str | None = Field(None, max_length=1000)
    activo: bool = True


class EmpleadoOut(EmpleadoIn, _Salida):
    id: UUID
