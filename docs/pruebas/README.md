# Documento de Pruebas

**ERP TechSupply Solutions**

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

> Versión en PDF: [TS-Pruebas.pdf](TS-Pruebas.pdf) · Documentos relacionados: [Requisitos (SRS)](../srs/README.md) y [Arquitectura (SAD)](../sad/README.md)

## 1. Plan de pruebas

**Objetivo:** verificar que los 7 módulos (Maestra, Inventario, Compras, Ventas, Contabilidad, RR.HH., Reportes/Seguridad) cumplen las reglas de negocio y que el sistema responde con carga razonable.

| Nivel | Herramienta | Alcance | Criterio de aceptación |
|---|---|---|---|
| **Unitarias** | pytest | Reglas de negocio puras (IVA, crédito, nómina, vacaciones, ABC, cuentas por pagar…) | 100 % pasan |
| **Integración API** | pytest + PostgreSQL de prueba | Endpoints reales + BD (transacciones, eventos entre módulos, roles) | 100 % pasan |
| **Cobertura** | pytest-cov | Backend completo | ≥ 70 % (rúbrica) |
| **Frontend** | vitest + Testing Library | Utilidades, permisos, formularios, componentes | 100 % pasan |
| **Rendimiento/carga** | Usuarios simulados | 11 consultas/reportes con usuarios concurrentes | p95 ≤ 2 s consultas, ≤ 5 s reportes, 0 errores |

**Entorno:** BD PostgreSQL 16 local (misma estructura SQL que Supabase). Las pruebas nunca apuntan a la BD real (solo `TEST_DATABASE_URL`).

**Datos de carga:** 5,002 productos, 30,002 movimientos, 301 clientes, 300 facturas.

## 2. Casos de prueba (principales)

| ID | Módulo | Caso | Resultado esperado |
|---|---|---|---|
| **CP-01** | Seguridad | Login con credenciales inválidas | Mensaje de error, sin sesión |
| **CP-02** | Seguridad | Usuario sin rol accede a recurso restringido | 403 |
| **CP-03** | Seguridad | Admin no puede desactivarse ni quitar al último admin | Rechazado |
| **CP-04** | Seguridad | Crear usuario duplicado | 409 |
| **CP-05** | Maestra | CRUD de producto, cliente, proveedor, almacén | Alta/edición/baja correcta, validaciones |
| **CP-06** | Inventario | Ajuste sin motivo | Rechazado |
| **CP-07** | Inventario | Conteo físico y aplicar diferencias | Existencias ajustadas, movimiento registrado |
| **CP-08** | Inventario | Análisis ABC y requisiciones automáticas por stock mínimo | Clasificación y sugerencias correctas |
| **CP-09** | Compras | OC crear → aprobar → recibir | Stock sube, se genera cuenta por pagar y asiento |
| **CP-10** | Compras | Devolución de compra | Stock baja, evento registrado |
| **CP-11** | Ventas | Cotización → convertir a orden | OV con folio y stock reservado |
| **CP-12** | Ventas | Control de crédito excedido | Orden rechazada |
| **CP-13** | Ventas | OV facturar → enviar → despachar → entregar | Estados válidos, IVA 16 %, asiento |
| **CP-14** | Ventas | Pago mayor al saldo | Rechazado |
| **CP-15** | Contabilidad | Asiento manual descuadrado | Botón/endpoint rechaza |
| **CP-16** | Contabilidad | Balanza de comprobación | Debe = Haber |
| **CP-17** | Contabilidad | Periodos, mayor, estados financieros, presupuesto | Cálculos correctos |
| **CP-18** | RR.HH. | Asistencia y resumen | Conteo de faltas/retardos correcto |
| **CP-19** | RR.HH. | Vacaciones aprobar + saldo (LFT) | Saldo descontado |
| **CP-20** | RR.HH. | Nómina calcular/generar (descuento por faltas, retención) | Neto correcto, asiento generado |
| **CP-21** | Reportes | 5 reportes en JSON, CSV y PDF | Descarga correcta |
| **CP-22** | Reportes | Tablero (ventas, utilidad, por cobrar/pagar, inventario) | Cifras coinciden con BD |
| **CP-23** | Auditoría | Cambio genera registro con usuario | Registro visible a gerente/contador |
| **CP-24** | UI | Menú según rol (vendedor) y vista móvil 390 px | Sin opciones prohibidas ni scroll horizontal |
| **CP-25** | Zona horaria | Fecha de documento en America/Mexico_City | Fecha local correcta |

## 3. Reporte de ejecución

| Suite | Pruebas | Pasaron | Fallaron | Notas |
|---|:---:|:---:|:---:|---|
| **Backend pytest** (con BD de prueba) | 198 | 198 | 0 | Cobertura **97 %** (2,409 líneas, 67 sin cubrir) |
| **Frontend vitest** | 41 | 41 | 0 | Cobertura de código frontend aprox. 42 % |

