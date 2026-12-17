"""Cálculos puros de reportería."""
from decimal import ROUND_HALF_UP, Decimal

from app.core.dinero import CERO


def margen_pct(ingresos: Decimal, costo: Decimal) -> Decimal | None:
    """Utilidad como % de los ingresos, con un decimal (None si no hubo ingresos)."""
    if Decimal(ingresos) <= 0:
        return None
    return ((Decimal(ingresos) - Decimal(costo)) / Decimal(ingresos) * 100).quantize(Decimal("0.1"), ROUND_HALF_UP)


def con_utilidad(fila: dict) -> dict:
    fila["utilidad"] = fila["ingresos"] - fila["costo"]
    fila["margen_pct"] = margen_pct(fila["ingresos"], fila["costo"])
    return fila


def totales(filas: list[dict]) -> dict:
    ingresos = sum((f["ingresos"] for f in filas), CERO)
    costo = sum((f["costo"] for f in filas), CERO)
    return con_utilidad({"unidades": sum(f["unidades"] for f in filas), "ingresos": ingresos, "costo": costo})
