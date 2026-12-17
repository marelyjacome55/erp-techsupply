"""Módulo Seguridad: esquemas de validación."""
from typing import Annotated
from uuid import UUID

from pydantic import Field, field_validator

from app.core.schemas import Entrada, Salida, Texto

Correo = Annotated[str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", max_length=200, description="correo@empresa.com")]


def _roles_unicos(roles: list[str] | None) -> list[str] | None:
    if roles is not None and len(roles) != len(set(roles)):
        raise ValueError("Hay roles repetidos")
    return roles


class UsuarioIn(Entrada):
    email: Correo
    nombre: Texto
    password: str = Field(min_length=8, max_length=72, description="Contraseña inicial (mínimo 8 caracteres)")
    roles: list[str] = Field(min_length=1, max_length=7)

    _unicos = field_validator("roles")(_roles_unicos)

    @field_validator("email")
    @classmethod
    def minusculas(cls, v: str) -> str:
        return v.lower()


class UsuarioPatch(Entrada):
    nombre: Texto | None = None
    activo: bool | None = None
    roles: list[str] | None = Field(None, min_length=1, max_length=7)

    _unicos = field_validator("roles")(_roles_unicos)


class UsuarioOut(Salida):
    id: UUID
    email: str
    nombre: str
    activo: bool
    roles: list[str]
