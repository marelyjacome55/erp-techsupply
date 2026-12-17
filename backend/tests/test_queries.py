"""Pruebas unitarias de los constructores de SQL (funciones puras)."""
import pytest

from app.components.crud import queries
from app.components.crud.resource import Resource

R = Resource(
    "producto", searchable=("sku", "nombre"), filterable=("categoria", "activo"),
    sortable=("sku", "precio", "id"), default_sort="sku", soft_delete=True,
)


def test_listado_basico_usa_orden_por_defecto_y_paginacion():
    sql, params = queries.seleccionar_pagina(R, q=None, filtros={}, sort=None, limit=20, offset=0)
    assert sql == 'select * from "producto" order by "sku" asc, "id" limit %s offset %s'
    assert params == [20, 0]


def test_busqueda_y_filtros_se_combinan_con_parametros():
    sql, params = queries.seleccionar_pagina(
        R, q="ram", filtros={"categoria": "Memorias"}, sort="-precio", limit=5, offset=10
    )
    assert '"sku"::text ilike %s or "nombre"::text ilike %s' in sql
    assert '"categoria"::text = %s' in sql
    assert 'order by "precio" desc' in sql
    assert params == ["%ram%", "%ram%", "Memorias", 5, 10]


def test_busqueda_escapa_comodines():
    _, params = queries.condiciones(R, "50%_off", {})
    assert params[0] == "%50\\%\\_off%"


def test_valores_maliciosos_viajan_como_parametros_no_en_el_sql():
    sql, params = queries.condiciones(R, "'; drop table producto; --", {"categoria": "x' or '1'='1"})
    assert "drop" not in sql and "1'='1" not in sql
    assert "x' or '1'='1" in params


@pytest.mark.parametrize("sort", ["costo", "-password", "sku; drop table x"])
def test_orden_no_permitido(sort):
    with pytest.raises(queries.ConsultaInvalida):
        queries.orden(R, sort)


def test_filtro_no_permitido():
    with pytest.raises(queries.ConsultaInvalida):
        queries.condiciones(R, None, {"costo": "1"})


def test_identificador_invalido_se_rechaza():
    with pytest.raises(ValueError):
        queries.ident('x"; drop table y; --')


def test_insertar_y_actualizar():
    sql, params = queries.insertar(R, {"sku": "A1", "precio": 5})
    assert sql == 'insert into "producto" ("sku", "precio") values (%s, %s) returning *'
    assert params == ["A1", 5]
    sql, params = queries.actualizar(R, "id-1", {"precio": 7})
    assert sql == 'update "producto" set "precio" = %s where "id" = %s returning *'
    assert params == [7, "id-1"]
    with pytest.raises(queries.ConsultaInvalida):
        queries.actualizar(R, "id-1", {})


def test_eliminar_es_logico_si_el_recurso_lo_indica():
    assert "set \"activo\" = false" in queries.eliminar(R)
    fisico = Resource("almacen", sortable=("id",))
    assert queries.eliminar(fisico).startswith('delete from "almacen"')


def test_default_sort_debe_ser_ordenable():
    with pytest.raises(ValueError):
        Resource("x", sortable=("a",), default_sort="b")
