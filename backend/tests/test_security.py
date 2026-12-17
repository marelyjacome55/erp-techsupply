"""Pruebas unitarias de autenticación y autorización."""
import time

import jwt
import pytest
from fastapi import HTTPException

from app.components.auth import security


def test_token_valido(firmar):
    claims = security.decode_token(firmar("usuario-1"))
    assert claims["sub"] == "usuario-1"


def test_token_expirado(firmar):
    with pytest.raises(HTTPException) as e:
        security.decode_token(firmar("u", expira_en=-10))
    assert e.value.status_code == 401


def test_token_con_audiencia_incorrecta(firmar):
    with pytest.raises(HTTPException) as e:
        security.decode_token(firmar("u", aud="otra"))
    assert e.value.status_code == 401


def test_token_firmado_con_otra_llave(firmar):
    from cryptography.hazmat.primitives.asymmetric import ec
    falsa = ec.generate_private_key(ec.SECP256R1())
    token = jwt.encode({"sub": "u", "aud": "authenticated", "exp": int(time.time()) + 60}, falsa, algorithm="ES256")
    with pytest.raises(HTTPException) as e:
        security.decode_token(token)
    assert e.value.status_code == 401


def test_token_basura(firmar):
    with pytest.raises(HTTPException) as e:
        security.decode_token("no-es-un-jwt")
    assert e.value.status_code == 401


def test_sin_token_responde_401():
    with pytest.raises(HTTPException) as e:
        security.current_user(None)
    assert e.value.status_code == 401


@pytest.mark.parametrize("roles,permitidos,esperado", [
    ({"admin"}, ("comprador",), True),
    ({"comprador"}, ("comprador",), True),
    ({"vendedor"}, ("comprador",), False),
    (set(), ("comprador",), False),
    ({"vendedor"}, (), False),
    ({"admin"}, (), True),
])
def test_has_access(roles, permitidos, esperado):
    assert security.has_access(frozenset(roles), permitidos) is esperado
