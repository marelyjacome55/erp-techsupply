# Frontend · TechSupply ERP

Interfaz web del ERP (React + TypeScript + Vite). Se comunica con el backend FastAPI (`/api/v1`) usando el token de sesión de Supabase.

## Cómo ejecutarlo

```bash
cd frontend
cp .env.example .env     # VITE_API_URL=http://127.0.0.1:8000
npm install
npm run dev              # abre http://localhost:5173
```

El backend debe estar encendido (`uvicorn app.main:app --reload` dentro de `backend/`).

## Comandos

| Comando | Qué hace |
|---|---|
| `npm run dev` | servidor de desarrollo |
| `npm run build` | revisa tipos y genera `dist/` |
| `npm test` | pruebas unitarias (vitest) |
| `npm run test:cov` | pruebas con reporte de cobertura |

## Estructura

```
src/
  lib/          api.ts (cliente HTTP), auth.tsx (sesión), permissions.ts (roles y menú), form.ts, format.ts
  hooks/        data.ts (useFetch, usePaged, useLookup, useAccion)
  components/   componentes reutilizables (ver abajo)
  pages/        una pantalla por módulo: Catalogos, Inventario, Compras, Ventas, Contabilidad, RRHH, Reportes
```

## Componentes reutilizables (rúbrica: ≥ 7 componentes usados en ≥ 3 contextos)

| Componente | Función | Dónde se usa |
|---|---|---|
| `ResourcePage` | listado con búsqueda, filtros, orden, paginación, alta/edición/baja | ~25 pantallas |
| `DataTable` | tabla ordenable con estado de carga/vacío | todos los listados, detalles y reportes |
| `FormModal` | formulario genérico validado a partir de una lista de campos | 7 catálogos, movimientos, presupuestos, pagos, devoluciones… |
| `RemoteSelect` / `Ref` | listas y nombres tomados de los catálogos del backend | casi todos los formularios y tablas |
| `LinesEditor` | renglones producto/cantidad/precio | órdenes de compra y de venta, cotizaciones, conteos |
| `Modal` / `ConfirmDialog` | ventanas y confirmaciones | todos los flujos |
| `Pagination`, `SearchInput` | paginación y búsqueda con espera | todos los listados |
| `Badge`, `KpiCard`, `Tabs`, `Alert`, `Toast` | piezas visuales | todo el sistema |
| `RoleGate` + `canAccess` | control de acceso por rol (igual regla que el backend) | rutas, menú y botones |

## Seguridad

- El token vive en `sessionStorage` (se borra al cerrar la pestaña) y se envía como `Authorization: Bearer`.
- Si el servidor responde 401 se cierra la sesión automáticamente.
- La interfaz oculta lo que el rol no puede usar, pero **la autorización real la hace el backend** en cada petición.
- Nunca se guardan llaves secretas en el frontend; solo la URL del API.
