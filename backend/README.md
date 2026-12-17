# Backend - ERP TechSupply Solutions

API REST con FastAPI. La base de datos y el login viven en Supabase.

## Puesta en marcha
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env        # y llenar con los datos de Supabase
    uvicorn app.main:app --reload

- Documentación Swagger: http://127.0.0.1:8000/docs
- Estado del servicio: http://127.0.0.1:8000/health

## Estructura
    app/core/         configuración, conexión a la base, manejo de errores
    app/components/   componentes reutilizables (auth, crud genérico)
    app/modules/      módulos de negocio:
        maestra         catálogos (proveedores, productos, clientes, almacenes, empleados...)
        inventario      movimientos, existencias, conteos cíclicos, alertas, análisis ABC
        compras         requisiciones, órdenes de compra, recepciones, devoluciones
        ventas          cotizaciones, órdenes de venta, facturas, envíos, pagos, crédito
        contabilidad    plan de cuentas, asientos, mayor, balanza, estados financieros, cuentas por pagar
    tests/            pruebas con pytest

## Pruebas
    pytest                                   # pruebas unitarias
    TEST_DATABASE_URL=postgresql://... pytest --cov=app   # incluye integración (base de PRUEBA)

## Cómo se conectan los módulos (eventos)
Los módulos no se llaman entre sí: publican hechos y otros reaccionan (C-05, patrón Observer).

    stock.cambiado        → Compras: requisición y alerta automáticas
    recepcion.registrada  → Contabilidad: póliza de compra + cuenta por pagar
    devolucion.registrada → Contabilidad: póliza inversa + baja de la cuenta por pagar
    venta.facturada       → Contabilidad: póliza de venta (clientes / ventas / IVA)
    venta.despachada      → Contabilidad: costo de ventas (costo / inventario)
    pago.registrado       → Contabilidad: cobro (bancos / clientes)

## Scripts de base de datos (en orden, en el SQL Editor de Supabase)
    database/01_schema.sql   database/02_seed.sql
    database/03_compras_inventario.sql   database/04_contabilidad_ventas.sql
