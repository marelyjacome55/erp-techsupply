"""C-01 Autenticación y autorización: valida el token de Supabase y los roles del ERP."""
from dataclasses import dataclass
from functools import lru_cache

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import PyJWKClient
from jwt.exceptions import PyJWKClientConnectionError

from app.core.config import get_settings
from app.core.db import get_pool

ADMIN = "admin"
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login", auto_error=False)


@dataclass(frozen=True)
class CurrentUser:
    id: str
    email: str
    roles: frozenset[str]


@lru_cache
def _jwks_client() -> PyJWKClient:
    """Cliente que descarga (y guarda en caché) las llaves públicas de Supabase."""
    s = get_settings()
    headers = {"apikey": s.supabase_publishable_key} if s.supabase_publishable_key else None
    return PyJWKClient(
        f"{s.supabase_url.rstrip('/')}/auth/v1/.well-known/jwks.json",
        headers=headers,
        cache_keys=True,
    )


def decode_token(token: str) -> dict:
    """Verifica firma, vigencia y audiencia del JWT. Lanza 401 si no es válido."""
    try:
        llave = _jwks_client().get_signing_key_from_jwt(token).key
        return jwt.decode(token, llave, algorithms=["ES256", "RS256"], audience="authenticated")
    except PyJWKClientConnectionError as exc:
        raise HTTPException(503, "No se pudo verificar la sesión; intenta de nuevo") from exc
    except jwt.PyJWTError as exc:
        raise HTTPException(
            401, "Sesión inválida o expirada", headers={"WWW-Authenticate": "Bearer"}
        ) from exc


def has_access(user_roles: frozenset[str], allowed: tuple[str, ...]) -> bool:
    """Función pura: el administrador siempre pasa; el resto necesita algún rol permitido."""
    return bool(user_roles & {ADMIN, *allowed})


def current_user(token: str | None = Depends(oauth2_scheme)) -> CurrentUser:
    if not token:
        raise HTTPException(401, "Falta iniciar sesión", headers={"WWW-Authenticate": "Bearer"})
    claims = decode_token(token)
    with get_pool().connection() as conn:
        fila = conn.execute(
            "select email, activo from usuario where id = %s", [claims["sub"]]
        ).fetchone()
        if fila is None or not fila["activo"]:
            raise HTTPException(403, "Tu usuario no está registrado o está inactivo en el ERP")
        roles = conn.execute(
            "select r.nombre from usuario_rol ur join rol r on r.id = ur.rol_id "
            "where ur.usuario_id = %s",
            [claims["sub"]],
        ).fetchall()
    return CurrentUser(
        id=claims["sub"], email=fila["email"], roles=frozenset(r["nombre"] for r in roles)
    )


def require_roles(*allowed: str):
    """Dependencia que exige alguno de los roles indicados (el admin siempre pasa)."""

    def dependency(user: CurrentUser = Depends(current_user)) -> CurrentUser:
        if not has_access(user.roles, allowed):
            raise HTTPException(403, "No tienes permiso para esta operación")
        return user

    return dependency