<details>
<summary><strong>Desglose de las 198 pruebas del backend</strong></summary>

| Grupo | Pruebas | Grupo | Pruebas |
|---|:---:|---|:---:|
| Integración API | 14 | Reglas RR.HH. | 26 |
| Auth | 2 | Reglas ventas | 14 |
| Compras/inventario | 8 | Reportería | 6 |
| Eventos | 4 | RR.HH./reportes | 9 |
| Consultas | 12 | Esquemas | 10 |
| Reglas compras | 19 | Seguridad | 12 |
| Reglas contabilidad | 24 | Gestión de usuarios | 17 |
| Reglas inventario | 11 | Ventas/contabilidad | 10 |

</details>

**Defectos hallados y corregidos durante las pruebas:**

- Desfase de zona horaria UTC vs México.
- Función de pago parcial.
- Ruta de empleados sin parámetro.
- Botones de edición en listados de solo lectura.

### 3.1 Evidencia de ejecución en la máquina del equipo (Ubuntu)

Salida real de `npm test` (vitest 2.1.9) ejecutada por la desarrolladora en su equipo:

```text
RUN  v2.1.9 /home/mayeyiii/erp-techsupply/frontend

OK src/__tests__/components.test.tsx (9)
OK src/__tests__/lib.test.ts (21)
OK src/__tests__/resource.test.tsx (8) 564ms

Test Files  3 passed (3)
     Tests  38 passed (38)
```

> **Nota:** en esa ejecución eran 38 pruebas; al agregar el módulo de usuarios y auditoría la suite creció a 41 (tabla anterior). Las advertencias de React Router (v7 future flags) son avisos de versión, no fallos.

## 4. Matriz de trazabilidad requisito → componente → prueba

