"""Prueba del endpoint de login con un proveedor de identidad falso (no usa internet)."""
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.components.auth.router import get_auth_port
from app.main import app


class AuthFalsa:
    def login(self, email, password):
        if (email, password) != ("ok@erp.test", "secreto"):
            raise HTTPException(401, "Correo o contraseña incorrectos")
        return {"access_token": "tok", "token_type": "bearer", "expires_in": 3600}


def test_login_correcto_e_incorrecto():
    app.dependency_overrides[get_auth_port] = lambda: AuthFalsa()
    try:
        c = TestClient(app)
        r = c.post("/auth/login", data={"username": "ok@erp.test", "password": "secreto"})
        assert r.status_code == 200 and r.json()["access_token"] == "tok"
        r = c.post("/auth/login", data={"username": "ok@erp.test", "password": "mal"})
        assert r.status_code == 401
        assert c.post("/auth/login", data={"username": "x"}).status_code == 422
    finally:
        app.dependency_overrides.clear()


def test_endpoint_protegido_sin_token_responde_401():
    r = TestClient(app).get("/api/v1/productos")
    assert r.status_code == 401
    assert r.json()["detail"] == "Falta iniciar sesión"
