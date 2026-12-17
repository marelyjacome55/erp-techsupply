"""Módulo Seguridad: reglas puras (sin base de datos) para administrar usuarios."""
from app.core.errors import ErrorDeNegocio

ADMIN = "admin"


def validar_cambio(*, actor_id: str, objetivo_id: str, era_admin_activo: bool, sera_admin_activo: bool,
                   activo_nuevo: bool | None, admins_activos: int) -> None:
    """Evita que el sistema se quede sin administradores o que alguien se bloquee a sí mismo."""
    if actor_id == objetivo_id and activo_nuevo is False:
        raise ErrorDeNegocio("No puedes desactivar tu propia cuenta", 409)
    if era_admin_activo and not sera_admin_activo and admins_activos <= 1:
        raise ErrorDeNegocio("Debe quedar al menos un administrador activo", 409)
