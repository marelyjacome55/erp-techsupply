"""C-01 Autenticación: adaptador que usa Supabase Auth (GoTrue)."""
import httpx
from fastapi import HTTPException

from app.core.config import get_settings


class SupabaseAuth:
    def login(self, email: str, password: str) -> dict:
        s = get_settings()
        if not s.supabase_publishable_key:
            raise HTTPException(500, "Falta SUPABASE_PUBLISHABLE_KEY en el archivo .env")
        try:
            r = httpx.post(
                f"{s.supabase_url.rstrip('/')}/auth/v1/token",
                params={"grant_type": "password"},
                headers={"apikey": s.supabase_publishable_key},
                json={"email": email, "password": password},
                timeout=10,
            )
        except httpx.HTTPError as exc:
            raise HTTPException(502, "No se pudo contactar al servicio de autenticación") from exc
        if r.status_code in (400, 401, 422):
            raise HTTPException(401, "Correo o contraseña incorrectos")
        if r.status_code != 200:
            raise HTTPException(502, "El servicio de autenticación respondió con un error")
        datos = r.json()
        return {
            "access_token": datos["access_token"],
            "token_type": "bearer",
            "expires_in": datos.get("expires_in"),
        }
