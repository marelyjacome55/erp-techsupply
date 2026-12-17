"""Pruebas de integración: API completa contra una base PostgreSQL de PRUEBA.

Se activan definiendo TEST_DATABASE_URL (base con 01_schema.sql ya ejecutado).
Nunca uses la base real del proyecto para esto.
"""
import os
import uuid

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.skipif(
    not os.getenv("TEST_DATABASE_URL"), reason="Define TEST_DATABASE_URL para correr estas pruebas"
)

from app.core.db import get_pool  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture
def prefijo():
    return "T" + uuid.uuid4().hex[:8].upper()


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def _crear_usuario(rol: str) -> str:
    uid = str(uuid.uuid4())
    with get_pool().connection() as conn:
        conn.execute("insert into auth.users(id) values (%s)", [uid])
        conn.execute("insert into usuario(id, email, nombre) values (%s, %s, %s)", [uid, f"{uid}@erp.test", rol])
        conn.execute(
            "insert into usuario_rol(usuario_id, rol_id) select %s, id from rol where nombre = %s", [uid, rol]
        )
    return uid


@pytest.fixture
def admin(client, firmar):
    uid = _crear_usuario("admin")
    yield uid, {"Authorization": f"Bearer {firmar(uid)}"}
    with get_pool().connection() as conn:
        conn.execute("delete from auth.users where id = %s", [uid])


@pytest.fixture
def vendedor(client, firmar):
    uid = _crear_usuario("vendedor")
    yield uid, {"Authorization": f"Bearer {firmar(uid)}"}
    with get_pool().connection() as conn:
        conn.execute("delete from auth.users where id = %s", [uid])


@pytest.fixture(autouse=True)
def limpiar(prefijo):
    yield
    with get_pool().connection() as conn:
        conn.execute("delete from stock where producto_id in (select id from producto where sku like %s)", [prefijo + "%"])
        conn.execute("delete from producto where sku like %s", [prefijo + "%"])
        conn.execute("delete from almacen where codigo like %s", [prefijo + "%"])
        conn.execute("delete from proveedor where nombre like %s", [prefijo + "%"])


def producto(prefijo, n=1, **extra):
    return {"sku": f"{prefijo}-{n}", "nombre": f"Memoria {prefijo} {n}", "categoria": f"Cat{prefijo}",
            "linea": "Componentes", "precio": f"{n * 100}.00", "costo": "50", **extra}


def test_health(client):
    assert client.get("/health").json() == {"estado": "ok", "base_de_datos": "ok"}


def test_me_devuelve_roles(client, admin):
    _, h = admin
    r = client.get("/api/v1/me", headers=h)
    assert r.status_code == 200 and r.json()["roles"] == ["admin"]


def test_token_de_usuario_no_registrado_es_403(client, firmar):
    r = client.get("/api/v1/productos", headers={"Authorization": f"Bearer {firmar(str(uuid.uuid4()))}"})
    assert r.status_code == 403


def test_listado_busqueda_filtro_orden_y_paginacion(client, admin, prefijo):
    _, h = admin
    for n in (1, 2, 3):
        assert client.post("/api/v1/productos", json=producto(prefijo, n), headers=h).status_code == 201
    r = client.get("/api/v1/productos", params={"q": prefijo, "sort": "-precio", "limit": 2}, headers=h).json()
    assert r["total"] == 3 and len(r["items"]) == 2
    assert [i["sku"] for i in r["items"]] == [f"{prefijo}-3", f"{prefijo}-2"]
    pag2 = client.get("/api/v1/productos", params={"q": prefijo, "sort": "-precio", "limit": 2, "offset": 2}, headers=h).json()
    assert [i["sku"] for i in pag2["items"]] == [f"{prefijo}-1"]
    filtrado = client.get("/api/v1/productos", params={"categoria": f"Cat{prefijo}"}, headers=h).json()
    assert filtrado["total"] == 3


