"""Pruebas unitarias de las validaciones de entrada."""
import pytest
from pydantic import ValidationError

from app.modules.maestra import schemas as s


def producto(**extra):
    base = {"sku": "MEM-9", "nombre": "RAM", "categoria": "Memorias", "linea": "Componentes",
            "precio": "10.50", "costo": "7"}
    return s.ProductoIn(**{**base, **extra})


def test_producto_valido_con_valores_por_defecto():
    p = producto()
    assert p.punto_reorden == 0 and p.activo is True


@pytest.mark.parametrize("campo,valor", [
    ("precio", "-1"), ("costo", "abc"), ("sku", "   "), ("punto_reorden", -3), ("precio", "1.999"),
])
def test_producto_rechaza_valores_invalidos(campo, valor):
    with pytest.raises(ValidationError):
        producto(**{campo: valor})


def test_rechaza_campos_desconocidos():
    with pytest.raises(ValidationError):
        producto(descuento=1)


def test_proveedor_evaluacion_entre_1_y_5():
    s.ProveedorIn(nombre="X", evaluacion=5)
    with pytest.raises(ValidationError):
        s.ProveedorIn(nombre="X", evaluacion=6)


def test_esquema_parcial_solo_valida_lo_enviado():
    parcial = s.parcial(s.ProductoIn, "ProductoPatch")
    assert parcial(precio="12").model_dump(exclude_unset=True) == {"precio": 12}
    with pytest.raises(ValidationError):
        parcial(precio="-5")
    with pytest.raises(ValidationError):
        parcial(desconocido=1)


def test_almacen_capacidad_positiva():
    with pytest.raises(ValidationError):
        s.AlmacenIn(codigo="A", ubicacion="B", capacidad=0)
