"""Reglas puras de Recursos Humanos (sin base de datos)."""
import math
from datetime import date, timedelta
from decimal import Decimal

from app.core.dinero import CERO, redondear

# Simplificación didáctica: una retención única, no las tablas reales de ISR e IMSS
TASA_RETENCION = Decimal("0.10")
DIAS_POR_MES = Decimal("30")


def calcular_nomina(salario: Decimal, comisiones: Decimal, faltas: int) -> dict:
    """Desglose de la nómina mensual de un empleado.

    Cada falta descuenta un día de sueldo (salario / 30), sin pasar del salario completo.
    La retención se calcula sobre lo devengado (sueldo - faltas + comisiones).
    """
    salario, comisiones = Decimal(salario), Decimal(comisiones)
    descuento = min(redondear(salario / DIAS_POR_MES * faltas), salario)
    bruto = salario - descuento + comisiones
    retenciones = redondear(bruto * TASA_RETENCION)
    return {
        "sueldo": redondear(salario), "comisiones": redondear(comisiones), "descuento_faltas": descuento,
        "bruto": redondear(bruto), "retenciones": retenciones, "neto": redondear(bruto) - retenciones,
    }


def totales_nomina(filas: list[dict]) -> dict:
    return {
        "bruto": sum((f["bruto"] for f in filas), CERO),
        "retenciones": sum((f["retenciones"] for f in filas), CERO),
        "neto": sum((f["neto"] for f in filas), CERO),
    }


def limites_periodo(periodo: str) -> tuple[date, date]:
    """'2026-12' → (2026-12-01, 2026-12-31)."""
    anio, mes = int(periodo[:4]), int(periodo[5:7])
    inicio = date(anio, mes, 1)
    siguiente = date(anio + (mes == 12), mes % 12 + 1, 1)
    return inicio, siguiente - timedelta(days=1)


def anios_cumplidos(contrato: date, hoy: date) -> int:
    return hoy.year - contrato.year - ((hoy.month, hoy.day) < (contrato.month, contrato.day))


def dias_vacaciones(anios: int) -> int:
    """Días de vacaciones por antigüedad (Ley Federal del Trabajo vigente): 12 el primer año,
    +2 por año hasta 20 al quinto, y después +2 cada cinco años."""
    a = max(anios, 1)  # simplificación: el derecho se otorga desde el primer año de servicio
    return 10 + 2 * a if a <= 5 else 20 + 2 * math.ceil((a - 5) / 5)


def dias_habiles(inicio: date, fin: date) -> int:
    """Días de lunes a viernes entre dos fechas, ambas incluidas."""
    return sum(1 for i in range((fin - inicio).days + 1) if (inicio + timedelta(days=i)).weekday() < 5)


def se_traslapan(inicio_a: date, fin_a: date, inicio_b: date, fin_b: date) -> bool:
    return inicio_a <= fin_b and inicio_b <= fin_a
