# ERP TechSupply Solutions

Sistema web que integra las operaciones de **TechSupply Solutions**, una distribuidora de componentes electrónicos y suministros de TI. Conecta compras, inventario, ventas, contabilidad y recursos humanos: por ejemplo, al recibir una compra aumenta el inventario y se registra la deuda con el proveedor.

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

<p align="center">
  <img src="docs/img/tablero.png" alt="Tablero de indicadores del ERP" width="760">
</p>

## Documentación

| Documento | Contenido |
|---|---|
| [Requisitos (SRS)](docs/srs/README.md) | Qué debe hacer el sistema |
| [Arquitectura (SAD)](docs/sad/README.md) | Vistas 4+1, diagramas, componentes y decisiones de diseño |
| [Pruebas](docs/pruebas/README.md) | Plan, casos, resultados y trazabilidad |
| [Manual Técnico](docs/manual-tecnico/README.md) | Instalación, API, despliegue, mantenimiento y extensión |
| [Manual de Usuario](docs/manual-usuario/README.md) | Uso del sistema paso a paso, por módulo y rol |

## Módulos

| Módulo | Funciones principales |
|---|---|
| **Gestión Maestra** | Productos, proveedores, clientes, almacenes, rutas, departamentos y empleados |
| **Compras** | Requisiciones, órdenes de compra, aprobación, recepciones y devoluciones |
| **Inventario** | Existencias, movimientos, conteos cíclicos, alertas y análisis ABC |
| **Ventas** | Cotizaciones, control de crédito, órdenes, facturas, envíos y cobros |
| **Contabilidad** | Pólizas automáticas, libro mayor, balanza, estados financieros y cuentas por pagar |
| **Recursos Humanos** | Asistencia, vacaciones y nómina |
| **Reportería** | Tablero de indicadores y reportes en PDF y CSV |
| **Seguridad** | Usuarios, siete roles y auditoría de cambios |

## Tecnologías y estructura

| Carpeta | Contenido | Tecnologías |
|---|---|---|
| [`frontend/`](frontend) | Aplicación web | React, TypeScript y Vite |
| [`backend/`](backend) | API REST | Python, FastAPI y psycopg |
| [`database/`](database) | Scripts SQL numerados | PostgreSQL en Supabase |
| [`docs/`](docs) | Documentación del proyecto | Markdown, Word y PDF |

La API usa **arquitectura en capas**, eventos internos entre módulos y siete componentes reutilizables. El inicio de sesión se valida con Supabase Auth.

## Instalación rápida

**Requisitos:** Git, Python 3.11 o superior, Node.js 20 o superior y un proyecto de [Supabase](https://supabase.com).

**1. Código**

```bash
git clone https://github.com/marelyjacome55/erp-techsupply.git
cd erp-techsupply
```

**2. Base de datos.** En el SQL Editor de Supabase, ejecuta los cinco archivos de `database/`, uno por uno y en orden, del `01` al `05`.

**3. API**

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
cp .env.example .env           # llena los datos de tu proyecto de Supabase
uvicorn app.main:app --reload
```

**4. Aplicación web**, en otra terminal, desde la carpeta raíz:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

**5. Primer administrador.** Antes de entrar, crea la cuenta como indica la [sección 2.6 del Manual Técnico](docs/manual-tecnico/README.md#26-crear-el-primer-administrador).

| Servicio | Dirección |
|---|---|
| Aplicación web | http://localhost:5173 |
| Documentación de la API (Swagger) | http://127.0.0.1:8000/docs |
| Estado del sistema | http://127.0.0.1:8000/health |

> El archivo `.env` contiene claves privadas y no debe subirse al repositorio.

## Pruebas

```bash
cd backend && pytest        # con el entorno virtual activo
cd frontend && npm test     # desde la carpeta raíz, en otra terminal
```

| Parte | Resultado | Cobertura |
|---|---|---|
| API | 198 pruebas aprobadas | 97 % |
| Aplicación web | 41 pruebas aprobadas | 42 % |

Las 198 pruebas de la API incluyen las de integración, que necesitan una base PostgreSQL de prueba ([cómo prepararla](docs/manual-tecnico/README.md#73-ejecutar-las-pruebas)). Sin ella, `pytest` ejecuta solo las 149 unitarias.

## Alcance

El sistema se ejecuta y se presenta en un **entorno local**, con la base de datos y la autenticación en Supabase. El despliegue en un servidor está documentado como [propuesta](docs/manual-tecnico/README.md#62-entorno-de-producción-propuesta). Las facturas son registros internos, sin timbrado del SAT, y la nómina usa una retención simplificada del 10 %.
