"""Pruebas unitarias de inventario: ABC, rotación, ajustes, consulta de existencias y validaciones."""
from decimal import Decimal
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.modules.inventario import analisis, consultas, schemas as s


def test_abc_clasifica_por_valor_acumulado():
    valores = [("a", Decimal(700)), ("b", Decimal(200)), ("c", Decimal(60)), ("d", Decimal(40))]
    r = analisis.clasificar_abc(valores)
    # a: 0 % antes -> A; b: 70 % antes -> A; c: 90 % antes -> B; d: 96 % antes -> C
    assert [r[k][0] for k in "abcd"] == ["A", "A", "B", "C"]
    assert r["a"][1] == Decimal("70.0") and r["b"][1] == Decimal("90.0") and r["d"][1] == Decimal("100.0")


def test_abc_el_producto_dominante_siempre_es_a():
    r = analisis.clasificar_abc([("x", Decimal(950)), ("y", Decimal(50))])
    assert r["x"][0] == "A" and r["y"][0] == "C"  # y solo aporta el último 5 %


def test_abc_sin_consumo_todo_es_c():
    r = analisis.clasificar_abc([("a", Decimal(0)), ("b", Decimal(0))])
    assert {v[0] for v in r.values()} == {"C"}


def test_rotacion():
    assert analisis.rotacion(30, 10) == Decimal("3.00")
    assert analisis.rotacion(5, 0) is None


def test_ajuste_para_diferencia():
    assert analisis.ajuste_para(4) == ("ajuste_entrada", 4)
    assert analisis.ajuste_para(-3) == ("ajuste_salida", 3)
    with pytest.raises(ValueError):
        analisis.ajuste_para(0)


def test_consulta_de_existencias_combina_filtros():
    sql, params, sql_total, params_total = consultas.existencias(
        q="ram", almacen_id="alm-1", solo_bajo=True, limit=10, offset=20
    )
    assert "s.almacen_id = %s" in sql and "where (existencia - reservado) < punto_reorden" in sql
    assert params == ["alm-1", "%ram%", "%ram%", 10, 20]
    assert params_total == ["alm-1", "%ram%", "%ram%"]
    assert sql_total.startswith("select count(*)")


def mov(**extra):
    return s.MovimientoIn(**{"producto_id": uuid4(), "almacen_id": uuid4(), "tipo": "entrada", "cantidad": 5, **extra})


def test_ajuste_exige_motivo():
    with pytest.raises(ValidationError):
        mov(tipo="ajuste_salida")
    with pytest.raises(ValidationError):
        mov(tipo="ajuste_entrada", referencia="  ab ")
    assert mov(tipo="ajuste_entrada", referencia="Merma por humedad").cantidad == 5


@pytest.mark.parametrize("extra", [{"cantidad": 0}, {"cantidad": -1}, {"tipo": "transferencia"}])
def test_movimiento_invalido(extra):
    with pytest.raises(ValidationError):
        mov(**extra)


def test_conteo_rechaza_productos_repetidos():
    p = uuid4()
    with pytest.raises(ValidationError):
        s.ConteoIn(almacen_id=uuid4(), lineas=[{"producto_id": p, "stock_fisico": 1}, {"producto_id": p, "stock_fisico": 2}])
