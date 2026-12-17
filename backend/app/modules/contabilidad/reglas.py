"""Reglas puras de contabilidad (sin base de datos, fáciles de probar).

Cada función «asiento_*» devuelve las líneas de la póliza que corresponde a un hecho de negocio.
Las cuentas se identifican por su código del plan de cuentas.
"""
import re
from decimal import Decimal

from app.core.dinero import CERO, iva, redondear

BANCOS, CLIENTES, INVENTARIO, IVA_ACREDITABLE = "102", "105", "115", "118"
PROVEEDORES, IVA_TRASLADADO, VENTAS, COSTO_VENTAS = "201", "208", "401", "501"
RETENCIONES, SUELDOS = "216", "601"


def _debe(cuenta: str, monto: Decimal) -> dict:
    return {"cuenta": cuenta, "debe": redondear(monto), "haber": CERO}


def _haber(cuenta: str, monto: Decimal) -> dict:
    return {"cuenta": cuenta, "debe": CERO, "haber": redondear(monto)}


def _sin_ceros(lineas: list[dict]) -> list[dict]:
    return [l for l in lineas if l["debe"] != 0 or l["haber"] != 0]


# ----- pólizas automáticas -----
def asiento_compra(base: Decimal) -> list[dict]:
    """Recepción de mercancía: entra inventario + IVA acreditable y se debe al proveedor."""
    impuesto = iva(base)
    return _sin_ceros([_debe(INVENTARIO, base), _debe(IVA_ACREDITABLE, impuesto), _haber(PROVEEDORES, base + impuesto)])


def asiento_devolucion_compra(base: Decimal) -> list[dict]:
    """Devolución al proveedor: es la póliza de la compra, al revés."""
    impuesto = iva(base)
    return _sin_ceros([_debe(PROVEEDORES, base + impuesto), _haber(INVENTARIO, base), _haber(IVA_ACREDITABLE, impuesto)])


def asiento_venta(subtotal: Decimal, impuestos: Decimal) -> list[dict]:
    """Factura de venta: el cliente nos debe el total; ingreso + IVA trasladado."""
    return _sin_ceros([_debe(CLIENTES, subtotal + impuestos), _haber(VENTAS, subtotal), _haber(IVA_TRASLADADO, impuestos)])


def asiento_costo_ventas(costo: Decimal) -> list[dict]:
    """Salida de mercancía vendida: el costo pasa de inventario a gasto."""
    return _sin_ceros([_debe(COSTO_VENTAS, costo), _haber(INVENTARIO, costo)])


def asiento_cobro(monto: Decimal) -> list[dict]:
    return _sin_ceros([_debe(BANCOS, monto), _haber(CLIENTES, monto)])


def asiento_pago_proveedor(monto: Decimal) -> list[dict]:
    return _sin_ceros([_debe(PROVEEDORES, monto), _haber(BANCOS, monto)])


def asiento_nomina(bruto: Decimal, retenciones: Decimal, neto: Decimal) -> list[dict]:
    """Nómina: gasto de sueldos contra retenciones por enterar y el pago neto en bancos."""
    return _sin_ceros([_debe(SUELDOS, bruto), _haber(RETENCIONES, retenciones), _haber(BANCOS, neto)])


# ----- validación de pólizas -----
def validar_asiento(lineas: list[dict]) -> None:
    """Lanza ValueError con un mensaje claro si la póliza no es válida."""
    if len(lineas) < 2:
        raise ValueError("Un asiento necesita al menos dos líneas")
    for i, l in enumerate(lineas, start=1):
        debe, haber = Decimal(l["debe"]), Decimal(l["haber"])
        if debe < 0 or haber < 0:
            raise ValueError(f"Línea {i}: los importes no pueden ser negativos")
        if (debe == 0) == (haber == 0):
            raise ValueError(f"Línea {i}: debe tener importe en el debe o en el haber, pero no en ambos")
    debe_total = sum(Decimal(l["debe"]) for l in lineas)
    haber_total = sum(Decimal(l["haber"]) for l in lineas)
    if debe_total != haber_total:
        raise ValueError(f"Asiento descuadrado: debe {debe_total} y haber {haber_total}")


# ----- saldos y estados financieros -----
def saldo_cuenta(naturaleza: str, debe: Decimal, haber: Decimal) -> Decimal:
    return Decimal(debe) - Decimal(haber) if naturaleza == "deudora" else Decimal(haber) - Decimal(debe)


def _cuentas(filas: list[dict], tipos: set[str]) -> list[dict]:
    salida = []
    for f in filas:
        if f["tipo"] in tipos:
            saldo = saldo_cuenta(f["naturaleza"], f["debe"], f["haber"])
            if saldo != 0:
                salida.append({"codigo": f["codigo"], "nombre": f["nombre"], "saldo": saldo})
    return salida


def _suma(cuentas: list[dict]) -> Decimal:
    return sum((c["saldo"] for c in cuentas), CERO)


def estados_financieros(acumulado: list[dict], periodo: list[dict]) -> dict:
    """Estado de resultados (del periodo) y balance general (acumulado a la fecha)."""
    ingresos, gastos = _cuentas(periodo, {"ingreso"}), _cuentas(periodo, {"gasto"})
    utilidad = _suma(ingresos) - _suma(gastos)

    activos = _cuentas(acumulado, {"activo"})
    pasivos = _cuentas(acumulado, {"pasivo"})
    capital = _cuentas(acumulado, {"capital"})
    utilidad_acumulada = _suma(_cuentas(acumulado, {"ingreso"})) - _suma(_cuentas(acumulado, {"gasto"}))
    total_activo = _suma(activos)
    total_pasivo_capital = _suma(pasivos) + _suma(capital) + utilidad_acumulada
    return {
        "estado_resultados": {
            "ingresos": ingresos, "gastos": gastos, "total_ingresos": _suma(ingresos),
            "total_gastos": _suma(gastos), "utilidad": utilidad,
        },
        "balance_general": {
            "activos": activos, "pasivos": pasivos, "capital": capital,
            "utilidad_acumulada": utilidad_acumulada, "total_activo": total_activo,
            "total_pasivo": _suma(pasivos), "total_capital": _suma(capital) + utilidad_acumulada,
            "total_pasivo_capital": total_pasivo_capital, "cuadra": total_activo == total_pasivo_capital,
        },
    }


def dias_credito(condiciones_pago: str | None) -> int:
    """Días de crédito a partir del texto «30 días»; si no hay número, 30."""
    m = re.search(r"\d+", condiciones_pago or "")
    return min(int(m.group()), 365) if m else 30
