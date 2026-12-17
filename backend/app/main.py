"""Punto de entrada de la API del ERP TechSupply Solutions."""
from contextlib import asynccontextmanager

import psycopg
from fastapi import APIRouter, Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.components.auth.router import router as auth_router
from app.components.auth.security import CurrentUser, current_user
from app.core.config import get_settings
from app.core.db import close_pool, get_pool, open_pool
from app.core.errors import ErrorDeNegocio, database_error_handler, error_de_negocio_handler
from app.modules.compras import suscriptores as compras_suscriptores
from app.modules.contabilidad import suscriptores as contabilidad_suscriptores
from app.modules.contabilidad.router import router as contabilidad_router
from app.modules.compras.router import router as compras_router
from app.modules.inventario.router import router as inventario_router
from app.modules.maestra.router import router as maestra_router
from app.modules.reportes.router import router as reportes_router
from app.modules.rrhh.router import router as rrhh_router
from app.modules.seguridad.router import router as seguridad_router
from app.modules.ventas.router import router as ventas_router


@asynccontextmanager
async def lifespan(_: FastAPI):
    open_pool()
    yield
    close_pool()


app = FastAPI(
    title="ERP TechSupply Solutions - API",
    version="0.1.0",
    description="API REST del ERP de TechSupply Solutions. "
    "Para probar: «Authorize» (arriba a la derecha) con tu correo y contraseña de Supabase.",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=get_settings().origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_exception_handler(psycopg.Error, database_error_handler)
app.add_exception_handler(ErrorDeNegocio, error_de_negocio_handler)
compras_suscriptores.registrar()  # compras reacciona a los cambios de inventario
contabilidad_suscriptores.registrar()  # contabilidad reacciona a compras y ventas

app.include_router(auth_router)

api = APIRouter(prefix="/api/v1")
api.include_router(maestra_router)
api.include_router(compras_router)
api.include_router(inventario_router)
api.include_router(ventas_router)
api.include_router(contabilidad_router)
api.include_router(rrhh_router)
api.include_router(reportes_router)
api.include_router(seguridad_router)


@api.get("/me", tags=["Seguridad"], summary="Datos del usuario autenticado")
def me(user: CurrentUser = Depends(current_user)):
    return {"id": user.id, "email": user.email, "roles": sorted(user.roles)}


app.include_router(api)


@app.get("/health", tags=["Sistema"], summary="Estado del servicio y de la base de datos")
def health():
    try:
        with get_pool().connection() as conn:
            conn.execute("select 1")
    except psycopg.Error:
        return JSONResponse(status_code=503, content={"estado": "error", "base_de_datos": "sin conexión"})
    return {"estado": "ok", "base_de_datos": "ok"}
