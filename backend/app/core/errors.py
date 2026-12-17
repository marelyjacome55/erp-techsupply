"""Traduce errores de la base de datos a respuestas HTTP claras para el usuario."""
import logging

import psycopg
from fastapi import Request
from fastapi.responses import JSONResponse
from psycopg import errors as pg

log = logging.getLogger("erp")


def traducir(exc: psycopg.Error) -> tuple[int, str]:
    """Devuelve (código HTTP, mensaje) para un error de PostgreSQL."""
    diag = exc.diag
    detalle = (diag.message_detail or "").strip()
    if isinstance(exc, pg.UniqueViolation):
        return 409, f"Registro duplicado. {detalle}".strip()
    if isinstance(exc, pg.ForeignKeyViolation):
        if "insert or update" in (diag.message_primary or ""):
            return 422, f"Referencia inexistente. {detalle}".strip()
        return 409, "No se puede eliminar: otros registros dependen de éste."
    if isinstance(exc, pg.NotNullViolation):
        return 422, f"Falta un campo obligatorio: {diag.column_name or 'desconocido'}."
    if isinstance(exc, pg.CheckViolation):
        return 422, "Un valor no cumple las reglas de validación de la base de datos."
    if isinstance(exc, (pg.InvalidTextRepresentation, pg.NumericValueOutOfRange)):
        return 422, "Un valor tiene un formato o rango inválido."
    if isinstance(exc, pg.RaiseException):  # reglas de negocio de los triggers
        return 409, (diag.message_primary or "Regla de negocio incumplida.").strip()
    return 500, "Error interno de base de datos."


def database_error_handler(_: Request, exc: psycopg.Error) -> JSONResponse:
    status, mensaje = traducir(exc)
    if status == 500:
        log.exception("Error de base de datos", exc_info=exc)
    return JSONResponse(status_code=status, content={"detail": mensaje})


class ErrorDeNegocio(Exception):
    """Una regla del negocio impide la operación (se responde con el código indicado)."""

    def __init__(self, detalle: str, status_code: int = 409) -> None:
        super().__init__(detalle)
        self.detalle = detalle
        self.status_code = status_code


class NoEncontrado(ErrorDeNegocio):
    def __init__(self, detalle: str = "Registro no encontrado") -> None:
        super().__init__(detalle, 404)


def error_de_negocio_handler(_: Request, exc: ErrorDeNegocio) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detalle})
