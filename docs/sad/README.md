# Documento de Arquitectura de Software (SAD)

**ERP TechSupply Solutions**

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

> Versión en Word: [TS-SAD.docx](TS-SAD.docx) · Documento relacionado: [Especificación de Requisitos (SRS)](../srs/README.md)
>
> Haz clic en cualquier diagrama para verlo en tamaño completo.

## 1. Propósito, Alcance y Contexto Arquitectónico

### 1.1 Propósito y Alcance

Este documento describe la arquitectura de software del **ERP TechSupply Solutions** bajo el enfoque **4 + 1 vistas**. Su objetivo es documentar el *cómo* está construido el sistema —capas, módulos, componentes reutilizables, comunicación interna, persistencia y despliegue— para servir de guía técnica al equipo de desarrollo, facilitar el mantenimiento y demostrar la trazabilidad directa frente a los requisitos definidos en el SRS.

Cubre la totalidad de los ocho módulos implementados: Gestión Maestra (maestra), Compras (compras), Inventario (inventario), Ventas (ventas), Contabilidad (contabilidad), Recursos Humanos (rrhh), Reportería (reportes) y Seguridad (seguridad).

### 1.2 Estilo Arquitectónico General

El sistema adopta una **arquitectura en capas** como base estructural, complementada con dos patrones clave para reducir el acoplamiento y maximizar la reutilización:

- **Eventos / Observadores internos (síncronos):** Un bus interno en memoria (`events.py`) permite que los módulos operativos publiquen hechos de negocio (como una factura, un despacho o una nómina generada) sin conocer directamente a los módulos que reaccionan. Todos los suscriptores se ejecutan dentro de la misma transacción de base de datos; si un suscriptor falla, se revierte toda la operación.
- **Puertos y Adaptadores (componentes transversales):** Las capacidades comunes se exponen mediante contratos estables e independientes de la lógica de negocio: autenticación (`AuthPort`), búsqueda avanzada y CRUD genérico (Resource, `crud_router` y `CrudRepository`) y reportería (Columna y responder). Autenticación es la única que define un puerto formal, porque depende de un proveedor externo.

### 1.3 Stack Tecnológico

**Tabla 1.** Tecnologías utilizadas por capa.

| Capa / Área | Tecnología | Uso principal |
|---|---|---|
| **Frontend** | React + TypeScript + Vite | Interfaz web modular SPA con tipado estricto. |
| **Backend / API** | Python + FastAPI + Uvicorn | API REST, validación con Pydantic y documentación OpenAPI automática (`/docs`). |
| **Acceso a datos** | psycopg / SQL directo parametrizado | Ejecución transaccional sobre PostgreSQL con bloqueos de fila (FOR UPDATE) y locks asesores (`pg_advisory_xact_lock`). |
| **Base de datos** | PostgreSQL (Supabase) | Persistencia relacional normalizada (3FN), vistas calculadas, *triggers* de auditoría y *Row Level Security* (RLS). |
| **Autenticación** | Supabase Auth + JWT | Gestión de identidad externa y validación de sesiones/tokens en cada petición. |
| **Reportería** | ReportLab + CSV/JSON nativo | Exportación multiformato independiente del dominio (`reporting.py`). |
| **Pruebas** | pytest y Vitest | Pruebas unitarias y de integración del backend, y pruebas de la interfaz web. |

## 2. Arquitectura en Capas y Separación de Responsabilidades

