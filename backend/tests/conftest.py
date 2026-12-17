"""Configuración común de las pruebas."""
import os

# Las pruebas NUNCA tocan tu base real: si defines TEST_DATABASE_URL, se usa esa.
os.environ.setdefault("SUPABASE_URL", "https://prueba.supabase.co")
os.environ.setdefault("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_prueba")
os.environ.setdefault("DATABASE_URL", "postgresql://prueba:prueba@localhost:5432/prueba")
if os.getenv("TEST_DATABASE_URL"):
    os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]

import time
from types import SimpleNamespace

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import ec

from app.components.auth import security


@pytest.fixture(scope="session")
def llave_ec():
    return ec.generate_private_key(ec.SECP256R1())


@pytest.fixture
def firmar(llave_ec, monkeypatch):
    """Devuelve una función que fabrica tokens firmados como lo haría Supabase."""
    publica = llave_ec.public_key()
    cliente = SimpleNamespace(get_signing_key_from_jwt=lambda _t: SimpleNamespace(key=publica))
    monkeypatch.setattr(security, "_jwks_client", lambda: cliente)

    def _firmar(sub: str, *, aud: str = "authenticated", expira_en: int = 3600) -> str:
        carga = {"sub": sub, "aud": aud, "exp": int(time.time()) + expira_en, "role": "authenticated"}
        return jwt.encode(carga, llave_ec, algorithm="ES256")

    return _firmar
