"""Módulo Compras: reglas de negocio puras (sin base de datos). Fáciles de probar."""
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

# Estados de una orden de compra y a cuáles puede pasar
TRANSICIONES: dict[str, set[str]] = {
    "emitida": {"aprobada", "cancelada"},
    "aprobada": {"cancelada", "parcial", "recibida"},
    "parcial": {"parcial", "recibida"},
}


def puede_pasar(origen: str, destino: str) -> bool:
    return destino in TRANSICIONES.get(origen, set())


@dataclass(frozen=True)
class LineaOrden:
    pedida: int
    aceptada: int


def estado_orden(lineas: Iterable[LineaOrden]) -> str:
    """Estado de la orden según lo aceptado en las recepciones."""
    lineas = list(lineas)
    if lineas and all(l.aceptada >= l.pedida for l in lineas):
        return "recibida"
    if any(l.aceptada > 0 for l in lineas):
        return "parcial"
    return "aprobada"


def errores_recepcion(pendientes: Mapping[Any, int], recibidas: Sequence[tuple[Any, int]]) -> list[str]:
    """Valida lo recibido contra lo pendiente de cada línea de la orden."""
    errores: list[str] = []
    vistas: set[Any] = set()
    for linea_id, cantidad in recibidas:
        if linea_id not in pendientes:
            errores.append(f"La línea {linea_id} no pertenece a esta orden")
        elif linea_id in vistas:
            errores.append(f"La línea {linea_id} aparece más de una vez")
        elif cantidad > pendientes[linea_id]:
            errores.append(
                f"La línea {linea_id} recibe {cantidad} pero solo hay {pendientes[linea_id]} pendientes"
            )
        vistas.add(linea_id)
    return errores


def total_orden(lineas: Iterable[tuple[int, Decimal]]) -> Decimal:
    return sum((Decimal(c) * p for c, p in lineas), Decimal(0)).quantize(Decimal("0.01"))


def cantidad_reposicion(punto_reorden: int, disponible: int) -> int:
    """Cantidad sugerida para reponer: dejar el doble del punto de reorden (mínimo 1)."""
    return max(punto_reorden * 2 - disponible, 1)


def porcentaje(parte: int, total: int) -> Decimal | None:
    if total <= 0:
        return None
    return (Decimal(parte) * 100 / Decimal(total)).quantize(Decimal("0.1"), ROUND_HALF_UP)