@pytest.mark.parametrize("params", [{"sort": "password"}, {"inexistente": "1"}, {"limit": 0}, {"limit": 1000}])
def test_consultas_invalidas_responden_422(client, admin, params):
    _, h = admin
    assert client.get("/api/v1/productos", params=params, headers=h).status_code == 422


def test_validaciones_de_creacion(client, admin, prefijo):
    _, h = admin
    assert client.post("/api/v1/productos", json=producto(prefijo, precio="-5"), headers=h).status_code == 422
    assert client.post("/api/v1/productos", json={**producto(prefijo), "extra": 1}, headers=h).status_code == 422
    assert client.post("/api/v1/productos", json={"sku": "x"}, headers=h).status_code == 422
    sin_proveedor = producto(prefijo, proveedor_id=str(uuid.uuid4()))
    assert client.post("/api/v1/productos", json=sin_proveedor, headers=h).status_code == 422


def test_sku_duplicado_responde_409(client, admin, prefijo):
    _, h = admin
    assert client.post("/api/v1/productos", json=producto(prefijo), headers=h).status_code == 201
    r = client.post("/api/v1/productos", json=producto(prefijo), headers=h)
    assert r.status_code == 409 and "duplicado" in r.json()["detail"].lower()


def test_actualizar_y_baja_logica(client, admin, prefijo):
    _, h = admin
    p = client.post("/api/v1/productos", json=producto(prefijo), headers=h).json()
    r = client.patch(f"/api/v1/productos/{p['id']}", json={"precio": "999.99"}, headers=h)
    assert r.status_code == 200 and r.json()["precio"] == "999.99"
    assert client.patch(f"/api/v1/productos/{p['id']}", json={}, headers=h).status_code == 422
    assert client.delete(f"/api/v1/productos/{p['id']}", headers=h).status_code == 204
    assert client.get(f"/api/v1/productos/{p['id']}", headers=h).json()["activo"] is False
    assert client.get(f"/api/v1/productos/{uuid.uuid4()}", headers=h).status_code == 404
    assert client.get("/api/v1/productos/no-es-uuid", headers=h).status_code == 422


def test_permisos_por_rol(client, vendedor, prefijo):
    _, h = vendedor
    assert client.get("/api/v1/productos", headers=h).status_code == 200
    assert client.post("/api/v1/productos", json=producto(prefijo), headers=h).status_code == 403
    assert client.get("/api/v1/empleados", headers=h).status_code == 403
    assert client.post("/api/v1/clientes", json={"nombre": "Cliente " + prefijo}, headers=h).status_code == 201
    with get_pool().connection() as conn:
        conn.execute("delete from cliente where nombre = %s", ["Cliente " + prefijo])


def test_auditoria_registra_quien_hizo_el_cambio(client, admin, prefijo):
    uid, h = admin
    p = client.post("/api/v1/productos", json=producto(prefijo), headers=h).json()
    client.patch(f"/api/v1/productos/{p['id']}", json={"nombre": "Otro nombre"}, headers=h)
    with get_pool().connection() as conn:
        filas = conn.execute(
            "select accion, usuario_id::text as u from auditoria where registro_id = %s order by fecha", [p["id"]]
        ).fetchall()
    assert [f["accion"] for f in filas] == ["INSERT", "UPDATE"]
    assert all(f["u"] == uid for f in filas)


def test_eliminar_registro_en_uso_responde_409(client, admin, prefijo):
    _, h = admin
    alm = client.post("/api/v1/almacenes", json={"codigo": f"{prefijo}-A", "ubicacion": "Bodega"}, headers=h).json()
    p = client.post("/api/v1/productos", json=producto(prefijo), headers=h).json()
    with get_pool().connection() as conn:
        conn.execute("insert into stock(producto_id, almacen_id, cantidad) values (%s, %s, 5)", [p["id"], alm["id"]])
    r = client.delete(f"/api/v1/almacenes/{alm['id']}", headers=h)
    assert r.status_code == 409 and "dependen" in r.json()["detail"]
