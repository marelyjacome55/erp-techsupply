"""C-01 Autenticación: contrato (puerto) que cualquier proveedor de identidad debe cumplir."""
from typing import Protocol


class AuthPort(Protocol):
    def login(self, email: str, password: str) -> dict:
        """Devuelve {'access_token', 'token_type', 'expires_in'} o lanza HTTPException 401."""
        ...
