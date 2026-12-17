"""C-01 Autenticación: contrato (puerto) que cualquier proveedor de identidad debe cumplir."""
from typing import Protocol


class AuthPort(Protocol):
    def login(self, email: str, password: str) -> dict:
        """Devuelve {'access_token', 'token_type', 'expires_in'} o lanza HTTPException 401."""
        ...

    def crear_usuario(self, email: str, password: str) -> str:
        """Crea la cuenta en el proveedor de identidad y devuelve su id (UUID). Lanza 409 si el correo ya existe."""
        ...

    def eliminar_usuario(self, user_id: str) -> None:
        """Borra la cuenta (se usa para deshacer un alta que falló a medias)."""
        ...
