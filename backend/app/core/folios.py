"""Folios consecutivos de documentos (OC-2026-00001, FA-2026-00001, ...)."""
import re
from datetime import date
from app.core.fechas import hoy

_SECUENCIA = re.compile(r"^seq_[a-z_]+$")


def formato_folio(prefijo: str, numero: int, anio: int) -> str:
    return f"{prefijo}-{anio}-{numero:05d}"


def siguiente_folio(conn, prefijo: str, secuencia: str) -> str:
    if not _SECUENCIA.match(secuencia):  # el nombre sale del código, no del usuario
        raise ValueError(f"Secuencia no permitida: {secuencia!r}")
    n = conn.execute(f"select nextval('{secuencia}') as n").fetchone()["n"]
    return formato_folio(prefijo, n, hoy().year)
