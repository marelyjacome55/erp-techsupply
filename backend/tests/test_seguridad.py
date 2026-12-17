"""Pruebas de Seguridad: reglas puras (siempre) y gestión de usuarios con la base de PRUEBA (TEST_DATABASE_URL)."""
import os
import uuid

import pytest

from app.components.auth.router import get_auth_port
from app.core.db import get_pool
from app.core.errors import ErrorDeNegocio
from app.main import app
from app.modules.seguridad import reglas, schemas

API = "/api/v1"


# ---------- reglas puras ----------
def test_no_puede_desactivarse_a_si_mismo():
    with pytest.raises(ErrorDeNegocio, match="propia cuenta"):
        reglas.validar_cambio(actor_id="a", objetivo_id="a", era_admin_activo=True, sera_admin_activo=True,
                              activo_nuevo=False, admins_activos=3)


def test_no_puede_quedar_sin_administradores():
    with pytest.raises(ErrorDeNegocio, match="al menos un administrador"):
        reglas.validar_cambio(actor_id="a", objetivo_id="b", era_admin_activo=True, sera_admin_activo=False,
                              activo_nuevo=None, admins_activos=1)


def test_si_hay_otros_administradores_se_permite_quitar_el_rol():
    reglas.validar_cambio(actor_id="a", objetivo_id="b", era_admin_activo=True, sera_admin_activo=False,
                          activo_nuevo=None, admins_activos=2)
    reglas.validar_cambio(actor_id="a", objetivo_id="b", era_admin_activo=False, sera_admin_activo=False,
                          activo_nuevo=False, admins_activos=1)


def test_esquema_valida_correo_contrasena_y_roles():
    ok = {"email": "Ana@Empresa.com", "nombre": "Ana", "password": "12345678", "roles": ["vendedor"]}
    assert schemas.UsuarioIn(**ok).email == "ana@empresa.com"
    for malo in ({"email": "sin-arroba"}, {"password": "corta"}, {"roles": []}, {"roles": ["vendedor", "vendedor"]}):
        with pytest.raises(Exception):
            schemas.UsuarioIn(**{**ok, **malo})


# ---------- integración ----------
class AuthDePrueba:
    """Proveedor de identidad falso: crea la fila en auth.users de la base de PRUEBA."""

    def __init__(self):
        self.eliminados: list[str] = []
        self.id_forzado: str | None = None

    def login(self, email, password):  # no se usa aquí
        raise NotImplementedError

    def crear_usuario(self, email, password):
        if self.id_forzado:
            return self.id_forzado
        nuevo = str(uuid.uuid4())
        with get_pool().connection() as conn:
            conn.execute("insert into auth.users(id, email) values (%s, %s)", [nuevo, email])
        return nuevo

    def eliminar_usuario(self, user_id):
        self.eliminados.append(user_id)
        with get_pool().connection() as conn:
            conn.execute("delete from auth.users where id = %s", [user_id])


@pytest.fixture
def auth_falsa():
    a = AuthDePrueba()
    app.dependency_overrides[get_auth_port] = lambda: a
    creados: list[str] = []
    a.creados = creados
    yield a
    app.dependency_overrides.pop(get_auth_port, None)
    with get_pool().connection() as conn:
        conn.execute("delete from auth.users where email like %s", ["%@seg.test"])


integracion = pytest.mark.skipif(not os.getenv("TEST_DATABASE_URL"), reason="Define TEST_DATABASE_URL para correr estas pruebas")


def cuerpo(prefijo, **extra):
    return {"email": f"{prefijo.lower()}@seg.test", "nombre": f"Usuario {prefijo}", "password": "clave-segura-1", "roles": ["vendedor"], **extra}


@integracion
def test_admin_da_de_alta_un_usuario_con_roles(client, admin, auth_falsa, prefijo):
    _, h = admin
    r = client.post(f"{API}/usuarios", json=cuerpo(prefijo, roles=["vendedor", "almacenista"]), headers=h)
    assert r.status_code == 201, r.text
    u = r.json()
    assert u["roles"] == ["almacenista", "vendedor"] and u["activo"] is True
    assert client.get(f"{API}/usuarios", params={"q": prefijo}, headers=h).json()["total"] == 1


@integracion
def test_solo_el_administrador_gestiona_usuarios(client, vendedor, auth_falsa, prefijo):
    _, h = vendedor
    assert client.get(f"{API}/usuarios", headers=h).status_code == 403
    assert client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h).status_code == 403
    assert client.get(f"{API}/usuarios/roles", headers=h).status_code == 403


@integracion
def test_correo_repetido_y_rol_inexistente(client, admin, auth_falsa, prefijo):
    _, h = admin
    assert client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h).status_code == 201
    r = client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h)
    assert r.status_code == 409 and "correo" in r.json()["detail"]
    r = client.post(f"{API}/usuarios", json=cuerpo(prefijo + "x", roles=["inventado"]), headers=h)
    assert r.status_code == 422 and "inventado" in r.json()["detail"]


@integracion
def test_si_falla_el_alta_en_la_base_se_deshace_la_cuenta_de_acceso(client, admin, auth_falsa, prefijo):
    _, h = admin
    auth_falsa.id_forzado = str(uuid.uuid4())  # no existe en auth.users -> la llave foránea falla
    r = client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h)
    assert r.status_code in (409, 422)
    assert auth_falsa.eliminados == [auth_falsa.id_forzado]
    assert client.get(f"{API}/usuarios", params={"q": prefijo}, headers=h).json()["total"] == 0


