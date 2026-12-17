"""Reglas de dinero compartidas por todos los módulos (IVA y redondeo)."""
from decimal import ROUND_HALF_UP, Decimal

CENTAVO = Decimal("0.01")
CERO = Decimal("0.00")
TASA_IVA = Decimal("0.16")


def redondear(monto: Decimal) -> Decimal:
    return Decimal(monto).quantize(CENTAVO, rounding=ROUND_HALF_UP)


def iva(base: Decimal) -> Decimal:
    return redondear(Decimal(base) * TASA_IVA)
