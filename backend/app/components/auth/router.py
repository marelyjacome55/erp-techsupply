"""Endpoint de inicio de sesión (Swagger lo usa en el botón «Authorize»)."""
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel

from app.components.auth.port import AuthPort
from app.components.auth.supabase_auth import SupabaseAuth

router = APIRouter(prefix="/auth", tags=["Seguridad"])


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int | None = None


def get_auth_port() -> AuthPort:
    return SupabaseAuth()


@router.post("/login", response_model=TokenOut, summary="Iniciar sesión (correo y contraseña)")
def login(form: OAuth2PasswordRequestForm = Depends(), auth: AuthPort = Depends(get_auth_port)):
    """En el campo `username` se escribe el correo electrónico."""
    return auth.login(form.username, form.password)