| Requisito | Componente | Pruebas |
|---|---|---|
| **RF** Autenticación y roles | C-01 Auth, `require_roles` | `test_security`, `test_auth_router`, CP-01/02 |
| **RF** Gestión de usuarios y auditoría | `modules/seguridad`, C-04 | `test_seguridad` (17), CP-03/04/23 |
| **RF** Catálogos maestros | C-07 CRUD genérico | `test_api_integration`, `test_queries`, CP-05 |
| **RF** Búsqueda | C-02 Search | `test_queries`, CP-05 |
| **RF** Existencias, movimientos, conteos, ABC, requisiciones | `modules/inventario` | `test_reglas_inventario`, `test_compras_inventario_integration`, CP-06/07/08 |
| **RF** Órdenes de compra, recepción, devoluciones | `modules/compras` + C-05 eventos | `test_reglas_compras`, `test_events`, CP-09/10 |
| **RF** Cotización, OV, crédito, facturación, envíos, pagos, comisión | `modules/ventas` | `test_reglas_ventas`, `test_ventas_contabilidad_integration`, CP-11…14 |
| **RF** Contabilidad: asientos, balanza, mayor, periodos, presupuesto, CxP/CxC | `modules/contabilidad` | `test_reglas_contabilidad` (24), CP-15/16/17 |
| **RF** RR.HH.: asistencia, vacaciones, nómina | `modules/rrhh` | `test_reglas_rrhh` (26), `test_rrhh_reportes_integration`, CP-18/19/20 |
| **RF** Reportes y tablero (JSON/CSV/PDF) | C-03 Reporting | `test_reporting`, CP-21/22 |
| **RF** Validación de datos | C-06 Validation | `test_schemas`, CP-05/06/14/15 |
| **RNF** Zona horaria | `core/fechas.py` | pruebas de integración, CP-25 |
| **RNF** Usabilidad y roles en UI | frontend permissions | vitest, CP-24 |
| **RNF** Rendimiento | pool, consultas | [Sección 5](#5-pruebas-de-rendimiento-y-carga) |

## 5. Pruebas de rendimiento y carga

**Entorno:** sandbox de 2 núcleos, **un solo proceso uvicorn**, BD PostgreSQL local (no Supabase; la latencia contra Supabase añadirá red). Solo peticiones GET. Cada usuario simula navegación con pausas de 0.5–3 s.

**Versión medida:** los resultados corresponden a una versión de trabajo del equipo. El script de carga y los ajustes de conexión usados en esa medición no forman parte del repositorio entregado.

**Latencia con un usuario:** todas las consultas ≤ 0.02 s; excepto PDF de rotación ABC con 5,000 productos aprox. 1.5 s.

### 5.1 50 usuarios concurrentes

Se repitió la prueba cuatro veces con las mismas condiciones. Todas terminaron con **0 errores**, pero los tiempos varían mucho entre corridas porque el servidor de pruebas tiene solo 2 núcleos y un solo proceso:

| Corrida | Peticiones | Errores | Escenarios que cumplen su límite p95 |
|:---:|---:|---:|:---:|
| 1 | 465 | 0 | 10 de 11 |
| 2 | 329 | 0 | 9 de 11 |
| 3 | 359 | 0 | 7 de 11 |
| 4 | 383 | 0 | 2 de 11 |

**Detalle de la corrida 4 (la más desfavorable):** **50 usuarios simultáneos** (con pausas de 0.5 a 3.0 s entre acciones), 24 s, 383 peticiones (16.0 por segundo), 0 con error. Resultado global: **NO CUMPLE** el requisito.

| Petición | Correctas | Errores | Mediana (ms) | p95 (ms) | Máx (ms) | Límite p95 | Cumple |
|---|---:|---:|---:|---:|---:|:---:|:---:|
| Listar productos | 80 | 0 | 316 | 3539 | 3995 | 2 s | No |
| Buscar productos | 63 | 0 | 45 | 3904 | 4552 | 2 s | No |
| Existencias | 54 | 0 | 303 | 2633 | 4333 | 2 s | No |
| Órdenes de venta | 34 | 0 | 352 | 3075 | 3555 | 2 s | No |
| Facturas | 40 | 0 | 400 | 3258 | 3755 | 2 s | No |
| Asientos contables | 27 | 0 | 13 | 4144 | 4360 | 2 s | No |
| Balanza de comprobación | 17 | 0 | 527 | 3773 | 4431 | 2 s | No |
| Tablero (dashboard) | 28 | 0 | 454 | 5214 | 5316 | 5 s | No |
| Reporte: rentabilidad | 22 | 0 | 611 | 2514 | 4817 | 5 s | Sí |
| Reporte: rotación ABC (PDF) | 8 | 0 | 9532 | 9769 | 9769 | 5 s | No |
| Reporte: cuentas por cobrar (CSV) | 10 | 0 | 482 | 3914 | 3914 | 5 s | Sí |

### 5.2 200 usuarios concurrentes

**200 usuarios simultáneos** (con pausas de 0.5 a 3.0 s entre acciones), 71 s, 241 peticiones (3.4 por segundo), 197 con error. Resultado global: **NO CUMPLE** el requisito.

| Petición | Correctas | Errores | Mediana (ms) | p95 (ms) | Máx (ms) | Límite p95 | Cumple |
|---|---:|---:|---:|---:|---:|:---:|:---:|
| Listar productos | 11 | 44 | 391 | 1149 | 1149 | 2 s | No |
| Buscar productos | 5 | 37 | 628 | 1561 | 1561 | 2 s | No |
| Existencias | 4 | 26 | 396 | 1447 | 1447 | 2 s | No |
| Órdenes de venta | 2 | 16 | 1237 | 1433 | 1433 | 2 s | No |
| Facturas | 2 | 16 | 16433 | 31787 | 31787 | 2 s | No |
| Asientos contables | 3 | 10 | 30 | 623 | 623 | 2 s | No |
| Balanza de comprobación | 2 | 12 | 1308 | 2596 | 2596 | 2 s | No |
| Tablero (dashboard) | 3 | 10 | 2045 | 3509 | 3509 | 5 s | No |
| Reporte: rentabilidad | 4 | 10 | 459 | 1545 | 1545 | 5 s | No |
| Reporte: rotación ABC (PDF) | 3 | 10 | 5259 | 5317 | 5317 | 5 s | No |
| Reporte: cuentas por cobrar (CSV) | 5 | 6 | 1651 | 32617 | 32617 | 5 s | No |

### 5.3 Análisis y conclusiones

- **Disponibilidad:** con 50 usuarios concurrentes no hubo ningún error en ninguna de las 4 corridas.
- **Tiempos:** las medianas son bajas (decenas a cientos de milisegundos en la mayoría de consultas), pero el p95 se dispara cuando se genera el PDF de rotación ABC con 5,000 productos: ese trabajo ocupa el único proceso y retrasa a las demás peticiones. Por eso el cumplimiento del límite p95 de 2 s va de 10 de 11 escenarios en la mejor corrida a 2 de 11 en la peor. **Con la configuración actual (un proceso) el límite de 2 s no se cumple de forma consistente.**
- **200 usuarios concurrentes:** no cumple (errores por tiempo de espera). Es una limitación de configuración de un solo proceso en 2 núcleos, no de diseño.
- **Recomendaciones (no aplicadas):** varios procesos (`uvicorn --workers 4` o gunicorn), limitar las filas del PDF o generarlo de forma asíncrona, y respetar el límite de conexiones del plan de Supabase si se aumenta el tamaño del pool.
- **Alcance:** pruebas hechas en un servidor de 2 núcleos con BD local; contra Supabase y en un servidor con más núcleos los resultados serán distintos y deben volver a medirse.
