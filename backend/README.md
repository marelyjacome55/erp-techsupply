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
    app/modules/      módulos de negocio (maestra, ...)
    tests/            pruebas con pytest

## Pruebas
    pytest                                   # pruebas unitarias
    TEST_DATABASE_URL=postgresql://... pytest --cov=app   # incluye integración (base de PRUEBA)
