"""C-05 Notificaciones: bus de eventos interno (patrón Observer).

Un módulo «publica» un hecho (p. ej. stock.cambiado) sin saber quién reacciona;
otros módulos se «suscriben». Los manejadores se ejecutan dentro de la misma
transacción: si uno falla, se revierte toda la operación.
"""
from collections import defaultdict
from collections.abc import Callable
from typing import Any

Manejador = Callable[..., None]
_suscriptores: dict[str, list[Manejador]] = defaultdict(list)


def suscribir(evento: str, manejador: Manejador) -> None:
    if manejador not in _suscriptores[evento]:  # idempotente
        _suscriptores[evento].append(manejador)


def publicar(evento: str, conn: Any, **datos: Any) -> None:
    for manejador in list(_suscriptores[evento]):
        manejador(conn, **datos)
