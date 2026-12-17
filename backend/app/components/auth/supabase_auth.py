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

    # ----- administración de cuentas (usa la llave secreta; solo se invoca desde el backend) -----
    @staticmethod
    def _admin() -> tuple[str, dict]:
        s = get_settings()
        if not s.supabase_secret_key:
            raise HTTPException(500, "Falta SUPABASE_SECRET_KEY en el archivo .env")
        base = f"{s.supabase_url.rstrip('/')}/auth/v1/admin/users"
        return base, {"apikey": s.supabase_secret_key, "Authorization": f"Bearer {s.supabase_secret_key}"}

    def crear_usuario(self, email: str, password: str) -> str:
        base, headers = self._admin()
        try:
            r = httpx.post(base, headers=headers, timeout=10,
                           json={"email": email, "password": password, "email_confirm": True})
        except httpx.HTTPError as exc:
            raise HTTPException(502, "No se pudo contactar al servicio de autenticación") from exc
        if r.status_code in (409, 422) and any(p in r.text.lower() for p in ("email_exists", "already", "registered")):
            raise HTTPException(409, "Ya existe una cuenta con ese correo")
        if r.status_code == 422:
            raise HTTPException(422, "El proveedor de identidad rechazó el correo o la contraseña")
        if r.status_code not in (200, 201):
            raise HTTPException(502, "El servicio de autenticación respondió con un error")
        return r.json()["id"]

    def eliminar_usuario(self, user_id: str) -> None:
        base, headers = self._admin()
        try:
            httpx.delete(f"{base}/{user_id}", headers=headers, timeout=10)
        except httpx.HTTPError:
            pass  # mejor esfuerzo: si falla, la cuenta huérfana se puede borrar desde el panel de Supabase
