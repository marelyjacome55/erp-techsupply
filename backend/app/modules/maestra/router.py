"""Módulo Gestión Maestra: catálogos del ERP, todos construidos con el CRUD genérico (C-07)."""
from fastapi import APIRouter

from app.components.crud.resource import Resource
from app.components.crud.router import crud_router
from app.modules.maestra import schemas as s

router = APIRouter()

# (recurso, ruta, esquema de entrada, esquema de salida)
CATALOGOS = [
    (
        Resource("proveedor", searchable=("nombre", "contacto"), filterable=("activo", "evaluacion"),
                 sortable=("nombre", "evaluacion", "id"), default_sort="nombre",
                 soft_delete=True, write_roles=("comprador",)),
        "/proveedores", s.ProveedorIn, s.ProveedorOut,
    ),
    (
        Resource("producto", searchable=("sku", "nombre", "codigo_barras"),
                 filterable=("categoria", "linea", "proveedor_id", "activo"),
                 sortable=("sku", "nombre", "precio", "costo", "categoria", "id"), default_sort="sku",
                 soft_delete=True, write_roles=("comprador", "almacenista")),
        "/productos", s.ProductoIn, s.ProductoOut,
    ),
    (
        Resource("cliente", searchable=("nombre", "contacto"), filterable=("zona_entrega", "ruta_id", "activo"),
                 sortable=("nombre", "limite_credito", "id"), default_sort="nombre",
                 soft_delete=True, write_roles=("vendedor",)),
        "/clientes", s.ClienteIn, s.ClienteOut,
    ),
    (
        Resource("almacen", searchable=("codigo", "ubicacion"), sortable=("codigo", "capacidad", "id"),
                 default_sort="codigo", write_roles=("almacenista",)),
        "/almacenes", s.AlmacenIn, s.AlmacenOut,
    ),
    (
        Resource("ruta_entrega", searchable=("nombre", "transportista"), sortable=("nombre", "id"),
                 default_sort="nombre", write_roles=("vendedor",)),
        "/rutas-entrega", s.RutaEntregaIn, s.RutaEntregaOut,
    ),
    (
        Resource("departamento", searchable=("nombre",), sortable=("nombre", "id"),
                 default_sort="nombre", write_roles=("rrhh",)),
        "/departamentos", s.DepartamentoIn, s.DepartamentoOut,
    ),
    (
        # Datos sensibles (salarios): solo RR. HH., gerencia y contabilidad pueden verlos
        Resource("empleado", searchable=("nombre", "puesto"), filterable=("departamento_id", "activo"),
                 sortable=("nombre", "puesto", "salario", "id"), default_sort="nombre", soft_delete=True,
                 read_roles=("rrhh", "gerente", "contador"), write_roles=("rrhh",)),
        "/empleados", s.EmpleadoIn, s.EmpleadoOut,
    ),
]

for recurso, ruta, entrada, salida in CATALOGOS:
    router.include_router(
        crud_router(
            resource=recurso,
            prefix=ruta,
            tag="Gestión Maestra",
            create_schema=entrada,
            update_schema=s.parcial(entrada, entrada.__name__.removesuffix("In") + "Patch"),
            read_schema=salida,
        )
    )
