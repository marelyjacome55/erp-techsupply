"""Reglas puras del módulo de ventas."""
from datetime import date
from decimal import Decimal

from app.core.dinero import CERO, iva, redondear

TASA_COMISION = Decimal("0.02")

# Estados de una orden de venta y a cuáles puede pasar
TRANSICIONES = {
    "confirmada": {"facturada", "cancelada"},
    "facturada": {"enviada"},
    "enviada": {"entregada"},
    "entregada": set(),
    "cancelada": set(),
}


def puede_pasar(actual: str, nuevo: str) -> bool:
    return nuevo in TRANSICIONES.get(actual, set())


def importe_linea(cantidad: int, precio: Decimal, descuento: Decimal = CERO) -> Decimal:
    return redondear(Decimal(cantidad) * Decimal(precio) - Decimal(descuento))


def totales(lineas: list[dict]) -> tuple[Decimal, Decimal, Decimal]:
    """(subtotal, IVA, total) de líneas con cantidad, precio_unitario y descuento."""
    subtotal = sum((importe_linea(l["cantidad"], l["precio_unitario"], l.get("descuento", CERO)) for l in lineas), CERO)
    impuestos = iva(subtotal)
    return subtotal, impuestos, subtotal + impuestos


def comision(subtotal: Decimal, tasa: Decimal = TASA_COMISION) -> Decimal:
    return redondear(Decimal(subtotal) * tasa)


def supera_credito(limite: Decimal, adeudo: Decimal, nueva_venta: Decimal) -> bool:
    """True si el adeudo actual más la nueva venta rebasa el límite de crédito del cliente."""
    return Decimal(adeudo) + Decimal(nueva_venta) > Decimal(limite)


def cotizacion_vigente(vigencia: date, hoy: date) -> bool:
    return vigencia >= hoy


def antiguedad(dias: int) -> str:
    """Cubeta de antigüedad de saldos para cuentas por cobrar."""
    if dias <= 30:
        return "0-30"
    if dias <= 60:
        return "31-60"
    if dias <= 90:
        return "61-90"
    return "90+"
