"""Reglas puras de RR. HH. y reportería: no necesitan base de datos."""
from datetime import date
from decimal import Decimal as D

import pytest

from app.modules.contabilidad import reglas as contables
from app.modules.reportes import reglas as rep
from app.modules.rrhh import reglas as r
from app.modules.rrhh.schemas import AsistenciaIn, NominaGenerarIn, VacacionIn


def test_nomina_con_faltas_comisiones_y_retencion():
    n = r.calcular_nomina(D("3000"), D("100"), 2)
    assert n["descuento_faltas"] == D("200.00")  # 3000 / 30 × 2
    assert n["bruto"] == D("2900.00") and n["retenciones"] == D("290.00") and n["neto"] == D("2610.00")


def test_nomina_sin_faltas_ni_comisiones():
    n = r.calcular_nomina(D("1000"), D("0"), 0)
    assert (n["bruto"], n["retenciones"], n["neto"]) == (D("1000.00"), D("100.00"), D("900.00"))


def test_las_faltas_no_descuentan_mas_que_el_sueldo():
    n = r.calcular_nomina(D("3000"), D("0"), 45)
    assert n["descuento_faltas"] == D("3000.00") and n["neto"] == D("0.00")


def test_el_neto_mas_la_retencion_siempre_es_el_bruto():
    for salario, comision, faltas in [(D("8765.43"), D("123.45"), 3), (D("999.99"), D("0.01"), 1)]:
        n = r.calcular_nomina(salario, comision, faltas)
        assert n["neto"] + n["retenciones"] == n["bruto"]


def test_poliza_de_nomina_cuadra():
    n = r.calcular_nomina(D("8765.43"), D("123.45"), 3)
    lineas = contables.asiento_nomina(n["bruto"], n["retenciones"], n["neto"])
    assert sum(l["debe"] for l in lineas) == sum(l["haber"] for l in lineas)
    contables.validar_asiento(lineas)
    assert {l["cuenta"] for l in lineas} == {"601", "216", "102"}


def test_totales_de_nomina():
    filas = [r.calcular_nomina(D("1000"), D("0"), 0), r.calcular_nomina(D("2000"), D("0"), 0)]
    assert r.totales_nomina(filas) == {"bruto": D("3000.00"), "retenciones": D("300.00"), "neto": D("2700.00")}


@pytest.mark.parametrize("periodo,inicio,fin", [
    ("2026-12", date(2026, 12, 1), date(2026, 12, 31)),
    ("2024-02", date(2024, 2, 1), date(2024, 2, 29)),  # bisiesto
    ("2026-02", date(2026, 2, 1), date(2026, 2, 28)),
    ("2026-04", date(2026, 4, 1), date(2026, 4, 30)),
])
def test_limites_del_periodo(periodo, inicio, fin):
    assert r.limites_periodo(periodo) == (inicio, fin)


@pytest.mark.parametrize("anios,dias", [(0, 12), (1, 12), (2, 14), (4, 18), (5, 20), (6, 22), (10, 22), (11, 24), (16, 26), (21, 28)])
def test_dias_de_vacaciones_por_antiguedad(anios, dias):
    assert r.dias_vacaciones(anios) == dias


def test_antiguedad_cuenta_aniversarios_completos():
    assert r.anios_cumplidos(date(2020, 6, 15), date(2026, 6, 14)) == 5
    assert r.anios_cumplidos(date(2020, 6, 15), date(2026, 6, 15)) == 6


def test_dias_habiles_excluyen_fines_de_semana():
    assert r.dias_habiles(date(2027, 3, 1), date(2027, 3, 5)) == 5   # lunes a viernes
    assert r.dias_habiles(date(2027, 3, 1), date(2027, 3, 7)) == 5   # incluye sábado y domingo
    assert r.dias_habiles(date(2027, 3, 6), date(2027, 3, 7)) == 0   # solo fin de semana
    assert r.dias_habiles(date(2027, 3, 1), date(2027, 3, 1)) == 1


def test_traslape_de_fechas():
    a = (date(2027, 3, 1), date(2027, 3, 5))
    assert r.se_traslapan(*a, date(2027, 3, 5), date(2027, 3, 9))       # comparten un día
    assert not r.se_traslapan(*a, date(2027, 3, 6), date(2027, 3, 9))


def test_margen_porcentual():
    assert rep.margen_pct(D("1000"), D("500")) == D("50.0")
    assert rep.margen_pct(D("300"), D("200")) == D("33.3")
    assert rep.margen_pct(D("0"), D("0")) is None
    assert rep.margen_pct(D("100"), D("150")) == D("-50.0")  # vender con pérdida


def test_totales_de_rentabilidad():
    filas = [{"unidades": 10, "ingresos": D("1000"), "costo": D("500")}, {"unidades": 2, "ingresos": D("1300"), "costo": D("900")}]
    t = rep.totales(filas)
    assert (t["unidades"], t["ingresos"], t["costo"], t["utilidad"], t["margen_pct"]) == (12, D("2300"), D("1400"), D("900"), D("39.1"))


def test_validaciones_de_esquemas():
    from uuid import uuid4
    e = str(uuid4())
    with pytest.raises(ValueError, match="futura"):
        AsistenciaIn(empleado_id=e, fecha="2999-01-01", estado="presente")
    with pytest.raises(ValueError):
        AsistenciaIn(empleado_id=e, fecha="2020-01-01", estado="vacaciones")
    with pytest.raises(ValueError, match="anterior"):
        VacacionIn(empleado_id=e, inicio="2027-03-05", fin="2027-03-01")
    with pytest.raises(ValueError, match="cruzar"):
        VacacionIn(empleado_id=e, inicio="2027-12-28", fin="2028-01-03")
    assert NominaGenerarIn(periodo="2026-12").periodo == "2026-12"
    for malo in ("2026-13", "2026-1", "dic-2026", "2026-00"):
        with pytest.raises(ValueError):
            NominaGenerarIn(periodo=malo)
