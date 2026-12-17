"""Piezas de validación compartidas por todos los módulos."""
from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, create_model

Texto = Annotated[str, Field(min_length=1, max_length=200)]
Dinero = Annotated[Decimal, Field(ge=0, max_digits=14, decimal_places=2)]


class Entrada(BaseModel):
    # extra="forbid": rechaza campos desconocidos en lugar de ignorarlos en silencio
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")


class Salida(BaseModel):
    model_config = ConfigDict(extra="ignore")


def parcial(modelo: type[BaseModel], nombre: str) -> type[BaseModel]:
    """Versión de un esquema con todos los campos opcionales (para PATCH)."""

    def opcional(campo):
        tipo = Annotated[(campo.annotation, *campo.metadata)] if campo.metadata else campo.annotation
        return tipo | None

    campos = {n: (opcional(f), None) for n, f in modelo.model_fields.items()}
    return create_model(nombre, __config__=modelo.model_config, **campos)
