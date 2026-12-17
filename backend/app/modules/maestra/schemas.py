"""Módulo Gestión Maestra: esquemas de validación (entrada y salida de la API)."""
from datetime import date
from decimal import Decimal
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, create_model

Texto = Annotated[str, Field(min_length=1, max_length=200)]
Dinero = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]


class _Entrada(BaseModel):
    # extra="forbid": rechaza campos desconocidos en lugar de ignorarlos en silencio
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class _Salida(BaseModel):
    model_config = ConfigDict(extra="ignore")


def parcial(modelo: type[BaseModel], nombre: str) -> type[BaseModel]:
    """Versión de un esquema con todos los campos opcionales (para PATCH)."""

    def opcional(campo):
        tipo = Annotated[(campo.annotation, *campo.metadata)] if campo.metadata else campo.annotation
        return tipo | None

    campos = {n: (opcional(f), None) for n, f in modelo.model_fields.items()}
    return create_model(nombre, __config__=modelo.model_config, **campos)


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
