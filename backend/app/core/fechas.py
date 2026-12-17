"""Fecha y hora de la empresa.

Todo el sistema usa la zona horaria configurada (TIMEZONE en .env, por defecto Ciudad de México),
sin depender del reloj del servidor ni del de la base de datos (que suele estar en UTC).
"""
from datetime import date, datetime
from zoneinfo import ZoneInfo

from app.core.config import get_settings


def zona() -> ZoneInfo:
    return ZoneInfo(get_settings().timezone)


def ahora() -> datetime:
    return datetime.now(zona())


def hoy() -> date:
    return ahora().date()