@integracion
def test_cambiar_roles_nombre_y_estado(client, admin, auth_falsa, prefijo):
    _, h = admin
    uid = client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h).json()["id"]
    r = client.patch(f"{API}/usuarios/{uid}", json={"roles": ["contador"], "nombre": "Nuevo Nombre", "activo": False}, headers=h)
    assert r.status_code == 200, r.text
    assert r.json() == {"id": uid, "email": f"{prefijo.lower()}@seg.test", "nombre": "Nuevo Nombre", "activo": False, "roles": ["contador"]}
    assert client.patch(f"{API}/usuarios/{uuid.uuid4()}", json={"nombre": "x"}, headers=h).status_code == 404
    assert client.patch(f"{API}/usuarios/{uid}", json={"roles": ["inventado"]}, headers=h).status_code == 422


@integracion
def test_un_usuario_desactivado_ya_no_puede_entrar(client, admin, auth_falsa, firmar, prefijo):
    _, h = admin
    uid = client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h).json()["id"]
    hu = {"Authorization": f"Bearer {firmar(uid)}"}
    assert client.get(f"{API}/me", headers=hu).status_code == 200
    client.patch(f"{API}/usuarios/{uid}", json={"activo": False}, headers=h)
    assert client.get(f"{API}/me", headers=hu).status_code == 403


@integracion
def test_el_admin_no_puede_desactivarse_ni_dejar_el_sistema_sin_admin(client, admin, auth_falsa):
    uid, h = admin
    assert client.patch(f"{API}/usuarios/{uid}", json={"activo": False}, headers=h).status_code == 409
    with get_pool().connection() as conn:  # deja a este admin como el único activo
        conn.execute("update usuario set activo = false where id <> %s and id in "
                     "(select usuario_id from usuario_rol ur join rol r on r.id = ur.rol_id where r.nombre = 'admin')", [uid])
    r = client.patch(f"{API}/usuarios/{uid}", json={"roles": ["vendedor"]}, headers=h)
    assert r.status_code == 409 and "administrador" in r.json()["detail"]


@integracion
def test_auditoria_registra_el_alta_y_solo_la_ve_gerencia(client, admin, vendedor, auth_falsa, prefijo):
    _, h = admin
    uid = client.post(f"{API}/usuarios", json=cuerpo(prefijo), headers=h).json()["id"]
    r = client.get(f"{API}/auditoria", params={"tabla_origen": "usuario", "registro_id": uid}, headers=h)
    assert r.status_code == 200 and r.json()["total"] >= 1 and r.json()["items"][0]["accion"] == "INSERT"
    assert client.get(f"{API}/auditoria", headers=vendedor[1]).status_code == 403


# ---------- adaptador de Supabase (sin internet: se simula httpx) ----------
class Resp:
    def __init__(self, status, texto="", datos=None):
        self.status_code, self.text, self._d = status, texto, datos or {}

    def json(self):
        return self._d


@pytest.fixture
def con_llave(monkeypatch):
    from app.components.auth import supabase_auth
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "supabase_secret_key", "sb_secret_prueba")
    return supabase_auth


def test_adaptador_crea_la_cuenta_con_la_llave_secreta(con_llave, monkeypatch):
    visto = {}

    def post(url, headers, json, timeout):
        visto.update(url=url, headers=headers, json=json)
        return Resp(200, datos={"id": "abc"})

    monkeypatch.setattr(con_llave.httpx, "post", post)
    assert con_llave.SupabaseAuth().crear_usuario("a@b.com", "12345678") == "abc"
    assert visto["url"].endswith("/auth/v1/admin/users") and visto["headers"]["Authorization"] == "Bearer sb_secret_prueba"
    assert visto["json"] == {"email": "a@b.com", "password": "12345678", "email_confirm": True}


@pytest.mark.parametrize("respuesta,codigo", [
    (Resp(422, '{"error_code":"email_exists"}'), 409), (Resp(422, "otro"), 422), (Resp(500), 502)])
def test_adaptador_traduce_errores(con_llave, monkeypatch, respuesta, codigo):
    from fastapi import HTTPException

    monkeypatch.setattr(con_llave.httpx, "post", lambda *a, **k: respuesta)
    with pytest.raises(HTTPException) as e:
        con_llave.SupabaseAuth().crear_usuario("a@b.com", "12345678")
    assert e.value.status_code == codigo


def test_adaptador_exige_llave_secreta_y_tolera_fallas_al_borrar(monkeypatch):
    from fastapi import HTTPException

    from app.components.auth import supabase_auth
    from app.core.config import get_settings

    monkeypatch.setattr(get_settings(), "supabase_secret_key", "")
    with pytest.raises(HTTPException) as e:
        supabase_auth.SupabaseAuth().crear_usuario("a@b.com", "12345678")
    assert e.value.status_code == 500
    monkeypatch.setattr(get_settings(), "supabase_secret_key", "k")

    def falla(*a, **k):
        raise supabase_auth.httpx.ConnectError("sin red")

    monkeypatch.setattr(supabase_auth.httpx, "delete", falla)
    supabase_auth.SupabaseAuth().eliminar_usuario("abc")  # no debe lanzar
