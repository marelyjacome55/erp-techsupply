"""Módulo Compras: reacciona a eventos de otros módulos (patrón Observer).

Cuando el inventario cambia, si el producto queda por debajo de su punto de reorden
se crea una requisición automática y una alerta; si se recupera, la alerta se cierra.
"""
import psycopg

from app.components.events import suscribir
from app.modules.compras.reglas import cantidad_reposicion


def reabastecer_si_bajo(conn: psycopg.Connection, producto_id) -> bool:
    """Devuelve True si el producto está por debajo de su punto de reorden."""
    p = conn.execute(
        "select p.nombre, p.punto_reorden, p.activo, "
        "coalesce(sum(s.cantidad - s.reservado), 0)::int as disponible "
        "from producto p left join stock s on s.producto_id = p.id where p.id = %s group by p.id",
        [producto_id],
    ).fetchone()
    if p is None or not p["activo"]:
        return False
    if p["disponible"] >= p["punto_reorden"]:
        conn.execute(
            "update alerta set atendida = true where producto_id = %s and tipo = 'stock_bajo' and not atendida",
            [producto_id],
        )
        return False
    conn.execute(
        "insert into requisicion (producto_id, cantidad_sugerida) values (%s, %s) "
        "on conflict (producto_id) where estado = 'pendiente' do nothing",
        [producto_id, cantidad_reposicion(p["punto_reorden"], p["disponible"])],
    )
    conn.execute(
        "insert into alerta (producto_id, tipo, mensaje) values (%s, 'stock_bajo', %s) "
        "on conflict (producto_id, tipo) where not atendida do nothing",
        [producto_id, f"Stock bajo: {p['nombre']} tiene {p['disponible']} y el mínimo es {p['punto_reorden']}"],
    )
    return True


def al_cambiar_stock(conn: psycopg.Connection, *, producto_id, **_) -> None:
    reabastecer_si_bajo(conn, producto_id)


def registrar() -> None:
    suscribir("stock.cambiado", al_cambiar_stock)
