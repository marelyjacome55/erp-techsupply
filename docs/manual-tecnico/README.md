# Manual Técnico

**ERP TechSupply Solutions**

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

> Versión en Word: [TS-Manual-Tecnico.docx](TS-Manual-Tecnico.docx) · Documentos relacionados: [Requisitos (SRS)](../srs/README.md), [Arquitectura (SAD)](../sad/README.md) y [Pruebas](../pruebas/README.md)

**Ir a:** [1. Introducción](#1-introducción) · [2. Instalación](#2-instalación) · [3. Ejecución y Verificación](#3-ejecución-y-verificación) · [4. Organización del Código](#4-organización-del-código) · [5. Documentación de la API](#5-documentación-de-la-api) · [6. Despliegue](#6-despliegue) · [7. Seguridad, Operación y Mantenimiento](#7-seguridad-operación-y-mantenimiento) · [8. Guía de Extensión](#8-guía-de-extensión) · [9. Problemas Frecuentes](#9-problemas-frecuentes)

## 1. Introducción

### 1.1 Propósito y alcance

Este manual explica cómo instalar, configurar, ejecutar, desplegar, mantener y extender el **ERP TechSupply Solutions**. Está dirigido a las personas que administran el sistema o que van a modificar su código.

El diseño del sistema (capas, diagramas y decisiones de arquitectura) se describe en el **SAD**, y lo que el sistema debe hacer, en el **SRS**. Este documento no repite ese contenido: solo lo menciona cuando hace falta para entender un paso.

### 1.2 Control de versiones del documento

<a id="tabla-1"></a>

**Tabla 1.** Historial del documento.

| Versión | Fecha | Autores | Descripción |
|---|---|---|---|
| **1.0** | Diciembre de 2026 | Jacome Hernández Marely<br>Flores Aguilar Denisse | Primera versión, correspondiente a la entrega final. |

### 1.3 Partes del sistema

El sistema tiene tres partes: la aplicación web, la API y los servicios de Supabase (base de datos y autenticación). La Figura [1](#figura-1) muestra dónde se ejecuta cada una en la instalación local, que es **la implementación entregada**, y la Tabla [2](#tabla-2), las tecnologías de cada parte.

<a id="tabla-2"></a>

**Tabla 2.** Tecnologías y versiones del sistema.

| Parte | Tecnología | Versión mínima / versión probada |
|---|---|---|
| **Aplicación web** | React, TypeScript y Vite | React 18.3, TypeScript 5.6 y Vite 5.4, sobre Node.js 20 / probado con Node.js 22 |
| **API** | Python, FastAPI y Uvicorn | Python 3.11 y FastAPI 0.115 / probado con Python 3.13 y FastAPI 0.168 |
| **Acceso a datos** | psycopg 3 con pool de conexiones | 3.2 / probado con 3.3 |
| **Base de datos** | PostgreSQL en Supabase | Probado con PostgreSQL 16 |
| **Autenticación** | Supabase Auth | Tokens JWT con llaves asimétricas (ES256 o RS256) |
| **Reportes** | ReportLab | 4.0 / probado con 5.1 |
| **Pruebas** | pytest y vitest | pytest 8 y vitest 2.1 |

<a id="figura-1"></a>

<p align="center">
  <img src="img/fig-01-despliegue-local.png" alt="Instalación local del sistema y comunicación entre sus partes" width="760"><br>
  <em><strong>Figura 1.</strong> Instalación local del sistema y comunicación entre sus partes.</em>
</p>

## 2. Instalación

La instalación se hace en este orden: código, base de datos, API, aplicación web y primer administrador. Cada paso depende del anterior.

### 2.1 Requisitos previos

- **Git**, para descargar el código.
- **Python 3.11 o superior**, para la API.
- **Node.js 20 o superior** (incluye npm), para la aplicación web.
- **Una cuenta de Supabase** con un proyecto creado. Guarda la contraseña de la base de datos que se define al crearlo.
- **Conexión a internet**: aunque la aplicación se ejecute en la computadora, los datos y el inicio de sesión están en Supabase.

Para comprobar las versiones instaladas:

```bash
git --version
python3 --version
node --version
```

### 2.2 Descargar el código

```bash
git clone https://github.com/marelyjacome55/erp-techsupply.git
cd erp-techsupply
```

El repositorio tiene tres carpetas principales: `backend` (API), `frontend` (aplicación web) y `database` (scripts SQL).

### 2.3 Crear la base de datos

En el panel de Supabase, abre **SQL Editor** y ejecuta el contenido completo de cada archivo de `database/`, **uno por uno y en el orden de la Tabla [3](#tabla-3)**. Antes de pasar al siguiente, confirma que el anterior terminó sin errores.

<a id="tabla-3"></a>

**Tabla 3.** Scripts de la base de datos en orden de ejecución.

| Archivo | Qué hace | ¿Se puede repetir? |
|---|---|---|
| `01_schema.sql` | Crea las tablas, las vistas base, los triggers de inventario, contabilidad y auditoría, y activa la seguridad por filas (RLS). | No |
| `02_seed.sql` | Carga los siete roles, el plan de cuentas, el periodo inicial y datos de demostración. | No |
| `03_compras_inventario.sql` | Agrega los folios de compras y evita requisiciones y alertas duplicadas. | Sí |
| `04_contabilidad_ventas.sql` | Agrega las cuentas por pagar, los pagos a proveedores y las vistas de facturas y saldos. | Sí |
| `05_rrhh.sql` | Agrega el detalle de la nómina y su vista de consulta. | Sí |

Al terminar debe haber **42 tablas y 6 vistas** en el esquema `public`. Se comprueba con esta consulta:

```sql
select
  (select count(*) from pg_tables where schemaname = 'public') as tablas,
  (select count(*) from pg_views  where schemaname = 'public') as vistas;
```

> **Importante:** `02_seed.sql` no es opcional, porque crea los roles y las cuentas contables que el sistema necesita para funcionar.

### 2.4 Configurar e instalar la API

Desde la carpeta raíz del proyecto:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

En Windows (PowerShell) cambian tres comandos:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
copy .env.example .env
```

Después, abre `backend/.env` y llena las variables de la Tabla [4](#tabla-4) con los datos de tu proyecto de Supabase.

<a id="tabla-4"></a>

**Tabla 4.** Variables de entorno de la API (backend/.env).

| Variable | Obligatoria | Contenido y dónde se obtiene |
|---|---|---|
| `SUPABASE_URL` | Sí | Dirección del proyecto, con la forma `https://TU_PROYECTO.supabase.co`. |
| `SUPABASE_PUBLISHABLE_KEY` | Sí | Llave pública (`sb_publishable_...`). En la configuración del proyecto, sección de llaves de API. Sin ella no se puede iniciar sesión. |
| `SUPABASE_SECRET_KEY` | Sí | Llave secreta (`sb_secret_...`), en la misma sección. La API la usa para crear cuentas de usuario. |
| `DATABASE_URL` | Sí | Cadena de conexión de PostgreSQL. Usa la del **Session pooler** (puerto 5432), en la opción Connect del proyecto, y escribe la contraseña de la base. |
| `CORS_ORIGINS` | No | Direcciones web autorizadas a usar la API, separadas por comas. Por defecto, `http://localhost:5173`. |
| **TIMEZONE** | No | Zona horaria de la empresa. Por defecto, America/Mexico_City. |

Ejemplo del archivo, con valores ficticios:

```ini
SUPABASE_URL="https://TU_PROYECTO.supabase.co"
SUPABASE_PUBLISHABLE_KEY="sb_publishable_..."
SUPABASE_SECRET_KEY="sb_secret_..."
DATABASE_URL="postgresql://postgres.REF:CLAVE@HOST.pooler.supabase.com:5432/postgres"
CORS_ORIGINS="http://localhost:5173"
```

Si la contraseña de la base tiene símbolos como `@`, `#`, `/` o `:`, deben escribirse codificados dentro de la dirección (por ejemplo, `@` se escribe `%40`).

> **Nunca subas el archivo `.env` a GitHub.** Contiene la contraseña de la base y la llave secreta. El repositorio ya lo excluye en `.gitignore`.

### 2.5 Configurar e instalar la aplicación web

En otra terminal, desde la carpeta raíz del proyecto:

```bash
cd frontend
npm install
cp .env.example .env
```

<a id="tabla-5"></a>

**Tabla 5.** Variable de entorno de la aplicación web (frontend/.env).

| Variable | Obligatoria | Contenido |
|---|---|---|
| `VITE_API_URL` | No | Dirección de la API. Por defecto, `http://127.0.0.1:8000`. No debe contener secretos, porque su valor queda visible en el navegador. |

### 2.6 Crear el primer administrador

Los usuarios se dan de alta desde el propio sistema, pero solo un administrador puede hacerlo. Por eso la primera cuenta se prepara a mano, una sola vez:

1. En Supabase, entra a **Authentication > Users** y crea un usuario con correo y contraseña. Márcalo como confirmado.
2. En **SQL Editor**, ejecuta el siguiente script con **el mismo correo** en las dos líneas señaladas.

```sql
begin;
insert into usuario (id, email, nombre)
select id, email, 'Administrador' from auth.users
where email = 'admin@techsupply.test'      -- cambia el correo
on conflict (id) do nothing;

insert into usuario_rol (usuario_id, rol_id)
select u.id, r.id from usuario u cross join rol r
where u.email = 'admin@techsupply.test'    -- cambia el correo
  and r.nombre = 'admin'
on conflict do nothing;
commit;
```

3. Los demás usuarios se crean desde el sistema, en **Seguridad > Usuarios**.

## 3. Ejecución y Verificación

### 3.1 Iniciar el sistema

Se necesitan dos terminales abiertas al mismo tiempo. **Terminal 1, API:**

```bash
cd backend
source .venv/bin/activate
uvicorn app.main:app --reload
```

**Terminal 2, aplicación web:**

```bash
cd frontend
npm run dev
```

La opción `--reload` reinicia la API cuando cambia el código y solo debe usarse en desarrollo. Para detener cualquiera de los dos procesos, presiona `Ctrl + C` en su terminal.

### 3.2 Comprobar que funciona

<a id="tabla-6"></a>

**Tabla 6.** Comprobaciones después de iniciar.

| Dirección | Resultado esperado |
|---|---|
| `http://127.0.0.1:8000/health` | `{"estado":"ok","base_de_datos":"ok"}`. Confirma que la API está encendida y conectada a la base. |
| `http://127.0.0.1:8000/docs` | Documentación interactiva de la API. |
| `http://localhost:5173` | Pantalla de inicio de sesión. Al entrar con la cuenta de administrador se abre el Tablero. |

Si algo no responde como se indica, consulta la sección 9.

## 4. Organización del Código

La Tabla [7](#tabla-7) indica dónde está cada parte. Los diagramas de paquetes y componentes están en las secciones 2 y 4 del SAD.

<a id="tabla-7"></a>

**Tabla 7.** Ubicación del código por responsabilidad.

| Carpeta | Contenido |
|---|---|
| `backend/app/core` | Configuración, conexión a la base, errores, fechas, importes y folios. |
| `backend/app/components` | Componentes reutilizables: autenticación, CRUD genérico, eventos y reportes. |
| `backend/app/modules` | Un paquete por módulo: maestra, inventario, compras, ventas, contabilidad, rrhh, reportes y seguridad. |
| `backend/tests` | Pruebas unitarias y de integración. |
| `frontend/src/pages` | Pantallas de cada módulo. |
| `frontend/src/components` | Tablas, formularios, menú y control por roles. |
| `frontend/src/lib` | Comunicación con la API, sesión, permisos y formatos. |
| `database` | Scripts SQL numerados. |

Dentro de un módulo de la API, cada archivo tiene una sola responsabilidad:

- `schemas.py`: qué datos entran y salen, y cómo se validan.
- `reglas.py`: cálculos del negocio sin acceso a la base; por eso son fáciles de probar.
- `service.py`: operaciones completas con la base de datos.
- `router.py`: direcciones de la API y roles permitidos. Aquí se confirma la transacción con `conn.commit()`.
- `suscriptores.py`: reacciones a eventos de otros módulos (solo en compras y contabilidad).

## 5. Documentación de la API

### 5.1 Documentación interactiva (Swagger / OpenAPI)

FastAPI genera la documentación a partir del código, así que siempre coincide con la versión instalada. Con la API encendida, está en `/docs` (Figura [2](#figura-2)) y su definición en formato OpenAPI, en `/openapi.json`. La versión entregada tiene **143 operaciones**.

<a id="figura-2"></a>

<p align="center">
  <img src="img/fig-02-swagger.png" alt="Documentación interactiva de la API en /docs" width="760"><br>
  <em><strong>Figura 2.</strong> Documentación interactiva de la API en /docs.</em>
</p>

Para probar una operación desde esa página:

1. Presiona **Authorize**, escribe el correo en `username` y la contraseña en `password`, y confirma.
2. Abre la operación y presiona **Try it out**.
3. Llena los datos y presiona **Execute**. Las operaciones modifican la base real: usa datos de prueba.

### 5.2 Autenticación

Excepto `/auth/login` y `/health`, todas las operaciones necesitan un token. Se obtiene al iniciar sesión y se envía en el encabezado `Authorization` de cada petición:

```bash
# 1. Obtener el token
curl -X POST http://127.0.0.1:8000/auth/login \
  -d "username=CORREO" -d "password=CONTRASEÑA"

# 2. Usarlo en una consulta
curl "http://127.0.0.1:8000/api/v1/productos?q=cable&sort=-precio&limit=2" \
  -H "Authorization: Bearer TOKEN"
```

La API verifica la firma y la vigencia del token, que el usuario esté activo y que su rol tenga permiso. El rol `admin` puede usar todas las operaciones.

### 5.3 Convenciones de las consultas

Las rutas del negocio comienzan con `/api/v1`. Las listas comparten los parámetros de la Tabla [8](#tabla-8) y responden con `items`, `total`, `limit` y `offset`.

<a id="tabla-8"></a>

**Tabla 8.** Parámetros comunes de las listas.

| Parámetro | Uso | Ejemplo |
|---|---|---|
| `q` | Busca un texto en las columnas principales. | `?q=cable` |
| `sort` | Ordena por una columna; con un guion al inicio, de mayor a menor. | `?sort=-precio` |
| `limit` | Registros por página, de 1 a 100 (por defecto, 20). | `?limit=50` |
| `offset` | Registros que se saltan para avanzar de página. | `?offset=50` |
| `(columna)` | Filtra por un valor exacto, solo en las columnas permitidas. | `?activo=true` |

### 5.4 Códigos de respuesta

Los errores tienen la forma `{"detail": "mensaje"}`, con un texto que la interfaz muestra al usuario. En el código 422, `detail` puede ser una lista con cada campo incorrecto.

<a id="tabla-9"></a>

**Tabla 9.** Códigos de respuesta de la API.

| Código | Significado |
|---|---|
| **200 / 201 / 204** | Operación correcta / registro creado / eliminado o sin contenido. |
| **401** | Falta iniciar sesión, o la sesión no es válida o ya venció. |
| **403** | El rol no tiene permiso, o el usuario está inactivo o sin registrar en el ERP. |
| **404** | El registro no existe. |
| **409** | Una regla del negocio impide la operación, o el registro está duplicado. |
| **422** | Datos incompletos o con formato inválido. |
| **500** | Error interno. El detalle queda en la terminal de la API. |
| **502 / 503** | No hay comunicación con Supabase Auth o con la base de datos. |

### 5.5 Operaciones por módulo

Las siguientes tablas resumen todas las operaciones. Para abreviar, las rutas omiten el prefijo `/api/v1`; **CRUD** significa listar, consultar, crear, editar y eliminar; y **Todos** significa cualquier usuario con sesión. El administrador no se menciona porque siempre tiene permiso.

<a id="tabla-10"></a>

**Tabla 10.** Operaciones de Gestión Maestra (CRUD).

| Catálogo | Ruta | Consultar | Crear, editar y eliminar |
|---|---|---|---|
| **Proveedores** | `/proveedores` | Todos | comprador |
| **Productos** | `/productos` | Todos | comprador, almacenista |
| **Clientes** | `/clientes` | Todos | vendedor |
| **Almacenes** | `/almacenes` | Todos | almacenista |
| **Rutas de entrega** | `/rutas-entrega` | Todos | vendedor |
| **Departamentos** | `/departamentos` | Todos | rrhh |
| **Empleados** | `/empleados` | rrhh, gerente, contador | rrhh |

<a id="tabla-11"></a>

**Tabla 11.** Operaciones de Inventario.

| Operación | Método y ruta | Roles |
|---|---|---|
| **Listar y consultar movimientos** | `GET /inventario/movimientos`<br>`GET /inventario/movimientos/{id}` | Todos |
| **Registrar entrada, salida o ajuste** | `POST /inventario/movimientos` | almacenista |
| **Listar y consultar existencias por almacén** | `GET /inventario/stock`<br>`GET /inventario/stock/{id}` | Todos |
| **Listar y consultar alertas** | `GET /inventario/alertas`<br>`GET /inventario/alertas/{id}` | Todos |
| **Listar y consultar conteos cíclicos** | `GET /inventario/conteos`<br>`GET /inventario/conteos/{id}` | Todos |
| **Registrar un conteo cíclico** | `POST /inventario/conteos` | almacenista |
| **Existencias por producto** | `GET /inventario/existencias` | Todos |
| **Aplicar las diferencias del conteo como ajustes de inventario** | `POST /inventario/conteos/{id}/aplicar` | almacenista |
| **Marcar una alerta como atendida** | `POST /inventario/alertas/{id}/atender` | almacenista, comprador |
| **Análisis ABC y rotación de inventario** | `GET /inventario/analisis` | Todos |

<a id="tabla-12"></a>

**Tabla 12.** Operaciones de Compras.

| Operación | Método y ruta | Roles |
|---|---|---|
| **Listar y consultar requisiciones** | `GET /compras/requisiciones`<br>`GET /compras/requisiciones/{id}` | Todos |
| **Crear una requisición manual** | `POST /compras/requisiciones` | comprador |
| **Listar y consultar órdenes de compra** | `GET /compras/ordenes`<br>`GET /compras/ordenes/{id}` | Todos |
| **Emitir una orden de compra** | `POST /compras/ordenes` | comprador |
| **Listar y consultar recepciones** | `GET /compras/recepciones`<br>`GET /compras/recepciones/{id}` | Todos |
| **Listar y consultar devoluciones** | `GET /compras/devoluciones`<br>`GET /compras/devoluciones/{id}` | Todos |
| **Devolver al proveedor mercancía ya recibida** | `POST /compras/devoluciones` | almacenista, comprador |
| **Listar y consultar historial de precios** | `GET /compras/historial-precios`<br>`GET /compras/historial-precios/{id}` | Todos |
| **Crear requisiciones para todos los productos bajo su punto de reorden** | `POST /compras/requisiciones/generar-automaticas` | comprador, almacenista |
| **Cancelar una requisición pendiente** | `POST /compras/requisiciones/{id}/cancelar` | comprador |
| **Aprobar una orden de compra** | `POST /compras/ordenes/{id}/aprobar` | gerente |
| **Cancelar una orden sin recepciones** | `POST /compras/ordenes/{id}/cancelar` | comprador |
| **Registrar la recepción de mercancía** | `POST /compras/ordenes/{id}/recepciones` | almacenista, comprador |
| **Cumplimiento y calidad de un proveedor** | `GET /compras/proveedores/{id}/desempeno` | Todos |

<a id="tabla-13"></a>

**Tabla 13.** Operaciones de Ventas.

| Operación | Método y ruta | Roles |
|---|---|---|
| **Listar y consultar cotizaciones** | `GET /ventas/cotizaciones`<br>`GET /ventas/cotizaciones/{id}` | Todos |
| **Crear una cotización** | `POST /ventas/cotizaciones` | vendedor |
| **Listar y consultar órdenes de venta** | `GET /ventas/ordenes`<br>`GET /ventas/ordenes/{id}` | Todos |
| **Crear una orden de venta** | `POST /ventas/ordenes` | vendedor |
| **Listar y consultar facturas** | `GET /ventas/facturas`<br>`GET /ventas/facturas/{id}` | Todos |
| **Listar y consultar pagos** | `GET /ventas/pagos`<br>`GET /ventas/pagos/{id}` | Todos |
| **Listar y consultar envíos** | `GET /ventas/envios`<br>`GET /ventas/envios/{id}` | Todos |
| **Marcar como vencidas las cotizaciones abiertas con vigencia pasada** | `POST /ventas/cotizaciones/marcar-vencidas` | vendedor |
| **Aceptar la cotización y generar la orden de venta (aparta stock)** | `POST /ventas/cotizaciones/{id}/convertir` | vendedor |
| **Cancelar una orden confirmada (libera el stock apartado)** | `POST /ventas/ordenes/{id}/cancelar` | vendedor |
| **Facturar la orden (IVA 16 %) y generar su asiento contable** | `POST /ventas/ordenes/{id}/facturar` | vendedor, contador |
| **Preparar el envío de una orden facturada (genera la remisión)** | `POST /ventas/ordenes/{id}/envio` | almacenista, vendedor |
| **Despachar: la mercancía sale del almacén y se contabiliza el costo de ventas** | `POST /ventas/envios/{id}/despachar` | almacenista |
| **Confirmar la entrega al cliente** | `POST /ventas/envios/{id}/entregar` | almacenista, vendedor |
| **Registrar el pago de una factura** | `POST /ventas/facturas/{id}/pagos` | vendedor, contador |
| **Crédito disponible de un cliente** | `GET /ventas/clientes/{id}/credito` | Todos |
| **Facturas pendientes de cobro con antigüedad de saldos** | `GET /ventas/cuentas-por-cobrar` | vendedor, contador, gerente |

<a id="tabla-14"></a>

**Tabla 14.** Operaciones de Contabilidad.

| Operación | Método y ruta | Roles |
|---|---|---|
| **CRUD de plan de cuentas** | `/contabilidad/cuentas` | Consultar: contador, gerente<br>Modificar: contador |
| **CRUD de presupuestos** | `/contabilidad/presupuestos` | Consultar: contador, gerente<br>Modificar: contador, gerente |
| **Listar y consultar periodos** | `GET /contabilidad/periodos`<br>`GET /contabilidad/periodos/{id}` | contador, gerente |
| **Listar y consultar asientos** | `GET /contabilidad/asientos`<br>`GET /contabilidad/asientos/{id}` | contador, gerente |
| **Registrar un asiento manual (debe = haber)** | `POST /contabilidad/asientos` | contador |
| **Listar y consultar cuentas por pagar** | `GET /contabilidad/cuentas-por-pagar`<br>`GET /contabilidad/cuentas-por-pagar/{id}` | contador, gerente |
| **Cerrar un periodo (ya no admite asientos)** | `POST /contabilidad/periodos/{id}/cerrar` | contador |
| **Libro mayor de una cuenta** | `GET /contabilidad/mayor` | contador, gerente |
| **Balanza de comprobación** | `GET /contabilidad/balanza` | contador, gerente |
| **Estado de resultados y balance general** | `GET /contabilidad/estados-financieros` | contador, gerente |
| **Pagar a un proveedor** | `POST /contabilidad/cuentas-por-pagar/{id}/pagos` | contador |

<a id="tabla-15"></a>

**Tabla 15.** Operaciones de Recursos Humanos.

| Operación | Método y ruta | Roles |
|---|---|---|
| **CRUD de asistencia** | `/rrhh/asistencia` | Consultar: rrhh, gerente<br>Modificar: rrhh |
| **Listar y consultar vacaciones** | `GET /rrhh/vacaciones`<br>`GET /rrhh/vacaciones/{id}` | rrhh, gerente |
| **Solicitar vacaciones** | `POST /rrhh/vacaciones` | rrhh |
| **Listar y consultar recibos de nómina** | `GET /rrhh/nomina`<br>`GET /rrhh/nomina/{id}` | rrhh, gerente, contador |
| **Generar la nómina del mes y su póliza contable** | `POST /rrhh/nomina` | rrhh |
| **Resumen de asistencia del mes** | `GET /rrhh/asistencia-resumen` | rrhh, gerente |
| **Aprobar una solicitud de vacaciones** | `POST /rrhh/vacaciones/{id}/aprobar` | rrhh, gerente |
| **Cancelar una solicitud pendiente** | `DELETE /rrhh/vacaciones/{id}` | rrhh |
| **Saldo de vacaciones del año** | `GET /rrhh/empleados/{id}/vacaciones` | rrhh, gerente |
| **Calcular la nómina del mes sin guardarla (vista previa)** | `GET /rrhh/nomina-calculo` | rrhh, gerente, contador |

<a id="tabla-16"></a>

**Tabla 16.** Operaciones de Reportería. Excepto el tablero, aceptan ?formato=json, csv o pdf.

| Operación | Método y ruta | Roles |
|---|---|---|
| **Tablero de indicadores clave (KPI)** | `GET /reportes/tablero` | gerente, contador |
| **Rotación de inventario y clasificación ABC** | `GET /reportes/rotacion` | gerente, contador, almacenista |
| **Rentabilidad y margen por producto** | `GET /reportes/rentabilidad` | gerente, contador |
| **Cuentas por cobrar con antigüedad de saldos** | `GET /reportes/cuentas-por-cobrar` | gerente, contador |
| **Balanza de comprobación** | `GET /reportes/balanza` | gerente, contador |
| **Nómina de un mes** | `GET /reportes/nomina` | rrhh, gerente, contador |

<a id="tabla-17"></a>

**Tabla 17.** Operaciones de Seguridad y del sistema.

| Operación | Método y ruta | Roles |
|---|---|---|
| **Iniciar sesión (correo y contraseña)** | `POST /auth/login` | público |
| **Listar usuarios con sus roles** | `GET /usuarios` | admin |
| **Dar de alta un usuario (crea su cuenta de acceso y le asigna roles)** | `POST /usuarios` | admin |
| **Roles disponibles** | `GET /usuarios/roles` | admin |
| **Cambiar nombre, estado o roles de un usuario** | `PATCH /usuarios/{id}` | admin |
| **Listar y consultar registros de auditoría** | `GET /auditoria`<br>`GET /auditoria/{id}` | gerente, contador |
| **Datos del usuario autenticado** | `GET /me` | Todos |
| **Estado del servicio y de la base de datos** | `GET /health` | público |

## 6. Despliegue

### 6.1 Entorno local (implementado)

Es la instalación de las secciones 2 y 3: la aplicación web y la API se ejecutan en una computadora, con los puertos 5173 y 8000, y usan la base de datos y la autenticación de Supabase. Así se presenta y se entrega el sistema.

Para revisar en esa misma computadora la versión optimizada de la aplicación web:

```bash
cd frontend
npm run build                      # genera la carpeta dist/
npm run preview -- --port 5173     # la muestra en http://localhost:5173
```

### 6.2 Entorno de producción (propuesta)

> **Esta sección es una propuesta y no forma parte de la implementación entregada.** Describe cómo se instalaría el sistema en un servidor Linux para que lo usen las tres sedes. La configuración de Nginx y la API con tres procesos se comprobaron en un entorno de prueba; del servicio solo se revisó la sintaxis. Nada de esto se ha instalado en un servidor real.

Como muestra la Figura [3](#figura-3), Nginx recibe las conexiones seguras, entrega la aplicación web y dirige a la API las peticiones de datos. La API no queda expuesta directamente a internet.

**Paso 1. Instalar la API.** Copia el proyecto en `/opt/erp`, crea el entorno virtual e instala las dependencias como en la sección 2.4. Guarda las variables de entorno fuera del código, en `/etc/erp/erp.env`, con permiso de lectura solo para el administrador del servidor (`chmod 600`). En ese archivo, `CORS_ORIGINS` debe tener la dirección pública, por ejemplo `https://erp.techsupply.test`.

<a id="figura-3"></a>

<p align="center">
  <img src="img/fig-03-despliegue-propuesto.png" alt="Despliegue propuesto para producción (no implementado)" width="760"><br>
  <em><strong>Figura 3.</strong> Despliegue propuesto para producción (no implementado).</em>
</p>

**Paso 2. Crear el servicio.** El archivo `/etc/systemd/system/erp-api.service` mantiene encendida la API y la reinicia si falla. Requiere un usuario del sistema llamado `erp`.

```ini
[Unit]
Description=API del ERP TechSupply Solutions
After=network-online.target
Wants=network-online.target

[Service]
User=erp
WorkingDirectory=/opt/erp/backend
EnvironmentFile=/etc/erp/erp.env
ExecStart=/opt/erp/backend/.venv/bin/uvicorn app.main:app \
    --host 127.0.0.1 --port 8000 --workers 3
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Después, activa el servicio:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now erp-api
```

Cada proceso abre hasta 5 conexiones a la base, así que 3 procesos usan hasta 15. Antes de aumentar `--workers`, revisa el límite de conexiones del plan de Supabase.

**Paso 3. Compilar la aplicación web.** `VITE_API_URL` se fija al compilar: si la dirección cambia, hay que compilar de nuevo.

```bash
cd /opt/erp/frontend
npm ci
VITE_API_URL=https://erp.techsupply.test npm run build
sudo mkdir -p /var/www/erp
sudo cp -r dist/* /var/www/erp/
```

**Paso 4. Configurar Nginx.** Sustituye el dominio y las rutas del certificado por los reales. La línea `try_files` permite abrir o recargar cualquier pantalla sin obtener un error 404.

```nginx
server {
    listen 80;
    server_name erp.techsupply.test;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name erp.techsupply.test;
    ssl_certificate     /etc/ssl/erp/fullchain.pem;
    ssl_certificate_key /etc/ssl/erp/privkey.pem;

    root  /var/www/erp;
    index index.html;

    # Rutas de la API
    location ~ ^/(api/|auth/|health$|docs|openapi\.json$) {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Pantallas del sistema
    location / {
        try_files $uri /index.html;
    }
}
```

Comprueba la configuración y aplícala:

```bash
sudo nginx -t && sudo systemctl reload nginx
```

**Paso 5. Verificar.** Comprueba que `https://TU_DOMINIO/health` responda `ok`, inicia sesión y recarga una pantalla interna, como `/ventas/ordenes`.

### 6.3 Lista de revisión para producción

- El certificado HTTPS es válido y se renueva automáticamente.
- `CORS_ORIGINS` contiene solo la dirección pública del sistema.
- El puerto 8000 no está abierto hacia internet.
- La base es nueva y no conserva los registros de demostración de `02_seed.sql` (proveedor, productos, cliente, almacén y sus existencias). Los roles, el plan de cuentas y el periodo sí se necesitan.
- Se decidió si `/docs` debe ser público. Para ocultarlo, quita `docs` y `openapi` de la configuración de Nginx.
- Hay respaldos programados y un servicio externo consulta `/health` para avisar si el sistema deja de responder.

## 7. Seguridad, Operación y Mantenimiento

### 7.1 Medidas de seguridad

- **Llaves y contraseñas:** solo se guardan en `.env` o en las variables del servidor. Si alguna se publica por error, hay que generar otra en Supabase de inmediato; borrarla del repositorio no basta.
- **Permisos por rol:** la interfaz oculta lo que el usuario no puede usar, pero quien decide es la API, con `require_roles` en cada operación.
- **Seguridad por filas (RLS):** está activa en todas las tablas y sin políticas de acceso. Así, nadie puede leerlas con la llave pública de Supabase; solo la API llega a los datos.
- **Auditoría:** los triggers guardan quién hizo cada cambio y cuándo. Se consulta en **Seguridad > Auditoría**.
- **Baja de usuarios:** en lugar de borrarlos, se desactivan desde **Seguridad > Usuarios**, para conservar su historial.

El sistema no tiene pantalla para recuperar contraseñas. Si un usuario olvida la suya, el administrador la restablece desde **Authentication > Users** en Supabase.

### 7.2 Respaldo y restauración

Además de los respaldos que ofrezca el plan de Supabase, se puede generar una copia propia con `pg_dump`. Su versión debe ser igual o mayor que la de PostgreSQL en el servidor.

```bash
pg_dump "DATABASE_URL" --schema=public --no-owner -Fc -f respaldo.dump
```

Para restaurarla en una base **de prueba** y comprobar que sirve:

```bash
pg_restore --clean --if-exists --no-owner -d "URL_BASE_DESTINO" respaldo.dump
```

> **Advertencia:** `--clean` borra las tablas existentes en el destino antes de restaurar. Revisa dos veces la dirección. Las cuentas de acceso están en Supabase Auth y no se incluyen en esta copia; deben existir en el destino con los mismos identificadores.

### 7.3 Ejecutar las pruebas

Se recomienda ejecutarlas antes de subir cualquier cambio. Las pruebas de integración crean datos, por lo que necesitan una base PostgreSQL local y separada. **Nunca pongas en `TEST_DATABASE_URL` la base real.**

```bash
# API: solo pruebas unitarias (desde backend/, con el entorno virtual activo)
pytest

# Aplicación web (desde frontend/)
npm test
```

Para incluir la integración, se prepara una base de prueba una sola vez y se indica su dirección:

```bash
# Desde la carpeta raíz del proyecto
createdb erp_prueba
psql erp_prueba -c "create schema auth;
  create table auth.users (id uuid primary key, email text);"
for f in database/0*.sql; do
  psql -v ON_ERROR_STOP=1 erp_prueba -f "$f"
done

cd backend
TEST_DATABASE_URL="postgresql://USUARIO:CLAVE@localhost:5432/erp_prueba" \
  pytest --cov=app
```

En la versión entregada pasan las 198 pruebas de la API, con 97 % de cobertura, y las 41 de la aplicación web. Los casos y resultados están en el Documento de Pruebas.

### 7.4 Actualizar el sistema

1. Genera un respaldo de la base de datos.
2. Descarga los cambios con `git pull`.
3. Actualiza las dependencias: `pip install -r requirements.txt` en la API y `npm install` en la aplicación web.
4. Ejecuta, en orden, **solo los scripts nuevos** de `database/`.
5. Ejecuta las pruebas y reinicia la API. En producción, compila y copia de nuevo la aplicación web.

### 7.5 Registros de la API

La API escribe las peticiones y los errores en la terminal donde se ejecuta. En el despliegue propuesto se consultan con `journalctl -u erp-api -f`.

## 8. Guía de Extensión

Estos ejemplos muestran cómo agregar funciones siguiendo la estructura existente. **No forman parte del sistema entregado**, salvo el de la sección 8.2, que usa código real. Todos se probaron sobre la versión entregada.

### 8.1 Agregar un catálogo

Los catálogos usan el CRUD genérico: basta con describirlos para obtener sus operaciones, validaciones, permisos y pantalla. Como ejemplo se agrega un catálogo de marcas.

**Paso 1. Tabla.** Crea `database/06_marca.sql` y ejecútalo. Toda tabla nueva debe activar RLS y el trigger de auditoría.

```sql
begin;
create table if not exists marca (
  id uuid primary key default gen_random_uuid(),
  nombre text not null unique,
  activo boolean not null default true
);
alter table marca enable row level security;
create or replace trigger trg_aud
  after insert or update or delete on marca
  for each row execute function fn_auditar();
commit;
```

**Paso 2. Validación.** En `backend/app/modules/maestra/schemas.py`:

```python
class MarcaIn(_Entrada):
    nombre: Texto
    activo: bool = True


class MarcaOut(MarcaIn, _Salida):
    id: UUID
```

**Paso 3. API.** En `backend/app/modules/maestra/router.py`, agrega un elemento a la lista `CATALOGOS`:

```python
(
    Resource("marca", searchable=("nombre",), filterable=("activo",),
             sortable=("nombre", "id"), default_sort="nombre",
             soft_delete=True, write_roles=("comprador",)),
    "/marcas", s.MarcaIn, s.MarcaOut,
),
```

Con `soft_delete=True`, eliminar solo marca el registro como inactivo. Sin `read_roles`, cualquier usuario con sesión puede consultarlo.

**Paso 4. Pantalla.** En `frontend/src/pages/Catalogos.tsx`, agrega la configuración dentro de `CONFIG`:

```tsx
marcas: {
  title: 'Marcas', subtitle: 'Marcas de los productos',
  path: '/marcas', writeRoles: ['comprador'],
  defaultSort: 'nombre', createText: '+ Nueva marca',
  placeholder: 'Buscar por nombre', deleteText: 'Dar de baja',
  filtros: [FILTRO_ACTIVO],
  columns: [{ key: 'nombre', header: 'Nombre', sort: 'nombre' }, activo],
  fields: [
    { name: 'nombre', label: 'Nombre', type: 'text', required: true },
    { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
  ],
},
```

**Paso 5. Menú.** En `frontend/src/lib/permissions.ts`, dentro del grupo Catálogos de `MENU`:

```tsx
{ to: '/catalogos/marcas', label: 'Marcas' },
```

### 8.2 Agregar una operación con reglas de negocio

Cuando hay condiciones que cumplir, la lógica va en `service.py` y la ruta solo la llama. Este es el código real que cancela una requisición:

```python
# modules/compras/service.py
def cancelar_requisicion(conn: psycopg.Connection, requisicion_id: UUID) -> dict:
    fila = conn.execute(
        "select * from requisicion where id = %s for update", [requisicion_id]
    ).fetchone()
    if fila is None:
        raise NoEncontrado("Requisición no encontrada")
    if fila["estado"] != "pendiente":
        raise ErrorDeNegocio(
            f"La requisición está {fila['estado']}; "
            "solo se cancelan las pendientes", 409)
    return conn.execute(
        "update requisicion set estado = 'cancelada' where id = %s returning *",
        [requisicion_id],
    ).fetchone()


# modules/compras/router.py
@router.post("/requisiciones/{requisicion_id}/cancelar",
             response_model=s.RequisicionOut, dependencies=COMPRADOR, tags=[TAG],
             summary="Cancelar una requisición pendiente")
def cancelar_requisicion(requisicion_id: UUID,
                         conn: psycopg.Connection = Depends(get_conn)):
    fila = service.cancelar_requisicion(conn, requisicion_id)
    conn.commit()
    return fila
```

Al escribir una operación nueva:

- Usa `for update` al leer el registro que vas a cambiar, para evitar que dos usuarios lo modifiquen al mismo tiempo.
- Envía los valores siempre como parámetros (`%s`). Nunca los unas al texto del SQL.
- Lanza `ErrorDeNegocio` o `NoEncontrado`; la API los convierte en el código de respuesta correcto y deshace los cambios.
- Coloca los cálculos en `reglas.py` y agrega su prueba en `backend/tests`.

### 8.3 Agregar un reporte

El componente de reportería genera los tres formatos a partir de las mismas columnas. En `backend/app/modules/reportes/router.py`:

```python
@router.get("/bajo-minimo",
            dependencies=[Depends(require_roles("almacenista", "gerente"))],
            summary="Productos por debajo de su punto de reorden")
def bajo_minimo(formato: Formato = FORMATO,
                conn: psycopg.Connection = Depends(get_conn)):
    filas = conn.execute(
        "select sku, nombre, punto_reorden, disponible from v_stock_bajo order by sku"
    ).fetchall()
    columnas = [C("sku", "SKU"), C("nombre", "Producto"),
                C("punto_reorden", "Reorden", True),
                C("disponible", "Disponible", True)]
    return responder(formato, "bajo-minimo", "Productos bajo mínimo", columnas, filas)
```

El tercer valor de `C` indica que la columna es numérica. Para mostrar el reporte en pantalla, agrégalo a la lista `REPORTES` de `frontend/src/pages/Reportes.tsx`:

```tsx
{ id: 'bajo-minimo', titulo: 'Productos bajo mínimo',
  descripcion: 'Productos por debajo de su punto de reorden.',
  path: '/reportes/bajo-minimo', roles: ['almacenista', 'gerente'] },
```

Los roles `comprador` y `vendedor` no tienen acceso al Centro de reportes. Para dárselo, agrega el rol en la ruta `reportes` de `App.tsx` y en el menú de `permissions.ts`.

### 8.4 Reaccionar a un evento

Los módulos se comunican con los eventos de la Tabla [18](#tabla-18). Un módulo puede reaccionar a ellos sin modificar al que los publica.

<a id="tabla-18"></a>

**Tabla 18.** Eventos disponibles.

| Evento | Lo publica | Reacción actual |
|---|---|---|
| `stock.cambiado` | Inventario y Ventas | Compras crea o cierra alertas y requisiciones. |
| `recepcion.registrada` | Compras | Contabilidad registra la compra y la cuenta por pagar. |
| `devolucion.registrada` | Compras | Contabilidad registra la devolución y reduce la deuda. |
| `venta.facturada` | Ventas | Contabilidad registra la venta y el IVA. |
| `venta.despachada` | Ventas | Contabilidad registra el costo de ventas. |
| `pago.registrado` | Ventas | Contabilidad registra el cobro. |
| `nomina.generada` | Recursos Humanos | Contabilidad registra la póliza de nómina. |

Como ejemplo, este archivo `backend/app/modules/ventas/suscriptores.py` anota cada cobro en el registro de la API:

```python
import logging

from app.components.events import suscribir

log = logging.getLogger("erp")


def al_cobrar(conn, *, folio, monto, **_) -> None:
    log.warning("Cobro de la factura %s por %s", folio, monto)


def registrar() -> None:
    suscribir("pago.registrado", al_cobrar)
```

Después se activa en `backend/app/main.py`, junto a los demás suscriptores:

```python
from app.modules.ventas import suscriptores as ventas_suscriptores

ventas_suscriptores.registrar()
```

El suscriptor trabaja dentro de la misma transacción: si falla, se deshace toda la operación original. Por eso no debe llamar a servicios externos lentos, como el envío de correos.

### 8.5 Agregar una pantalla

1. Crea el componente en `frontend/src/pages`. Para una lista con formulario, reutiliza `ResourcePage`.
2. Registra su dirección en `frontend/src/App.tsx`. Si es exclusiva de ciertos roles, envuélvela con la función `g`.
3. Agrega la opción al `MENU` de `frontend/src/lib/permissions.ts` con los mismos roles.
4. Comprueba que la API también exija esos roles.

### 8.6 Antes de integrar un cambio

- Trabaja en una rama propia (`feature/...` o `fix/...`) y revisa el cambio antes de unirlo.
- No modifiques los scripts SQL ya ejecutados: agrega uno nuevo con el siguiente número.
- Ejecuta las pruebas de ambas partes y `npm run build`, que también revisa los tipos.
- Actualiza este manual y el SAD si cambian la instalación, la estructura o los permisos.

## 9. Problemas Frecuentes

<a id="tabla-19"></a>

**Tabla 19.** Problemas frecuentes y su solución.

| Síntoma | Causa | Solución |
|---|---|---|
| **Al iniciar la API: supabase_url, Field required** | Falta el archivo `.env`, está incompleto o el comando se ejecutó en otra carpeta. | Crear `backend/.env` (sección 2.4) y ejecutar uvicorn desde `backend/`. |
| **Al iniciar la API: pool initialization incomplete** | No hay conexión con la base. | Revisar internet, la contraseña y los símbolos especiales en `DATABASE_URL`. Comprobar que el proyecto de Supabase no esté pausado. |
| **Al iniciar la API: address already in use** | Otro programa usa el puerto 8000. | Cerrar la otra terminal, o usar `--port 8001` y cambiar `VITE_API_URL`. |
| **La pantalla dice: No hay conexión con el servidor** | La API está apagada o no autoriza la dirección de la aplicación web (CORS). | Abrir `/health`. Si responde, revisar que `CORS_ORIGINS` tenga la misma dirección que muestra el navegador. |
| **La aplicación web abre en el puerto 5174** | El 5173 estaba ocupado y Vite usó el siguiente, que no está autorizado. | Cerrar el otro proceso y reiniciar, o agregar la nueva dirección a `CORS_ORIGINS`. |
| **Tu usuario no está registrado o está inactivo en el ERP** | La cuenta existe en Supabase, pero no en el ERP, o fue desactivada. | Primera cuenta: sección 2.6. Las demás: un administrador la revisa en Seguridad > Usuarios. |
| **El inicio de sesión es correcto, pero enseguida aparece: Sesión inválida o expirada** | El proyecto de Supabase firma los tokens con un secreto compartido (HS256). | Cambiar a llaves de firma asimétricas (JWT signing keys) en la configuración del proyecto de Supabase. |
| Falta `SUPABASE_SECRET_KEY` al crear un usuario | La llave secreta no está configurada. | Agregarla en `backend/.env` y reiniciar la API. |
| `02_seed.sql` marca duplicate key | Ya se había ejecutado. | No hay que hacer nada: el script se cancela completo y no cambia los datos. |
| **Periodo cerrado o fecha fuera del periodo** | Se intenta registrar un asiento en un mes cerrado. | Usar una fecha de un periodo abierto. |
| Cambié `.env` y nada cambió | Las variables se leen al iniciar. | Detener y volver a iniciar la API y la aplicación web. |
