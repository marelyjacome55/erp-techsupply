"""Pruebas unitarias del bus de eventos (patrón Observer)."""
from app.components import events


def test_publicar_llama_a_los_suscriptores_en_orden():
    llamadas = []
    events.suscribir("prueba.orden", lambda conn, **d: llamadas.append(("uno", conn, d)))
    events.suscribir("prueba.orden", lambda conn, **d: llamadas.append(("dos", conn, d)))
    events.publicar("prueba.orden", "CONEXION", dato=1)
    assert [l[0] for l in llamadas] == ["uno", "dos"]
    assert llamadas[0][1:] == ("CONEXION", {"dato": 1})


def test_suscribir_es_idempotente():
    conteo = []

    def manejador(conn, **_):
        conteo.append(1)

    events.suscribir("prueba.idem", manejador)
    events.suscribir("prueba.idem", manejador)
    events.publicar("prueba.idem", None)
    assert len(conteo) == 1


def test_evento_sin_suscriptores_no_falla():
    events.publicar("prueba.nadie", None, x=1)


def test_un_manejador_que_falla_propaga_el_error():
    import pytest

    def malo(conn, **_):
        raise RuntimeError("falló")

    events.suscribir("prueba.error", malo)
    with pytest.raises(RuntimeError):
        events.publicar("prueba.error", None)