El sistema se divide en cuatro capas principales con fronteras claras, evitando que la lógica de negocio se mezcle con el manejo de HTTP o la interfaz de usuario. La Figura [1](#figura-1) muestra las capas y los componentes reutilizables que las apoyan.

<a id="figura-1"></a>

<p align="center">
  <img src="img/fig-01-capas.png" alt="Arquitectura en capas del ERP y componentes reutilizables" width="760"><br>
  <em><strong>Figura 1.</strong> Arquitectura en capas del ERP y componentes reutilizables.</em>
</p>

### 2.1 Responsabilidades por Capa

- **Presentación (React + TypeScript):** Renderiza las pantallas de los 8 módulos, gestiona el estado de la sesión del usuario, aplica validaciones básicas de formulario y consume la API REST enviando el token JWT en cada solicitud.
- **API REST (FastAPI):** Recibe peticiones HTTP, valida estructura y tipos de entrada/salida con Pydantic (`schemas.py`), verifica el rol del usuario (`require_roles`) y delega la operación a la capa de negocio. Para los catálogos, los registros sin reglas complejas y las consultas estándar, reutiliza `crud_router`.
- **Lógica de Negocio (`reglas.py` y `service.py`):**
  - **`reglas.py`** concentra **funciones puras** (sin acceso a base de datos) para cálculos deterministas y validaciones de dominio, por ejemplo: pólizas de venta (`asiento_venta`), pólizas de devolución (`asiento_devolucion_compra`), validación de cambios a usuarios (`validar_cambio`) y cálculos de nómina y vacaciones. En Inventario, estas funciones están en `analisis.py`.
  - **`service.py`** orquesta las transacciones con la base de datos, aplica bloqueos (FOR UPDATE o `pg_advisory_xact_lock`), invoca a `reglas.py`, actualiza tablas operativas y publica eventos en el bus interno.
- **Persistencia (PostgreSQL / Supabase):** Garantiza la integridad referencial y las restricciones de negocio mediante claves foráneas, UNIQUE y CHECK (por ejemplo, `reservado <= cantidad` o `precio >= 0`). Expone vistas de consulta con saldos precalculados (`v_factura`, `v_cuenta_pagar`, `v_stock_bajo` y `v_nomina`) y protege el acceso directo mediante RLS.

### 2.2 Coordinación entre Módulos y Base de Datos

Para evitar dependencias circulares entre módulos, la comunicación sigue tres mecanismos concretos:

1. **Bus de eventos interno (`events.py`):** Compras, Inventario, Ventas y RRHH **publican** hechos de negocio (como `venta.despachada` o `nomina.generada`) sin importar a quien reacciona. Contabilidad se **suscribe** para generar automáticamente las pólizas y cuentas correspondientes, y Compras se suscribe a `stock.cambiado` para crear requisiciones y alertas, todo dentro de la misma transacción.
2. **Llamadas directas acotadas:** Cuando una operación necesita ejecutar un movimiento físico inmediato en inventario (al recibir una compra o despachar un envío), Compras y Ventas invocan directamente la función `registrar_movimiento` del módulo de Inventario. Reportería también llama a los servicios de otros módulos, solo para consultar.
3. **Auditoría y seguridad en BD:** Cada tabla operativa (excepto la propia auditoria) tiene asociado el *trigger* `trg_aud` que ejecuta `fn_auditar()` ante INSERT, UPDATE o DELETE, dejando un rastro automático de los cambios independientemente del endpoint que los origine.

## 3. Modelo de 4 + 1 Vistas Arquitectónicas

### 3.1 Vista Lógica

La Vista Lógica organiza el dominio del ERP en 8 paquetes funcionales (maestra, compras, inventario, ventas, contabilidad, rrhh, reportes y seguridad) apoyados en una capa de componentes transversales (components) y un núcleo compartido (core).

- **Acoplamiento controlado:** Los módulos operativos (compras, ventas, rrhh) no importan ni conocen directamente a contabilidad. La integración financiera se realiza publicando hechos en el bus interno (`events.py`), donde `contabilidad/suscriptores.py` actúa como observador.
- **Invariantes del dominio:** Las reglas críticas viven tanto en funciones puras (`reglas.py`) como en restricciones de base de datos (CHECK, UNIQUE y FK), por ejemplo: `reservado <= cantidad` en stock, `precio >= 0` en catálogos, y el cuadre de partida doble en pólizas contables.
- **Consultas desacopladas:** Vistas SQL como `v_factura` y `v_cuenta_pagar` exponen saldos e indicadores calculados (pagada, vencida) sin duplicar lógica en cada endpoint.

Las Figuras [2](#figura-2) y [3](#figura-3) presentan los paquetes del sistema y las dependencias entre módulos. La Figura [4](#figura-4) resume las 42 clases del dominio y las Figuras [5](#figura-5) a [11](#figura-11) detallan sus atributos y relaciones por módulo.

<a id="figura-2"></a>

<p align="center">
  <img src="img/fig-02-paquetes.png" alt="Organización del ERP en paquetes" width="760"><br>
  <em><strong>Figura 2.</strong> Organización del ERP en paquetes.</em>
</p>

<a id="figura-3"></a>

<p align="center">
  <img src="img/fig-03-dependencias-modulos.png" alt="Dependencias entre los módulos del backend" width="760"><br>
  <em><strong>Figura 3.</strong> Dependencias entre los módulos del backend.</em>
</p>

<a id="figura-4"></a>

<p align="center">
  <img src="img/fig-04-clases-general.png" alt="Mapa general de clases del dominio" width="760"><br>
  <em><strong>Figura 4.</strong> Mapa general de clases del dominio.</em>
</p>

<a id="figura-5"></a>

<p align="center">
  <img src="img/fig-05-clases-maestra.png" alt="Clases del módulo de Gestión Maestra" width="760"><br>
  <em><strong>Figura 5.</strong> Clases del módulo de Gestión Maestra.</em>
</p>

<a id="figura-6"></a>

<p align="center">
  <img src="img/fig-06-clases-compras.png" alt="Clases del módulo de Compras" width="760"><br>
  <em><strong>Figura 6.</strong> Clases del módulo de Compras.</em>
</p>

<a id="figura-7"></a>

<p align="center">
  <img src="img/fig-07-clases-inventario.png" alt="Clases del módulo de Inventario" width="760"><br>
  <em><strong>Figura 7.</strong> Clases del módulo de Inventario.</em>
</p>

<a id="figura-8"></a>

<p align="center">
  <img src="img/fig-08-clases-ventas.png" alt="Clases del módulo de Ventas" width="760"><br>
  <em><strong>Figura 8.</strong> Clases del módulo de Ventas.</em>
</p>

<a id="figura-9"></a>

<p align="center">
  <img src="img/fig-09-clases-contabilidad.png" alt="Clases del módulo de Contabilidad" width="760"><br>
  <em><strong>Figura 9.</strong> Clases del módulo de Contabilidad.</em>
</p>

<a id="figura-10"></a>

<p align="center">
  <img src="img/fig-10-clases-rrhh.png" alt="Clases del módulo de Recursos Humanos" width="760"><br>
  <em><strong>Figura 10.</strong> Clases del módulo de Recursos Humanos.</em>
</p>

<a id="figura-11"></a>

<p align="center">
  <img src="img/fig-11-clases-seguridad.png" alt="Clases del módulo de Seguridad" width="760"><br>
  <em><strong>Figura 11.</strong> Clases del módulo de Seguridad.</em>
</p>

### 3.2 Vista de Procesos

La Vista de Procesos muestra cómo colaboran los componentes durante la ejecución. Cada petición se procesa en una sola transacción: si ocurre un error en cualquier paso, incluida la reacción de un suscriptor, no se guarda ningún cambio.

- **Sincronización:** El bus de eventos es síncrono. Quien publica espera a que terminen los suscriptores antes de confirmar la transacción.
- **Concurrencia:** Las operaciones que modifican un documento bloquean primero su registro (FOR UPDATE). La nómina usa un bloqueo por periodo (`pg_advisory_xact_lock`) para impedir dos generaciones simultáneas.
- **Conexiones:** Cada petición toma una conexión del pool, que hoy admite un máximo de 5, y la devuelve al terminar.

La Tabla 2 resume los eventos del sistema y las Figuras [12](#figura-12) a [18](#figura-18) detallan los flujos principales. Dentro de ellos, la referencia “D-Secuencia-0” corresponde a la Figura [12](#figura-12).

**Tabla 2.** Eventos internos del sistema.

| Evento | Publica | Reacciona | Efecto |
|---|---|---|---|
| **`stock.cambiado`** | Inventario y Ventas | Compras | Crea la requisición y la alerta si el disponible baja del punto de reorden; cierra la alerta si se recupera. |
| **`recepcion.registrada`** | Compras | Contabilidad | Registra la póliza de compra y la cuenta por pagar. |
| **`devolucion.registrada`** | Compras | Contabilidad | Registra la póliza inversa y reduce la cuenta por pagar. |
| **`venta.facturada`** | Ventas | Contabilidad | Registra la póliza de venta con IVA. |
| **`venta.despachada`** | Ventas | Contabilidad | Registra el costo de ventas. |
| **`pago.registrado`** | Ventas | Contabilidad | Registra el cobro de la factura. |
| **`nomina.generada`** | RRHH | Contabilidad | Registra la póliza de nómina del mes. |

<a id="figura-12"></a>

<p align="center">
  <img src="img/fig-12-secuencia-inicio-sesion.png" alt="Secuencia de inicio de sesión y validación del token" width="760"><br>
  <em><strong>Figura 12.</strong> Secuencia de inicio de sesión y validación del token.</em>
</p>

<a id="figura-13"></a>

<p align="center">
  <img src="img/fig-13-secuencia-compra-orden.png" alt="Secuencia de compra: de la requisición a la orden aprobada" width="760"><br>
  <em><strong>Figura 13.</strong> Secuencia de compra: de la requisición a la orden aprobada.</em>
</p>

<a id="figura-14"></a>

<p align="center">
  <img src="img/fig-14-secuencia-compra-recepcion.png" alt="Secuencia de compra: recepción de mercancía y cuenta por pagar" width="760"><br>
  <em><strong>Figura 14.</strong> Secuencia de compra: recepción de mercancía y cuenta por pagar.</em>
</p>

<a id="figura-15"></a>

<p align="center">
  <img src="img/fig-15-secuencia-venta-orden.png" alt="Secuencia de venta: de la cotización a la orden con stock apartado" width="760"><br>
  <em><strong>Figura 15.</strong> Secuencia de venta: de la cotización a la orden con stock apartado.</em>
</p>

<a id="figura-16"></a>

<p align="center">
  <img src="img/fig-16-secuencia-venta-factura-cobro.png" alt="Secuencia de venta: facturación y cobro" width="760"><br>
  <em><strong>Figura 16.</strong> Secuencia de venta: facturación y cobro.</em>
</p>

<a id="figura-17"></a>

<p align="center">
  <img src="img/fig-17-secuencia-venta-envio.png" alt="Secuencia de venta: preparación, despacho y entrega" width="760"><br>
  <em><strong>Figura 17.</strong> Secuencia de venta: preparación, despacho y entrega.</em>
</p>

<a id="figura-18"></a>

<p align="center">
  <img src="img/fig-18-secuencia-nomina.png" alt="Secuencia de generación de la nómina mensual" width="760"><br>
  <em><strong>Figura 18.</strong> Secuencia de generación de la nómina mensual.</em>
</p>

### 3.3 Vista de Implementación

La Vista de Implementación describe cómo se organiza el código fuente. El repositorio se divide en tres partes independientes: la interfaz web (frontend), la API (backend) y los scripts de la base de datos (database). La Tabla 3 indica el contenido de cada carpeta y la Figura [19](#figura-19) muestra los componentes y las interfaces que los conectan.

**Tabla 3.** Organización del repositorio.

| Ubicación | Contenido |
|---|---|
| **`frontend/src/pages`** | Pantallas del sistema: acceso, tablero y módulos. |
| **`frontend/src/components`** | Componentes de interfaz reutilizables: tablas, formularios y control por rol. |
| **`frontend/src/hooks`** | Carga de datos desde la API (useFetch y usePaged). |
| **`frontend/src/lib`** | Cliente de la API, sesión, permisos, formularios y formatos. |
| **`backend/app/main.py`** | Arranque de la API: une los routers y registra los suscriptores. |
| **`backend/app/core`** | Configuración, conexión, transacción, errores, folios, fechas y dinero. |
| **`backend/app/components`** | Componentes reutilizables: auth, crud, events y reporting. |
| **`backend/app/modules`** | Los ocho módulos de negocio. |
| **`backend/tests`** | Pruebas unitarias y de integración. |
| **database** | Scripts SQL de creación y datos iniciales, numerados en orden de ejecución. |

Cada módulo sigue la misma estructura: `router.py` (rutas), `schemas.py` (validación), `service.py` (transacciones) y `reglas.py` (cálculos puros). Solo se crean los archivos necesarios:

- **maestra** solo tiene `router.py` y `schemas.py`, porque sus catálogos se atienden con el CRUD genérico.
- **compras** y **contabilidad** agregan `suscriptores.py` para reaccionar a eventos.
- **inventario** usa `analisis.py` para los cálculos puros y `consultas.py` para las existencias.
- **reportes** no tiene `schemas.py`, porque solo consulta información.

<a id="figura-19"></a>

<p align="center">
  <img src="img/fig-19-componentes.png" alt="Componentes del sistema y sus interfaces" width="760"><br>
  <em><strong>Figura 19.</strong> Componentes del sistema y sus interfaces.</em>
</p>

### 3.4 Vista de Despliegue

**La implementación actual se ejecuta en local.** La aplicación web y la API corren en la computadora del equipo, mientras que la base de datos y la autenticación se encuentran en Supabase, por lo que se requiere conexión a Internet (Figura [20](#figura-20)).

La Figura [21](#figura-21) muestra cómo se desplegaría el sistema en un entorno real para las tres sedes de la empresa. **Es una propuesta y no forma parte de la implementación entregada.** La Tabla 4 compara ambos entornos.

**Tabla 4.** Comparación entre el despliegue local y el propuesto.

| Elemento | Local (implementado) | Producción (propuesta) |
|---|---|---|
| **Cliente** | Navegador en la misma computadora. | Navegador en las computadoras de las tres sedes. |
| **Aplicación web** | Servidor Vite, HTTP, puerto 5173. | Nginx entrega la versión compilada, HTTPS, puerto 443. |
| **API** | Uvicorn, HTTP, puerto 8000. | Uvicorn con varios procesos detrás de Nginx, puerto 8000 interno. |
| **Base de datos** | PostgreSQL en Supabase, puerto 5432. | PostgreSQL en Supabase con TLS, puerto 5432, y respaldo diario. |
| **Autenticación** | Supabase Auth, HTTPS, puerto 443. | Supabase Auth, HTTPS, puerto 443. |
| **Configuración** | Archivos `.env` de cada parte. | Variables de entorno del servidor. |
| **Monitoreo** | Consulta manual de `/health`. | Servicio externo que revisa `/health`. |

<a id="figura-20"></a>

<p align="center">
  <img src="img/fig-20-despliegue-local.png" alt="Despliegue local del ERP (implementación real)" width="760"><br>
  <em><strong>Figura 20.</strong> Despliegue local del ERP (implementación real).</em>
</p>

<a id="figura-21"></a>

<p align="center">
  <img src="img/fig-21-despliegue-propuesto.png" alt="Despliegue propuesto del ERP en producción (no implementado)" width="760"><br>
  <em><strong>Figura 21.</strong> Despliegue propuesto del ERP en producción (no implementado).</em>
</p>

### 3.5 Escenarios (+1)

Los escenarios unen las cuatro vistas anteriores: cada caso de uso recorre los módulos, los procesos, el código y los nodos ya descritos. El sistema tiene 26 casos de uso, de CU-00 a CU-25, con la misma numeración del SRS. La Figura [22](#figura-22) los presenta por módulo y actor, y las Figuras [23](#figura-23) a [27](#figura-27) los detallan; estas últimas son los “diagramas 1 a 5” que mencionan las notas de las figuras.

La Tabla 5 relaciona los escenarios principales con cada vista. En todos ellos, la Vista de Despliegue es la misma: navegador, API y Supabase (Figura [20](#figura-20)).

**Tabla 5.** Escenarios principales y su relación con las vistas.

| Escenario | Vista Lógica | Vista de Procesos | Vista de Implementación |
|---|---|---|---|
| **Inicio de sesión**<br>**CU-00** | Seguridad<br>Figura [11](#figura-11) | Figura [12](#figura-12) | `components/auth` |
| **Reabastecimiento**<br>**CU-03, CU-04 y CU-08** | Compras e Inventario<br>Figuras [6](#figura-6) y [7](#figura-7) | Figura [13](#figura-13) | `compras/service.py` y `compras/suscriptores.py` |
| **Recepción de mercancía**<br>**CU-05, CU-06 y CU-13** | Compras, Inventario y Contabilidad<br>Figuras [6](#figura-6), [7](#figura-7) y [9](#figura-9) | Figura [14](#figura-14) | `compras/service.py` y `contabilidad/suscriptores.py` |
| **Venta con crédito**<br>**CU-09 y CU-21** | Ventas e Inventario<br>Figuras [8](#figura-8) y [7](#figura-7) | Figura [15](#figura-15) | `ventas/service.py` y `ventas/reglas.py` |
| **Facturación y cobro**<br>**CU-10, CU-13 y CU-22** | Ventas y Contabilidad<br>Figuras [8](#figura-8) y [9](#figura-9) | Figura [16](#figura-16) | `ventas/service.py` y `contabilidad/suscriptores.py` |
| **Despacho y entrega**<br>**CU-06, CU-11 y CU-13** | Ventas, Inventario y Contabilidad<br>Figuras [8](#figura-8), [7](#figura-7) y [9](#figura-9) | Figura [17](#figura-17) | `ventas/service.py` e `inventario/service.py` |
| **Nómina mensual**<br>**CU-13 y CU-16** | RRHH y Contabilidad<br>Figuras [10](#figura-10) y [9](#figura-9) | Figura [18](#figura-18) | `rrhh/service.py` y `rrhh/reglas.py` |

<a id="figura-22"></a>

<p align="center">
  <img src="img/fig-22-casos-uso-general.png" alt="Vista general de los casos de uso del ERP" width="760"><br>
  <em><strong>Figura 22.</strong> Vista general de los casos de uso del ERP.</em>
</p>

<a id="figura-23"></a>

<p align="center">
  <img src="img/fig-23-casos-uso-seguridad-maestra.png" alt="Casos de uso de Seguridad y Gestión Maestra" width="760"><br>
  <em><strong>Figura 23.</strong> Casos de uso de Seguridad y Gestión Maestra.</em>
</p>

<a id="figura-24"></a>

<p align="center">
  <img src="img/fig-24-casos-uso-compras-inventario.png" alt="Casos de uso de Compras e Inventario" width="760"><br>
  <em><strong>Figura 24.</strong> Casos de uso de Compras e Inventario.</em>
</p>

<a id="figura-25"></a>

<p align="center">
  <img src="img/fig-25-casos-uso-ventas.png" alt="Casos de uso de Ventas" width="760"><br>
  <em><strong>Figura 25.</strong> Casos de uso de Ventas.</em>
</p>

<a id="figura-26"></a>

<p align="center">
  <img src="img/fig-26-casos-uso-contabilidad.png" alt="Casos de uso de Contabilidad" width="760"><br>
  <em><strong>Figura 26.</strong> Casos de uso de Contabilidad.</em>
</p>

<a id="figura-27"></a>

<p align="center">
  <img src="img/fig-27-casos-uso-rrhh-reporteria.png" alt="Casos de uso de Recursos Humanos y Reportería" width="760"><br>
  <em><strong>Figura 27.</strong> Casos de uso de Recursos Humanos y Reportería.</em>
</p>

## 4. Componentes Reutilizables y Contratos

El sistema implementa los siete componentes transversales solicitados en el proyecto. Todos se usan en al menos cinco de los ocho módulos, por lo que una mejora o corrección se hace en un solo lugar.

### 4.1 Catálogo de Componentes

**Tabla 6.** Catálogo de componentes reutilizables.

| Componente | Propósito | Ubicación |
|---|---|---|
| **C-01 Autenticación** | Inicia sesión, valida el token y verifica el rol del usuario. | `backend/app/components/auth` |
| **C-02 Búsqueda avanzada** | Busca por texto, filtra, ordena y pagina los listados. | `backend/app/components/crud/queries.py` |
| **C-03 Reportería** | Entrega un mismo reporte en JSON, CSV o PDF. | `backend/app/components/reporting.py` |
| **C-04 Auditoría** | Registra quién cambió cada dato y sus valores anterior y nuevo. | *Triggers* `trg_aud`, `core/deps.py` y módulo seguridad |
| **C-05 Notificaciones / Eventos** | Avisa a otros módulos cuando ocurre un hecho de negocio. | `backend/app/components/events.py` |
| **C-06 Validación** | Revisa los datos de entrada y unifica los mensajes de error. | `core/schemas.py`, `core/errors.py` y, en cada módulo, `schemas.py` y `reglas.py` |
| **C-07 CRUD genérico** | Genera las rutas para listar, ver, crear, editar y eliminar. | `backend/app/components/crud` |

**C-04 y C-06 no tienen carpeta propia.** La auditoría se resuelve en la base de datos para que ningún cambio quede sin registrar, y la validación se reparte entre el núcleo y los esquemas de cada módulo.

### 4.2 Contratos de los Componentes

**Tabla 7.** Interfaces, entradas, salidas y reglas de uso.

| ID | Interfaz | Entradas | Salidas | Reglas de uso |
|---|---|---|---|---|
| **C-01** | `AuthPort`: `login()`, `crear_usuario()` y `eliminar_usuario()`<br>`current_user()`<br>`require_roles()` | Correo y contraseña, o token JWT; roles permitidos. | Token de sesión o usuario con sus roles. Error 401 o 403. | Toda ruta privada declara su acceso. El administrador siempre pasa. |
| **C-02** | `condiciones()`<br>`orden()`<br>`seleccionar_pagina()` | Parámetros q, sort, limit, offset y filtros. | SQL con parámetros. Error 422 si se pide una columna no permitida. | Solo usa las columnas declaradas en Resource. Los valores nunca se unen al texto SQL. |
| **C-03** | Columna<br>`responder()` | Formato, título, columnas y filas. | Archivo CSV o PDF, o respuesta JSON. | El módulo calcula los datos; el componente solo les da formato. |
| **C-04** | `fn_auditar()`<br>`GET /auditoria` | Cambio en una tabla y usuario de la sesión (app.`usuario_id`). | Registro en la tabla auditoria. | Es automática. Solo la consultan gerente, contador y administrador. |
| **C-05** | `suscribir()`<br>`publicar()` | Nombre del evento, conexión y datos. | Ejecución de los suscriptores, sin valor de retorno. | Se ejecuta en la misma transacción. No envía correos ni SMS. |
| **C-06** | Entrada, Salida, `parcial()`, Dinero y Texto<br>`ErrorDeNegocio` | Datos de la petición o error de la base. | Datos validados o error con mensaje claro (404, 409 o 422). | Los esquemas de entrada heredan de Entrada, que rechaza campos desconocidos. |
| **C-07** | Resource<br>`crud_router()`<br>`CrudRepository` | Tabla, columnas permitidas, roles y esquemas. | Rutas REST con respuesta paginada (items, total, limit y offset). | Se limita a catálogos, registros sin reglas complejas y consultas. |

### 4.3 Matriz de Uso por Módulo

La Tabla 8 muestra el alcance de cada componente. **D:** uso directo en el código del módulo. **I:** uso indirecto, a través de otro componente o módulo. **P:** publica eventos. **S:** se suscribe a eventos.

**Tabla 8.** Matriz de componentes reutilizables por módulo.

| Módulo | C-01 | C-02 | C-03 | C-04 | C-05 | C-06 | C-07 |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **maestra** | I | I | — | I | — | D | D |
| **compras** | D | I | — | I | P y S | D | D |
| **inventario** | D | D | I | I | P | D | D |
| **ventas** | D | I | I | I | P | D | D |
| **contabilidad** | D | I | I | I | S | D | D |
| **rrhh** | D | I | I | I | P | D | D |
| **reportes** | D | — | D | — | — | I | — |
| **seguridad** | D | D | — | D | — | D | D |
| **Módulos que lo usan** | **8 de 8** | **7 de 8** | **5 de 8** | **7 de 8** | **5 de 8** | **8 de 8** | **7 de 8** |

## 5. Decisiones Arquitectónicas

Esta sección justifica las decisiones que más influyen en la estructura del sistema. Cada una indica el problema, la solución elegida, lo que se gana y lo que se sacrifica.

### 5.1 ADR-01: Reglas de Negocio Puras, sin Base de Datos

- **Contexto:** Los cálculos de nómina, impuestos, crédito y pólizas deben ser exactos y fáciles de comprobar.
- **Decisión:** Concentrarlos en funciones puras (`reglas.py`, o `analisis.py` en Inventario). El archivo `service.py` lee los datos, llama a la regla y guarda el resultado.
- **Beneficios:** Las reglas se prueban en milisegundos y sin conexión; se pueden reutilizar y leer sin conocer el SQL.
- **Desventajas:** Hay más archivos por módulo y `service.py` debe reunir los datos antes de llamar a la regla.

### 5.2 ADR-02: CRUD Genérico Limitado a Catálogos

- **Contexto:** Varias tablas necesitan las mismas operaciones, pero documentos como una orden o una factura tienen estados y efectos en otros módulos.
- **Decisión:** Usar `crud_router` para catálogos, registros sin reglas complejas (cuentas, presupuestos y asistencia) y consultas. Las operaciones de negocio se escriben en el `service.py` de su módulo.
- **Beneficios:** Elimina código repetido y todos los listados se comportan igual. Nadie puede cambiar el estado de un documento con una edición simple.
- **Desventajas:** Existen dos formas de crear una ruta y el equipo debe saber cuál corresponde.

### 5.3 ADR-03: Bus de Eventos Síncrono en la Misma Transacción

- **Contexto:** Una venta o una compra debe reflejarse en Contabilidad sin que esos módulos dependan de ella.
- **Decisión:** Publicar eventos en memoria (`events.py`) y ejecutar a los suscriptores con la misma conexión y transacción.
- **Beneficios:** No puede existir una factura sin su póliza: se guardan ambas o ninguna. Se agregan reacciones sin modificar al módulo que publica, y no se necesita un servidor de mensajería.
- **Desventajas:** El usuario espera a que terminen todos los suscriptores, y un error en Contabilidad detiene la operación de origen. Tampoco sirve para comunicar procesos distintos; si el sistema se dividiera, haría falta una cola de mensajes.

### 5.4 ADR-04: Uso de Decimal para el Dinero

- **Contexto:** Los números de punto flotante (float) producen errores de redondeo que descuadrarían las pólizas.
- **Decisión:** Usar Decimal en Python, numeric(14,2) en PostgreSQL y una sola función de redondeo a centavos (`core/dinero.py`). En los reportes JSON, los importes viajan como texto.
- **Beneficios:** Los importes son exactos, y el debe y el haber cuadran al centavo.
- **Desventajas:** Los cálculos son un poco más lentos y la interfaz debe convertir el texto antes de mostrarlo.

### 5.5 ADR-05: Control de Acceso por Roles en la API

- **Contexto:** Siete roles comparten el sistema y cada uno debe operar solo lo que le corresponde.
- **Decisión:** Declarar los roles permitidos en cada ruta con `require_roles`. La interfaz oculta lo que el usuario no puede usar, pero la API siempre lo vuelve a comprobar.
- **Beneficios:** El permiso se lee junto a la ruta, no se puede evadir desde el navegador y se prueba con facilidad. RLS activado bloquea, además, la entrada por la API pública de Supabase.
- **Desventajas:** Cambiar los permisos de un rol exige modificar el código. Las tablas permiso y `rol_permiso` quedan preparadas para administrarlos desde el sistema en una versión futura.

## 6. Trazabilidad Arquitectura–Requisitos–Código

Las siguientes tablas vinculan cada requisito del SRS con su caso de uso, las figuras de este documento que lo representan y su ubicación en el código o en la base de datos. Las rutas de la API se escriben sin el prefijo `/api/v1`; `/auth/login` no lo lleva.

### 6.1 Requisitos Funcionales

**Tabla 9.** Trazabilidad de requisitos funcionales.

| Requisito | Caso de uso | Componentes | Figuras | Ubicación en el código o la base |
|---|---|---|---|---|
| **RF-GM-01** | CU-01 Gestión de catálogos | C-06, C-07 | [5](#figura-5) y [23](#figura-23) | Tablas producto, proveedor, cliente, empleado, departamento, almacen, `ruta_entrega`; CATALOGOS en `maestra/router.py` |
| **RF-GM-02** | CU-02 Consulta y filtrado | C-02, C-07 | [5](#figura-5) y [23](#figura-23) | `components/crud/router.py` y `components/crud/queries.py` |
| **RF-CO-01** | CU-03 Gestión de requisiciones | C-05, C-07 | [6](#figura-6), [13](#figura-13) y [24](#figura-24) | Tabla requisicion; `GET y POST /compras/requisiciones`, `POST /compras/requisiciones/generar-automaticas`, `POST /compras/requisiciones/{id}/cancelar` |
| **RF-CO-02** | CU-04 Emisión y aprobación de órdenes de compra | C-01, C-06 | [6](#figura-6), [13](#figura-13) y [24](#figura-24) | Tablas `orden_compra`, `detalle_oc`, `historial_precio`; `POST /compras/ordenes`, `POST /compras/ordenes/{id}/aprobar` y `/cancelar` |
| **RF-CO-03** | CU-05 Recepción y devoluciones | C-05 | [6](#figura-6), [14](#figura-14) y [24](#figura-24) | Tablas recepcion, `detalle_recepcion`, `devolucion_compra`; `POST /compras/ordenes/{id}/recepciones`, `POST /compras/devoluciones` |
| **RF-CO-04** | CU-19 Desempeño de proveedores | C-01, C-07 | [6](#figura-6) y [24](#figura-24) | `GET /compras/proveedores/{id}/desempeno`, `GET /compras/historial-precios` |
| **RF-IN-01** | CU-06 Movimientos de stock | C-05, C-06 | [7](#figura-7), [14](#figura-14), [17](#figura-17) y [24](#figura-24) | Tablas stock, movimiento; `POST /inventario/movimientos`, `GET /inventario/existencias`, `registrar_movimiento()` |
| **RF-IN-02** | CU-07 Conteos cíclicos | C-06 | [7](#figura-7) y [24](#figura-24) | Tablas conteo, `detalle_conteo` (columna generada diferencia); `POST /inventario/conteos`, `POST /inventario/conteos/{id}/aplicar` |
| **RF-IN-03** | CU-08 Alertas de stock | C-05 | [7](#figura-7), [13](#figura-13) y [24](#figura-24) | Tabla alerta; `reabastecer_si_bajo()` en `compras/suscriptores.py`; `POST /inventario/alertas/{id}/atender` |
| **RF-IN-04** | CU-20 Análisis ABC y rotación | C-01 | [7](#figura-7) y [24](#figura-24) | `analisis_abc_rotacion()`, `GET /inventario/analisis` |
| **RF-VE-01** | CU-09 Cotización y orden de venta | C-05, C-06 | [8](#figura-8), [15](#figura-15) y [25](#figura-25) | `POST /ventas/cotizaciones`, `POST /ventas/cotizaciones/{id}/convertir`, `POST /ventas/ordenes`, `POST /ventas/ordenes/{id}/cancelar` |
| **RF-VE-02** | CU-10 Facturación y cuentas por cobrar | C-05 | [8](#figura-8), [16](#figura-16) y [25](#figura-25) | `POST /ventas/ordenes/{id}/facturar`, `GET /ventas/cuentas-por-cobrar`, vista `v_factura` |
| **RF-VE-03** | CU-11 Despacho, envío y entrega | C-05 | [8](#figura-8), [17](#figura-17) y [25](#figura-25) | `POST /ventas/ordenes/{id}/envio`, `POST /ventas/envios/{id}/despachar` y `/entregar`; publica `venta.despachada` |
| **RF-VE-04** | CU-21 Gestión de crédito | C-06 | [8](#figura-8), [15](#figura-15) y [25](#figura-25) | `credito_cliente()`, `supera_credito()`, `GET /ventas/clientes/{id}/credito` |
| **RF-VE-05** | CU-22 Cobro de facturas | C-05 | [8](#figura-8), [16](#figura-16) y [25](#figura-25) | Tabla pago; `POST /ventas/facturas/{id}/pagos` (publica `pago.registrado`) |
| **RF-CT-01** | CU-12 Plan de cuentas, periodos y presupuestos | C-07 | [9](#figura-9) y [26](#figura-26) | `GET/POST /contabilidad/cuentas` y `/presupuestos`; `GET /contabilidad/periodos`, `POST /contabilidad/periodos/{id}/cerrar` |
| **RF-CT-02** | CU-13 Asientos automáticos y mayor | C-05 | [9](#figura-9), [14](#figura-14), [16](#figura-16), [17](#figura-17), [18](#figura-18) y [26](#figura-26) | `contabilidad/suscriptores.py`, `registrar_asiento()`, `mayor()`; `GET /contabilidad/asientos`, `GET /contabilidad/mayor` |
| **RF-CT-03** | CU-14 Cuentas por pagar y estados financieros | C-01, C-06 | [9](#figura-9), [14](#figura-14) y [26](#figura-26) | `v_cuenta_pagar`, `POST /contabilidad/cuentas-por-pagar/{id}/pagos`, `GET /contabilidad/estados-financieros` |
| **RF-CT-04** | CU-23 Balanza y asientos manuales | C-06 | [9](#figura-9) y [26](#figura-26) | `GET /contabilidad/balanza`, `POST /contabilidad/asientos`, trigger `fn_cuadre()` |
| **RF-RR-01** | CU-15 Vacaciones y asistencia | C-06, C-07 | [10](#figura-10) y [27](#figura-27) | `/rrhh/asistencia`, `GET /rrhh/asistencia-resumen`, `POST /rrhh/vacaciones`, `POST /rrhh/vacaciones/{id}/aprobar`, `GET /rrhh/empleados/{id}/vacaciones` |
| **RF-RR-02** | CU-16 Nómina mensual | C-05 | [10](#figura-10), [18](#figura-18) y [27](#figura-27) | `GET /rrhh/nomina-calculo`, `POST /rrhh/nomina`, `generar_nomina()` (publica `nomina.generada`) |
| **RF-RE-01** | CU-24 Exportación de reportes | C-03 | [3](#figura-3) y [27](#figura-27) | `app/components/reporting.py` (Columna, `responder()`); `GET /reportes/rotacion`, `/rentabilidad`, `/cuentas-por-cobrar`, `/balanza` y `/nomina` |
| **RF-RE-02** | CU-24 Exportación de reportes | C-03 | [3](#figura-3) y [27](#figura-27) | `margen_pct()` en `reportes/reglas.py` (devuelve null si los ingresos son menores o iguales a cero) |
| **RF-RE-03** | CU-25 Tablero de indicadores | C-01 | [3](#figura-3) y [27](#figura-27) | `tablero()` en `reportes/service.py`, `GET /reportes/tablero` |
| **RF-SE-01** | CU-17 Administración de usuarios y roles | C-01 | [11](#figura-11) y [23](#figura-23) | `GET, POST y PATCH /usuarios`, `GET /usuarios/roles`, `validar_cambio()`, `require_roles()` |
| **RF-SE-02** | CU-18 Consulta de auditoría | C-04, C-07 | [11](#figura-11) y [23](#figura-23) | Trigger `fn_auditar()` sobre todas las tablas excepto auditoria; `GET /auditoria` |
| **RF-SE-03** | CU-00 Inicio de sesión | C-01 | [11](#figura-11), [12](#figura-12) y [23](#figura-23) | `POST /auth/login`, `GET /me`, `current_user()` |

### 6.2 Requisitos No Funcionales

**Tabla 10.** Trazabilidad de requisitos no funcionales.

| Requisito | Categoría | Vista | Figuras | Ubicación en el código o la base |
|---|---|---|---|---|
| **RNF-01** | Disponibilidad (99.5%) | Despliegue | [20](#figura-20) y [21](#figura-21) | `GET /health` en `main.py` |
| **RNF-02** | Rendimiento (&lt;2 s / &lt;5 s) | Lógica e Implementación | [1](#figura-1) y [19](#figura-19) | `components/crud/queries.py` (paginación), vistas SQL y `components/reporting.py` |
| **RNF-03** | Escalabilidad (200 usuarios) | Despliegue | [21](#figura-21) | `core/db.py` (pool, máximo 5 conexiones por proceso). Prueba de carga pendiente |
| **RNF-04** | Seguridad (JWT + RBAC + RLS) | Procesos | [12](#figura-12) | `components/auth`, `require_roles()` y RLS en `database/01_schema.sql` |
| **RNF-05** | Auditoría e integridad | Lógica | [11](#figura-11) | `fn_auditar()` y restricciones en `database/01_schema.sql`; `core/dinero.py` |
| **RNF-06** | Mantenibilidad y reutilización | Implementación | [2](#figura-2) y [19](#figura-19) | Estructura de carpetas, `/docs` y `backend/tests` |
