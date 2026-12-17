"""Módulo Inventario: cálculos puros (sin base de datos) de análisis ABC, rotación y ajustes."""
from collections.abc import Sequence
from decimal import ROUND_HALF_UP, Decimal
from typing import Any


def clasificar_abc(
    valores: Sequence[tuple[Any, Decimal]], limite_a: Decimal = Decimal("0.80"), limite_b: Decimal = Decimal("0.95")
) -> dict[Any, tuple[str, Decimal]]:
    """Clasificación ABC por valor de consumo.

    Devuelve {id: (clase, porcentaje_acumulado)}. Un producto es A si el acumulado
    ANTES de sumarlo es menor a 80 %, B si es menor a 95 %, y C el resto; así el
    producto más importante siempre es A, aunque por sí solo supere el 80 %.
    """
    total = sum((v for _, v in valores), Decimal(0))
    resultado: dict[Any, tuple[str, Decimal]] = {}
    acumulado = Decimal(0)
    for id_, valor in sorted(valores, key=lambda x: x[1], reverse=True):
        antes = acumulado / total if total else Decimal(1)
        clase = "A" if antes < limite_a else "B" if antes < limite_b else "C"
        acumulado += valor
        pct = (acumulado / total * 100) if total else Decimal(0)
        resultado[id_] = (clase, pct.quantize(Decimal("0.1"), ROUND_HALF_UP))
    return resultado


def rotacion(unidades_salidas: int, existencia: int) -> Decimal | None:
    """Veces que se «vació» la existencia actual durante el periodo (None si no hay existencia)."""
    if existencia <= 0:
        return None
    return (Decimal(unidades_salidas) / Decimal(existencia)).quantize(Decimal("0.01"), ROUND_HALF_UP)


def ajuste_para(diferencia: int) -> tuple[str, int]:
    """Movimiento que corrige una diferencia de conteo (físico - teórico)."""
    if diferencia == 0:
        raise ValueError("No hay diferencia que ajustar")
    return ("ajuste_entrada", diferencia) if diferencia > 0 else ("ajuste_salida", -diferencia)
