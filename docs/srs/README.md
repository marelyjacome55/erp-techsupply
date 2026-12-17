# Especificación de Requisitos de Software (SRS)

**ERP TechSupply Solutions**

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

> Versión en Word: [TS-SRS.docx](TS-SRS.docx) · Documento relacionado: [Arquitectura de Software (SAD)](../sad/README.md)

## 1. Propósito, Alcance y Contexto del Negocio

### 1.1 Propósito y Alcance

Este documento define los requisitos funcionales y no funcionales del **Sistema ERP de TechSupply Solutions**. Sirve como referencia única para el equipo de desarrollo, validación de pruebas y elaboración del Documento de Arquitectura de Software (SAD).

El alcance cubre la operación centralizada de la distribuidora en **ocho módulos**: Gestión Maestra, Compras, Inventario, Ventas, Contabilidad, Recursos Humanos (RRHH), Reportería y Seguridad. Las funciones del planteamiento original que no se incluyen en esta versión se declaran en la sección 5.4.

### 1.2 Contexto Organizacional

TechSupply Solutions es una empresa mediana dedicada a la distribución de componentes electrónicos y suministros de TI en Latinoamérica. Con más de 80 colaboradores repartidos en tres sedes (oficina administrativa central, almacén logístico y oficina comercial), la operación actual depende de hojas de cálculo, registros en papel y un software contable heredado. Esto genera duplicidad de datos, errores de captura, desajustes entre almacén y ventas, y retrasos en los reportes financieros. El ERP sustituye esa fragmentación por una plataforma web única con base de datos relacional normalizada y trazabilidad en tiempo real.

### 1.3 Actores y Roles del Sistema

Los roles definidos en la base de datos (`rol`) y en el control de acceso (RBAC) del backend son:

| Rol / Actor | Descripción y alcance principal |
|---|---|
| **Administrador** (`admin`) | Control total del sistema: gestiona usuarios y roles, consulta la bitácora de auditoría y puede ejecutar las operaciones de cualquier módulo. |
| **Gerente** (`gerente`) | Consulta el tablero, reportes de rentabilidad, estados financieros y auditoría; aprueba órdenes de compra y solicitudes de vacaciones, y administra presupuestos. |
| **Comprador** (`comprador`) | Gestiona proveedores, productos y requisiciones, emite y cancela órdenes de compra, registra recepciones y devoluciones a proveedores. |
| **Almacenista** (`almacenista`) | Registra movimientos de inventario, conteos cíclicos y ajustes, recibe mercancía de compras, registra devoluciones y prepara, despacha y entrega pedidos. |
| **Vendedor** (`vendedor`) | Gestiona clientes y rutas, elabora cotizaciones, crea y cancela órdenes de venta, factura, registra cobros y da seguimiento a los envíos. |
| **Contador** (`contador`) | Administra el plan de cuentas, cierra periodos, registra asientos manuales, consulta mayor, balanza, estados financieros y auditoría, factura, registra cobros y paga a proveedores. |
| **Recursos Humanos** (`rrhh`) | Administra empleados y departamentos, registra asistencia, gestiona solicitudes de vacaciones y genera la nómina mensual. |
| **Servicio de Identidad (Externo)** | Proveedor externo encargado de la autenticación y emisión de tokens JWT (Supabase Auth). |

### 1.4 Glosario de Términos

- **SKU (Stock Keeping Unit):** Código único que identifica cada producto dentro del catálogo maestro.
- **Punto de reorden:** Nivel mínimo de existencias configurado por producto; cuando el stock disponible queda por debajo de ese valor se generan una alerta y una requisición.
- **Stock reservado:** Unidades comprometidas por órdenes de venta confirmadas que aún no salen físicamente del almacén; no pueden venderse de nuevo.
- **Clasificación ABC:** Segmentación de los productos según su valor de consumo, es decir, unidades que salieron por su costo (A: mayor impacto, B: intermedio, C: menor impacto).
- **Partida doble (Cuadre contable):** Regla que exige que la suma de cargos (*Debe*) sea igual a la suma de abonos (*Haber*) en todo asiento contable antes de confirmar la transacción.
- **Periodo contable cerrado:** Mes fiscal bloqueado en el sistema que impide registrar o modificar asientos contables dentro de su rango de fechas.
- **Antigüedad de saldo:** Clasificación de las facturas pendientes de cobro según los días transcurridos desde su emisión: 0-30, 31-60, 61-90 y más de 90.

## 2. Levantamiento de Información

### 2.1 Resumen de Entrevistas Simuladas por área

| Área / Rol | Preguntas clave aplicadas | Problemas detectados (Pain points) | Necesidades prioritarias |
|---|---|---|---|
| **Compras** (comprador) | ¿Cómo detectan qué hay que comprar? ¿Cómo dan seguimiento a las entregas? | Requisiciones por correo o papel; órdenes hechas en Word; seguimiento manual por teléfono sin histórico de precios. | Requisiciones automáticas por stock bajo, órdenes vinculadas a proveedores y recepción validada contra la orden. |
| **Almacén / Inventario** (almacenista) | ¿Cómo controlan entradas, salidas y mermas? ¿Qué tan confiables son sus conteos? | Papeletas manuales, distintos códigos para el mismo artículo y desajustes frecuentes entre el físico y lo registrado. | Código único (SKU), movimientos inmutables en tiempo real, conteos cíclicos y alertas de stock bajo u obsoleto. |
| **Ventas** (vendedor) | ¿Cómo verifican si hay producto antes de vender? ¿Cómo manejan el crédito? | Verificación telefónica de existencias (con errores frecuentes) y cobranza sin visibilidad del saldo real del cliente. | Apartado automático de stock al confirmar pedidos, validación de crédito, facturación con IVA (16%) y seguimiento de envíos. |
| **Contabilidad** (contador) | ¿Cuánto tardan en conciliar y sacar reportes? ¿Cómo controlan el presupuesto? | Contabilidad desacoplada de la operación, conciliaciones manuales y estados financieros atrasados. | Asientos automáticos de partida doble por cada operación, bloqueo de periodos cerrados, balanza en tiempo real y control de cuentas por pagar. |
| **RRHH** (rrhh) | ¿Cómo calculan la nómina, las faltas y las comisiones de vendedores? | Captura dispersa de incidencias y cálculo manual de comisiones y retenciones. | Registro centralizado de asistencia y vacaciones, vista previa de nómina mensual y póliza contable automática al generarla. |
| **Gerencia** (gerente) | ¿Qué información requieren para tomar decisiones semanales? | No existen reportes consolidados en tiempo real ni visibilidad de rentabilidad o margen operativo. | Dashboards actualizados, reportes exportables (PDF/CSV) y consulta directa de estados financieros y cuentas críticas. |

### 2.2 Comparativa de Procesos

| Proceso | Estado Actual (AS-IS) | Flujo Deseado en el ERP (TO-BE) |
|---|---|---|
| **Compras** | Solicitudes por correo/papel, búsqueda manual de proveedores, órdenes en Word y recepción sin control estricto. | Requisición automática ante stock bajo, emisión de OC con folio único, validación de cantidad/estado en recepción, devoluciones e integración automática a cuentas por pagar. |
| **Inventario** | Conteos irregulares, múltiples codificaciones y sin registro de quién ni cuándo modificó una existencia. | Catálogo único (SKU/código de barras), movimientos inmutables que actualizan el stock automáticamente, conteos cíclicos con cálculo de diferencias y alertas automáticas. |
| **Ventas** | Pedidos por teléfono, validación manual de disponibilidad y facturación en un sistema aparte. | Cotización convertible a orden de venta (con apartado automático de stock), facturación integrada con IVA (16%), seguimiento de envíos y control de saldo de clientes. |
| **Contabilidad** | Registro manual posterior, conciliaciones lentas y reportes quincenales. | Pólizas automáticas generadas por eventos (compras, ventas, pagos y nómina), validación de cuadre (*Debe = Haber*), bloqueo de periodos cerrados y estados financieros al momento. |
| **RRHH** | Control manual de faltas y vacaciones; nómina desconectada de comisiones y contabilidad. | Asistencia sin fechas futuras, control de saldo de vacaciones, cálculo de nómina con comisiones y descuentos por faltas, y generación de su póliza contable en un solo paso. |

## 3. Requisitos Funcionales (RF)

A continuación se especifican los requisitos funcionales del sistema, agrupados en los ocho módulos implementados. Cada requisito incluye su descripción verificable, las reglas clave observadas en la implementación y su criterio de aceptación.

### 3.1 Módulo de Gestión Maestra (RF-GM)

- **RF-GM-01 (Administración de Catálogos Maestros):** El sistema debe permitir registrar, consultar, actualizar y dar de baja productos, proveedores, clientes, empleados, departamentos, almacenes y rutas de entrega en una base de datos centralizada.
  - **Reglas clave:**
    - Cada producto requiere un sku único, opcionalmente un `codigo_barras` único, categoria, linea, `precio >= 0`, `costo >= 0` y `punto_reorden >= 0`.
    - Cada proveedor debe tener un nombre único y permite registrar una evaluación entre 1 y 5.
    - Cada cliente permite definir `limite_credito >= 0`, `zona_entrega` y `ruta_id`.
    - Cada almacén requiere un codigo único y `capacidad > 0` si se especifica.
    - Cada empleado pertenece a un departamento y registra puesto, `salario >= 0` y fecha de contrato. Solo rrhh, gerente y contador pueden consultar empleados, porque incluyen salarios.
    - Productos, proveedores, clientes y empleados se desactivan (baja lógica). Almacenes, rutas de entrega y departamentos se eliminan solo si ningún otro registro los usa.
  - **Criterio de aceptación:** Al crear un registro con datos válidos en cualquiera de los catálogos, el sistema devuelve el objeto con un identificador UUID único; si se intenta duplicar un sku, `codigo_barras`, nombre de proveedor o código de almacén, o ingresar valores negativos en precios/costos/límites, el sistema rechaza la operación.

- **RF-GM-02 (Búsqueda, Filtrado y Ordenamiento):** El sistema debe permitir buscar por texto, filtrar por campos clave, ordenar y paginar los listados de cualquier catálogo maestro.
  - **Reglas clave:** La consulta se ejecuta mediante el componente reutilizable de CRUD genérico (`crud_router`), respetando los límites de paginación (limit y offset).
  - **Criterio de aceptación:** El usuario puede consultar cualquier catálogo aplicando filtros o búsqueda textual y obtener una respuesta paginada con items, total, limit y offset.

### 3.2 Módulo de Compras (RF-CO)

- **RF-CO-01 (Requisiciones de Compra):** El sistema debe permitir crear requisiciones de forma manual, consultarlas, filtrarlas y cancelar las pendientes, así como generarlas automáticamente cuando el stock disponible quede por debajo del punto de reorden.
  - **Reglas clave:** Los estados permitidos son pendiente, ordenada y cancelada. La `cantidad_sugerida` debe ser mayor a 0 y cada producto puede tener una sola requisición pendiente a la vez. El comprador las crea y cancela; el comprador o el almacenista pueden generar las automáticas.
  - **Criterio de aceptación:** Una requisición creada mantiene estado pendiente y puede cancelarse si aún no ha sido ordenada; no se permite cancelar una requisición en estado ordenada.

- **RF-CO-02 (Órdenes de Compra y Aprobación):** El sistema debe permitir emitir órdenes de compra vinculadas a un proveedor (y opcionalmente a una requisición) con una o más líneas de producto, aprobarlas y cancelarlas.
  - **Reglas clave:** Cada orden se identifica por un folio único, no permite repetir el mismo producto y sus estados válidos son emitida, aprobada, parcial, recibida y cancelada. Si una línea no especifica precio, se toma el último precio registrado en `historial_precio` del proveedor o, en su defecto, el costo base del producto. El comprador emite la orden y el gerente la aprueba; solo se cancela si no tiene recepciones.
  - **Criterio de aceptación:** Al emitir una orden válida, el sistema la guarda con estado emitida, devuelve el detalle con subtotales por línea y cantidades pendientes, y registra el precio en el historial si cambió. Un usuario sin rol gerente no puede aprobarla (error 403).

- **RF-CO-03 (Recepción de Bienes y Devoluciones):** El sistema debe permitir registrar recepciones físicas (conformes o con diferencias) contra una orden de compra aprobada o parcial, en un almacén específico, así como registrar devoluciones de mercancía al proveedor.
  - **Reglas clave:** Cada línea de recepción indica `cantidad_recibida > 0`, sin exceder lo pendiente, y `estado_item` (bueno, danado o `precio_distinto`). La mercancía dañada no entra al inventario y queda registrada como devolución. Al registrar una devolución posterior se exige `cantidad > 0` y un motivo.
  - **Criterio de aceptación:** Al confirmar una recepción con mercancía aceptada, se actualiza el estado de la orden (parcial o recibida), aumenta el stock y se genera la cuenta por pagar en Contabilidad. Una devolución posterior descuenta el stock, genera la póliza inversa y reduce la cuenta por pagar.

- **RF-CO-04 (Desempeño de Proveedores):** El sistema debe mostrar el cumplimiento y la calidad de cada proveedor a partir de sus órdenes y recepciones, y conservar su historial de precios.
  - **Reglas clave:** El cumplimiento es el porcentaje de unidades aceptadas sobre las pedidas, y el rechazo, el de unidades dañadas sobre las recibidas. No se consideran las órdenes canceladas.
  - **Criterio de aceptación:** Al consultar un proveedor se obtienen sus órdenes, unidades pedidas, aceptadas y rechazadas, y ambos porcentajes; si no tiene órdenes, los porcentajes se devuelven vacíos (null).

### 3.3 Módulo de Inventario (RF-IN)

- **RF-IN-01 (Control de Stock y Movimientos):** El sistema debe mantener el registro de existencias por producto y almacén, y registrar cada entrada, salida, `ajuste_entrada` y `ajuste_salida` en una bitácora de movimientos con fecha y referencia.
  - **Reglas clave:** La combinación (`producto_id`, `almacen_id`) es única. El stock no puede ser negativo (`cantidad >= 0`) y el stock apartado nunca puede superar la existencia física (`reservado <= cantidad`). Los movimientos no se editan ni se borran, y los ajustes exigen un motivo.
  - **Criterio de aceptación:** Cada operación que afecte inventario genera un registro en movimiento con `cantidad > 0` y actualiza de forma consistente la tabla stock sin violar la restricción `reservado <= cantidad`.

- **RF-IN-02 (Conteos Cíclicos y Ajustes):** El sistema debe permitir registrar conteos físicos por almacén, capturando el `stock_fisico` de cada producto, y calcular automáticamente la diferencia frente al `stock_teorico` antes de aplicar el ajuste.
  - **Reglas clave:** Los estados permitidos para un conteo son abierto y aplicado. La columna diferencia se calcula en la base de datos como `stock_fisico` - `stock_teorico`.
  - **Criterio de aceptación:** Al registrar un conteo con sus productos, el sistema lo guarda como abierto y muestra la diferencia exacta de cada uno; al aplicarlo, el estado cambia a aplicado y se generan los ajustes de inventario correspondientes.

- **RF-IN-03 (Alertas de Stock):** El sistema debe generar automáticamente alertas de stock bajo (`stock_bajo`), listarlas con su mensaje y fecha, y permitir marcarlas como atendidas.
  - **Criterio de aceptación:** Cuando un cambio de stock deja el disponible por debajo del punto de reorden, se genera una alerta visible en el módulo de Inventario con `atendida = false`, sin duplicar la que ya esté abierta; si el stock se recupera, la alerta se cierra sola.

- **RF-IN-04 (Clasificación ABC y Rotación):** El sistema debe clasificar los productos activos en A, B o C según su valor de consumo y calcular su rotación en un periodo de días configurable.
  - **Reglas clave:** El valor de consumo es la cantidad de unidades que salieron multiplicada por su costo. El periodo va de 1 a 730 días, con 90 por defecto.
  - **Criterio de aceptación:** Al consultar el análisis se obtiene, por producto, sus salidas, existencia, rotación, porcentaje acumulado y clase; un producto sin consumo se clasifica como C.

### 3.4 Módulo de Ventas (RF-VE)

- **RF-VE-01 (Cotizaciones y Órdenes de Venta):** El sistema debe permitir crear y consultar cotizaciones, convertir una cotización abierta y vigente en orden de venta, y crear órdenes de venta directas, apartando automáticamente el inventario requerido.
  - **Reglas clave:** Los estados de una cotización son abierta, aceptada y vencida; al convertirla pasa a aceptada. Cada línea aparta el stock en el almacén con mayor disponibilidad; si no alcanza, la operación se rechaza (error 409). Una orden confirmada puede cancelarse, liberando el stock apartado.
  - **Criterio de aceptación:** Al convertir la cotización, el sistema devuelve la orden de venta con sus líneas y totales y aumenta el campo reservado en stock; al cancelar la orden, reservado regresa a su valor previo. No se puede convertir una cotización vencida o ya aceptada.

- **RF-VE-02 (Facturación y Cuentas por Cobrar):** El sistema debe permitir facturar una orden de venta aplicando el 16% de IVA, generando un único registro de factura por orden y disparando su asiento contable automático.
  - **Reglas clave:** Solo se factura una orden confirmada y cada orden tiene una sola factura (`ux_factura_orden`). La vista `v_factura` calcula en tiempo real pagado, saldo y el indicador pagada. Las cuentas por cobrar deben reportar su total y desglose por antigüedad de saldo.
  - **Criterio de aceptación:** Al facturar una orden, se genera la factura con subtotal, impuestos (16%) y total, se publica el evento contable y no se permite facturar dos veces la misma orden.

- **RF-VE-03 (Despacho, Seguimiento y Entrega de Envíos):** El sistema debe permitir generar un único envío por cada orden de venta facturada, despacharlo desde almacén y confirmar su entrega al cliente.
  - **Reglas clave:** Una orden de venta solo admite un envío (`ux_envio_orden`). Al despachar un envío en estado preparado, se libera el stock reservado, se registra el movimiento de salida con la remisión como referencia, el envío pasa a `en_camino`, la orden pasa a enviada y se publica el evento `venta.despachada` con el costo total. Al confirmar la entrega, el envío pasa a entregado y la orden a entregada.
  - **Criterio de aceptación:** No es posible despachar un envío que ya no esté en estado preparado, ni entregar uno que no esté `en_camino`. Al completarse el despacho, disminuye reservado y cantidad en stock y existe el movimiento de salida asociado a la remisión.

- **RF-VE-04 (Gestión de Crédito de Clientes):** El sistema debe validar el límite de crédito del cliente antes de crear una orden de venta y mostrar su crédito disponible.
  - **Reglas clave:** El adeudo suma el saldo de las facturas pendientes y las órdenes confirmadas sin facturar, con IVA. Si el adeudo más la nueva venta supera `limite_credito`, la orden se rechaza (error 409).
  - **Criterio de aceptación:** Una venta que rebasa el límite no crea la orden ni aparta stock; la consulta de crédito devuelve límite, adeudo total y crédito disponible.

- **RF-VE-05 (Cobro de Facturas):** El sistema debe permitir registrar pagos totales o parciales de una factura en efectivo, transferencia o tarjeta.
  - **Reglas clave:** Pueden registrar cobros los roles vendedor y contador. No se aceptan pagos a una factura liquidada ni montos mayores al saldo (error 409). Cada cobro genera su póliza contable en la misma transacción.
  - **Criterio de aceptación:** Un pago válido reduce el saldo de la factura exactamente en el monto pagado y crea el asiento de cobro.

### 3.5 Módulo de Contabilidad (RF-CT)

- **RF-CT-01 (Plan de Cuentas, Periodos y Presupuestos):** El sistema debe permitir administrar el plan de cuentas (código, nombre, tipo y naturaleza), consultar y cerrar los periodos contables, y registrar presupuestos por departamento y ejercicio.
  - **Reglas clave:** Los roles contador y gerente pueden consultar la información; solo contador edita el plan de cuentas y cierra periodos, y tanto contador como gerente pueden actualizar presupuestos. El periodo de cada mes se crea automáticamente con su primer asiento. Un periodo cerrado no admite asientos.
  - **Criterio de aceptación:** Las consultas permiten filtrar por tipo, naturaleza, cerrado, `departamento_id` y ejercicio, y un usuario sin el rol autorizado recibe error de permisos.

- **RF-CT-02 (Asientos Automáticos y Mayor General):** El sistema debe generar asientos contables de partida doble por recepciones de compra, devoluciones a proveedor, facturas de venta, costo de lo despachado, cobros a clientes, pagos a proveedor y nómina, permitiendo consultar el detalle de cada asiento y el mayor general por cuenta.
  - **Reglas clave:** Los asientos se registran dentro de la misma transacción que la operación de origen, mediante el patrón Observer; el pago a proveedor, que ocurre dentro de Contabilidad, registra el suyo directamente. Cada asiento se asocia a un periodo contable y obtiene un folio secuencial (AS). El mayor general calcula el saldo corrido según la naturaleza de la cuenta usando lo acumulado antes de la fecha desde.
  - **Criterio de aceptación:** Al confirmarse una factura de venta, una devolución a proveedor o un pago, existe el asiento correspondiente con la suma de debe igual a la de haber; si falla la póliza, se revierte toda la transacción operativa.

- **RF-CT-03 (Cuentas por Pagar y Estados Financieros):** El sistema debe registrar automáticamente cuentas por pagar al recibir mercancía, permitir abonos totales o parciales a proveedores y generar el estado de resultados y balance general para un rango de fechas.
  - **Reglas clave:** La vista `v_cuenta_pagar` calcula saldo y el indicador vencida. No se permite registrar pagos a una cuenta ya liquidada ni pagos cuyo monto supere el saldo pendiente (respondiendo con error HTTP 409). Al pagar, se registra `pago_proveedor`, se actualiza pagado y se genera el asiento contable.
  - **Criterio de aceptación:** Intentar pagar más del saldo devuelve error 409; un pago válido reduce el saldo restante exactamente en el monto pagado y crea la póliza contable correspondiente.

- **RF-CT-04 (Balanza de Comprobación y Asientos Manuales):** El sistema debe generar la balanza de comprobación por rango de fechas y permitir al contador registrar asientos manuales.
  - **Reglas clave:** Un asiento manual requiere al menos dos líneas, cuentas existentes y debe igual a haber; su fecha no puede ser futura ni pertenecer a un periodo cerrado. La balanza indica si los totales cuadran.
  - **Criterio de aceptación:** Un asiento descuadrado se rechaza sin guardarse; la balanza muestra debe, haber y saldo por cuenta, y los totales de debe y haber coinciden.

### 3.6 Módulo de Recursos Humanos (RF-RR)

- **RF-RR-01 (Asistencia y Vacaciones):** El sistema debe permitir registrar asistencias, retardos y faltas, consultar el resumen mensual, y solicitar, aprobar y cancelar vacaciones con control del saldo anual de cada empleado.
  - **Reglas clave:** No se registran asistencias con fecha futura. El rol rrhh registra la asistencia y las solicitudes; rrhh y gerente las aprueban y consultan saldos. Los días de derecho dependen de la antigüedad y solo se cuentan días de lunes a viernes. Una solicitud no puede traslaparse con otra ni exceder el saldo (error 409), y solo se cancela si no ha sido aprobada.
  - **Criterio de aceptación:** Al consultar un empleado y un año válido (2000 a 2100), el sistema devuelve sus días de derecho, aprobados, pendientes y disponibles; una solicitud que excede el saldo se rechaza.

- **RF-RR-02 (Cálculo y Generación de Nómina Mensual):** El sistema debe permitir obtener una vista previa del cálculo de nómina de un periodo (AAAA-MM) sin guardarla y generar la nómina definitiva registrando el desglose por empleado y publicando el evento hacia Contabilidad.
  - **Reglas clave:** El cálculo considera salario, comisiones de órdenes de venta en estados comisionables dentro del mes, `descuento_faltas` y retenciones. No se permite generar nómina de un mes futuro (error 422). Se aplica bloqueo transaccional (`pg_advisory_xact_lock`) para evitar generaciones simultáneas y no se duplica la nómina de un empleado en el mismo periodo (error 409). Al guardar, se publica `nomina.generada` para que Contabilidad cree la póliza.
  - **Criterio de aceptación:** La vista previa muestra `total_bruto`, `total_retenciones` y `total_neto` sin modificar la BD; al generar la nómina de un mes válido se crean los registros en nomina y se genera el asiento contable automático.

### 3.7 Módulo de Reportería (RF-RE)

- **RF-RE-01 (Exportación Multiformato):** El sistema debe permitir exportar los reportes del sistema (rotación de inventario, rentabilidad por producto, cuentas por cobrar, balanza de comprobación y nómina) en formato json, csv o pdf mediante el componente reutilizable de reportería (`reporting.py`).
  - **Reglas clave:** En JSON los importes decimales se serializan como texto para evitar pérdida de centavos; en PDF las columnas numéricas se alinean a la derecha y se entrega con Content-Type: application/pdf; en CSV se entrega con text/csv; charset=utf-8.
  - **Criterio de aceptación:** Al solicitar cualquier reporte soportado en formato json, csv o pdf, el sistema responde con el archivo o estructura válida y los datos consistentes con los cálculos de negocio.

- **RF-RE-02 (Cálculo de Margen):** El sistema debe calcular el porcentaje de margen de utilidad con un decimal de precisión; si los ingresos son menores o iguales a cero, debe devolver null (None) en lugar de producir un error de división entre cero.
  - **Criterio de aceptación:** Un reporte con ingresos 0 devuelve margen nulo sin lanzar excepciones.

- **RF-RE-03 (Tablero de Indicadores):** El sistema debe mostrar a la gerencia un tablero con los indicadores clave de la operación, calculados al momento de la consulta.
  - **Reglas clave:** Incluye ventas y facturas del mes, cuentas por cobrar y por pagar, valor del inventario, productos bajo mínimo, alertas abiertas, órdenes por estado, resultado y margen operativo del mes, y los cinco productos con más ingresos. Solo gerente, contador y admin pueden consultarlo.
  - **Criterio de aceptación:** Al abrir el tablero se muestran los indicadores actualizados; un usuario sin rol autorizado recibe error 403.

### 3.8 Módulo de Seguridad (RF-SE)

- **RF-SE-01 (Gestión de Usuarios y Roles - RBAC):** El sistema debe permitir al administrador dar de alta usuarios, listarlos, buscarlos y paginarlos con sus roles asignados, así como modificar su nombre, estado y roles.
  - **Reglas clave:** Solo el rol admin puede acceder a la administración de usuarios. El alta crea la cuenta en Supabase Auth y, si falla el registro en la base, la cuenta se elimina. Ningún usuario puede desactivar su propia cuenta (error 409) y no se permite desactivar o quitar el rol al último administrador activo (error 409). El acceso se controla por roles; las tablas permiso y `rol_permiso` quedan preparadas para una versión futura.
  - **Criterio de aceptación:** Un usuario sin rol admin no puede consultar `/usuarios`; si el único administrador activo intenta desactivarse o quitarse el rol, el sistema bloquea el cambio con un mensaje claro.

- **RF-SE-02 (Auditoría Automática de Cambios):** El sistema debe registrar automáticamente en la bitácora de auditoría toda inserción, actualización o eliminación en las tablas operativas y de negocio mediante *triggers* de PostgreSQL (`fn_auditar()`), y permitir su consulta.
  - **Criterio de aceptación:** Al crear, editar o eliminar un registro en una tabla auditada (como `cuenta_pagar` o `pago_proveedor`), se genera el registro correspondiente en auditoria con la tabla, la acción, el usuario y los valores anteriores y nuevos. Solo admin, gerente y contador pueden consultar la bitácora, y la API no ofrece ninguna operación para modificarla.

- **RF-SE-03 (Inicio de Sesión):** El sistema debe permitir a cada usuario iniciar sesión con su correo y contraseña, y verificar su identidad y sus roles en cada petición protegida.
  - **Reglas clave:** Las credenciales se validan en Supabase Auth, que emite un token JWT. El backend comprueba su firma, vigencia y audiencia, y que el usuario esté activo.
  - **Criterio de aceptación:** Con credenciales incorrectas o un token vencido la API responde 401; con un usuario inactivo o sin el rol requerido responde 403.

## 4. Requisitos No Funcionales (RNF)

Cada requisito no funcional establece una meta medible y un método de verificación concreto.

| ID | Categoría | Requisito | Meta / Métrica | Método de verificación |
|---|---|---|---|---|
| **RNF-01** | **Disponibilidad** | El sistema debe mantenerse operativo para las tres sedes de la empresa durante el horario laboral y fuera de él. | 99.5% de uptime (máximo ~3.6 horas de inactividad al mes), con un máximo de 1 hora mensual de mantenimiento. | Monitoreo continuo del endpoint `/health` y registros del proveedor de despliegue. |
| **RNF-02** | **Rendimiento** | Las operaciones de consulta en catálogos, transacciones y listados deben responder sin retrasos perceptibles, y los reportes deben generarse en un tiempo razonable. | Consultas estándar &lt; 2 segundos; generación de reportes (JSON/CSV/PDF) &lt; 5 segundos. | Pruebas de rendimiento y medición de tiempos de respuesta en API REST. |
| **RNF-03** | **Escalabilidad** | La arquitectura y el *pool* de conexiones a PostgreSQL deben soportar el crecimiento operativo sin degradar el servicio. | Meta de diseño: hasta 200 usuarios simultáneos. | Prueba de carga concurrente simulando 200 sesiones activas, ajustando el tamaño del pool de conexiones (hoy, máximo 5 por instancia). |
| **RNF-04** | **Seguridad (Autenticación y Acceso)** | Todo acceso a la API, salvo el inicio de sesión, el estado del servicio (`/health`) y la documentación (`/docs`), debe exigir un token JWT válido emitido por Supabase Auth y validar el acceso según los roles (RBAC). Las tablas en PostgreSQL deben tener Row Level Security (RLS) activado para impedir accesos por la API pública de Supabase. | 100% de endpoints privados protegidos; 0 accesos sin rol autorizado. | Pruebas de seguridad con y sin token (401/403) y revisión de que RLS esté activado en todas las tablas. |
| **RNF-05** | **Seguridad (Auditoría e Integridad)** | Las comunicaciones deben viajar cifradas (HTTPS/TLS) y los datos sensibles almacenarse de forma segura. Toda modificación en tablas operativas debe quedar registrada automáticamente mediante triggers (`fn_auditar()`), y la bitácora debe ser de solo lectura desde la aplicación. | 100% de tablas de negocio (excepto auditoria) auditadas y cifradas en tránsito y reposo. | Revisión del script DDL (`01_schema.sql`), pruebas de modificación y verificación de registros en auditoria. |
| **RNF-06** | **Mantenibilidad y Reutilización** | El código debe mantener separación clara de responsabilidades por capas (presentación, API REST, reglas puras de negocio, servicios/acceso a datos y persistencia) y apoyarse en componentes reutilizables (CRUD genérico, reportería y bus de eventos). | Documentación OpenAPI / Swagger generada automáticamente y cobertura mínima de pruebas unitarias del 70%. | Inspección de estructura modular, `/docs` y reporte de cobertura de pytest (backend: 97% con 198 pruebas, incluidas las de integración) y pruebas de frontend. |

## 5. Restricciones, Dependencias y Supuestos

### 5.1 Restricciones Técnicas y de Diseño

- **Base de datos relacional normalizada:** El esquema en PostgreSQL debe mantenerse normalizado (mínimo en 3FN), usando identificadores UUID, claves foráneas, restricciones CHECK para evitar valores inválidos (como precios negativos o `reservado > cantidad`) y transacciones atómicas.
- **Transaccionalidad por eventos:** Los manejadores suscritos al bus de eventos (C-05 Notificaciones / `events.py`) se ejecutan dentro de la misma transacción de base de datos que la operación origen; si un suscriptor (por ejemplo, Contabilidad) falla al generar su asiento, se revierte toda la operación.
- **Precisión monetaria:** Los cálculos de importes, impuestos, nómina y saldos deben realizarse usando el tipo Decimal en backend y numeric(14,2) en PostgreSQL para evitar errores de redondeo; en respuestas JSON de reportes, los decimales se serializan como texto.
- **Separación de capas y reutilización:** Los catálogos maestros y consultas estándar de solo lectura deben reutilizar el componente `crud_router` en lugar de duplicar endpoints, y las reglas de negocio puras deben mantenerse aisladas en módulos `reglas.py`.

### 5.2 Dependencias Externas

- **Supabase Auth:** La autenticación de usuarios y la emisión/validación de tokens JWT dependen de la disponibilidad del proyecto configurado en Supabase.
- **Supabase PostgreSQL:** La persistencia de datos, vistas calculadas (`v_stock_bajo`, `v_factura`, `v_cuenta_pagar` y `v_nomina`) y *triggers* de auditoría dependen del servidor PostgreSQL externo.
- **Librería ReportLab:** La exportación de reportes en formato PDF depende de esta librería en el entorno de ejecución del backend.

### 5.3 Supuestos del Negocio

- La tasa de impuesto aplicable a la facturación y devoluciones de compra es del **16% (IVA)** por defecto.
- La zona horaria operativa de la empresa para el cálculo de fechas de corte, vencimientos y periodos de nómina es America/Mexico_City (configurable por variable de entorno).
- Cada usuario del sistema tiene asignado al menos un rol válido dentro del catálogo (admin, comprador, almacenista, vendedor, contador, gerente, rrhh) y no puede haber menos de un administrador activo.
- La comisión del vendedor es del 2% sobre el subtotal de la venta, sin IVA.
- La nómina aplica una retención única del 10% como simplificación académica; no calcula las tablas reales de ISR e IMSS. Cada falta descuenta un día de sueldo (salario / 30).

### 5.4 Fuera de Alcance

Las siguientes funciones aparecen en el planteamiento del proyecto, pero no forman parte de esta versión y se consideran mejoras futuras:

- **Portal de clientes:** los pedidos los captura el vendedor; el cliente no accede al sistema.
- **Notificaciones externas:** los avisos son internos; no se envían correos ni SMS.
- **Reportes fiscales:** no se generan reportes para el SAT ni facturas electrónicas; el IVA sí se calcula y contabiliza.
- **Reportes adicionales:** no se incluyen flujo de caja, rentabilidad por cliente ni costo de personal por departamento. La rentabilidad se calcula por producto.
- **Control presupuestario:** se registran presupuestos, pero no se comparan automáticamente contra el gasto.
- **Alertas adicionales:** la base admite alertas de producto obsoleto, crédito y orden, pero solo se generan las de stock bajo.
- **Integración con transportistas y lectores:** el envío guarda el número de guía y el producto su código de barras, sin conexión automática con esos servicios o equipos.

## 6. Matriz de Trazabilidad

La siguiente matriz vincula cada requisito funcional (RF) y no funcional (RNF) con su caso de uso asociado, el módulo o componente reutilizable que lo implementa en el código/base de datos real, y el identificador del caso de prueba (CP) o evidencia de verificación correspondiente.

### 6.1 Trazabilidad de Requisitos Funcionales (RF)

| ID Requisito | Caso de Uso (CU) | Módulo / Componente | Implementación real (archivos / endpoints / BD) | Caso de Prueba (CP) |
|---|---|---|---|---|
| **RF-GM-01** | CU-01 Gestión de catálogos | Gestión Maestra / `crud_router` | Tablas producto, proveedor, cliente, empleado, departamento, almacen, `ruta_entrega`; CATALOGOS en `maestra/router.py` | CP-GM-01 (Alta, edición, baja y validación de únicos/negativos) |
| **RF-GM-02** | CU-02 Consulta y filtrado | Gestión Maestra / `crud_router` | `app/components/crud/router` (`crud_router` con searchable, filterable, sortable, paginación) | CP-GM-02 (Búsqueda textual, filtros y paginación) |
| **RF-CO-01** | CU-03 Gestión de requisiciones | Compras / `crud_router` y C-05 Eventos | Tabla requisicion; `GET y POST /compras/requisiciones`, `POST /compras/requisiciones/generar-automaticas`, `POST /compras/requisiciones/{id}/cancelar` | CP-CO-01 (Alta manual y automática, y cancelación de requisición pendiente) |
| **RF-CO-02** | CU-04 Emisión y aprobación de órdenes de compra | Compras | Tablas `orden_compra`, `detalle_oc`, `historial_precio`; `POST /compras/ordenes`, `POST /compras/ordenes/{id}/aprobar` y `/cancelar` | CP-CO-02 (Emisión con folio único, subtotales, aprobación y cancelación) |
| **RF-CO-03** | CU-05 Recepción y devoluciones | Compras / C-05 Eventos | Tablas recepcion, `detalle_recepcion`, `devolucion_compra`; `POST /compras/ordenes/{id}/recepciones`, `POST /compras/devoluciones` | CP-CO-03 (Recepción conforme/con diferencias y devolución) |
| **RF-CO-04** | CU-19 Desempeño de proveedores | Compras | `GET /compras/proveedores/{id}/desempeno`, `GET /compras/historial-precios` | CP-CO-04 (Cumplimiento y rechazo por proveedor) |
| **RF-IN-01** | CU-06 Movimientos de stock | Inventario | Tablas stock, movimiento; `POST /inventario/movimientos`, `GET /inventario/existencias`, `registrar_movimiento()` | CP-IN-01 (Entradas/salidas y restricción `reservado <= cantidad`) |
| **RF-IN-02** | CU-07 Conteos cíclicos | Inventario | Tablas conteo, `detalle_conteo` (columna generada diferencia); `POST /inventario/conteos`, `POST /inventario/conteos/{id}/aplicar` | CP-IN-02 (Cálculo de diferencia y aplicación de conteo) |
| **RF-IN-03** | CU-08 Alertas de stock | Inventario / C-05 Eventos | Tabla alerta; `reabastecer_si_bajo()` en `compras/suscriptores.py`; `POST /inventario/alertas/{id}/atender` | CP-IN-03 (Generación sin duplicados y cierre de alertas `stock_bajo`) |
| **RF-IN-04** | CU-20 Análisis ABC y rotación | Inventario | `analisis_abc_rotacion()`, `GET /inventario/analisis` | CP-IN-04 (Clasificación por valor acumulado y rotación) |
| **RF-VE-01** | CU-09 Cotización y orden de venta | Ventas | `POST /ventas/cotizaciones`, `POST /ventas/cotizaciones/{id}/convertir`, `POST /ventas/ordenes`, `POST /ventas/ordenes/{id}/cancelar` | CP-VE-01 (Conversión con apartado y liberación al cancelar) |
| **RF-VE-02** | CU-10 Facturación y cuentas por cobrar | Ventas / C-05 Eventos | `POST /ventas/ordenes/{id}/facturar`, `GET /ventas/cuentas-por-cobrar`, vista `v_factura` | CP-VE-02 (IVA 16%, factura única por orden y antigüedad de saldo) |
| **RF-VE-03** | CU-11 Despacho, envío y entrega | Ventas / Inventario | `POST /ventas/ordenes/{id}/envio`, `POST /ventas/envios/{id}/despachar` y `/entregar`; publica `venta.despachada` | CP-VE-03 (Liberación de reserva, salida por remisión, entrega y cambios de estado) |
| **RF-VE-04** | CU-21 Gestión de crédito | Ventas | `credito_cliente()`, `supera_credito()`, `GET /ventas/clientes/{id}/credito` | CP-VE-04 (Rechazo 409 al exceder el límite) |
| **RF-VE-05** | CU-22 Cobro de facturas | Ventas / C-05 Eventos | Tabla pago; `POST /ventas/facturas/{id}/pagos` (publica `pago.registrado`) | CP-VE-05 (Pago parcial/total y rechazo 409 por exceso) |
| **RF-CT-01** | CU-12 Plan de cuentas, periodos y presupuestos | Contabilidad / `crud_router` | `GET/POST /contabilidad/cuentas` y `/presupuestos`; `GET /contabilidad/periodos`, `POST /contabilidad/periodos/{id}/cerrar` | CP-CT-01 (Filtros, permisos contador/gerente y periodo cerrado) |
| **RF-CT-02** | CU-13 Asientos automáticos y mayor | Contabilidad / C-05 Eventos | `contabilidad/suscriptores.py`, `registrar_asiento()`, `mayor()`; `GET /contabilidad/asientos`, `GET /contabilidad/mayor` | CP-CT-02 (Cuadre *Debe = Haber*, atomicidad y saldo corrido) |
| **RF-CT-03** | CU-14 Cuentas por pagar y estados financieros | Contabilidad | `v_cuenta_pagar`, `POST /contabilidad/cuentas-por-pagar/{id}/pagos`, `GET /contabilidad/estados-financieros` | CP-CT-03 (Pago parcial/total y rechazo HTTP 409 por exceso) |
| **RF-CT-04** | CU-23 Balanza y asientos manuales | Contabilidad | `GET /contabilidad/balanza`, `POST /contabilidad/asientos`, trigger `fn_cuadre()` | CP-CT-04 (Rechazo de asiento descuadrado y balanza que cuadra) |
| **RF-RR-01** | CU-15 Vacaciones y asistencia | RRHH | `/rrhh/asistencia`, `GET /rrhh/asistencia-resumen`, `POST /rrhh/vacaciones`, `POST /rrhh/vacaciones/{id}/aprobar`, `GET /rrhh/empleados/{id}/vacaciones` | CP-RR-01 (Días por antigüedad, saldo, traslapes, aprobación y cancelación) |
| **RF-RR-02** | CU-16 Nómina mensual | RRHH / C-05 Eventos | `GET /rrhh/nomina-calculo`, `POST /rrhh/nomina`, `generar_nomina()` (publica `nomina.generada`) | CP-RR-02 (Vista previa, bloqueo de mes futuro 422 y duplicados 409) |
| **RF-RE-01** | CU-24 Exportación de reportes | Reportería / C-03 Reportería | `app/components/reporting.py` (Columna, `responder()`); `GET /reportes/rotacion`, `/rentabilidad`, `/cuentas-por-cobrar`, `/balanza` y `/nomina` | CP-RE-01 (Descarga válida en JSON, CSV y PDF alineado) |
| **RF-RE-02** | CU-24 Exportación de reportes | Reportería / C-03 Reportería | `margen_pct()` en `reportes/reglas.py` (devuelve null si los ingresos son menores o iguales a cero) | CP-RE-02 (Reporte con ingresos 0 sin división entre cero) |
| **RF-RE-03** | CU-25 Tablero de indicadores | Reportería | `tablero()` en `reportes/service.py`, `GET /reportes/tablero` | CP-RE-03 (Indicadores y permisos) |
| **RF-SE-01** | CU-17 Administración de usuarios y roles | Seguridad | `GET, POST y PATCH /usuarios`, `GET /usuarios/roles`, `validar_cambio()`, `require_roles()` | CP-SE-01 (Alta, bloqueo sin admin, auto-desactivación y último admin 409) |
| **RF-SE-02** | CU-18 Consulta de auditoría | Seguridad / Auditoría | Trigger `fn_auditar()` sobre todas las tablas excepto auditoria; `GET /auditoria` | CP-SE-02 (Registro automático en auditoria ante INSERT/UPDATE/DELETE) |
| **RF-SE-03** | CU-00 Inicio de sesión | Seguridad / C-01 Autenticación | `POST /auth/login`, `GET /me`, `current_user()` | CP-SE-03 (Login correcto e incorrecto, token inválido 401) |

### 6.2 Trazabilidad de Requisitos No Funcionales (RNF)

| ID Requisito | Categoría | Mecanismo / Componente | Evidencia de Verificación |
|---|---|---|---|
| **RNF-01** | Disponibilidad (99.5%) | Endpoint `/health` y arquitectura de despliegue | CP-NF-01 (Monitoreo de disponibilidad y logs) |
| **RNF-02** | Rendimiento (&lt;2 s / &lt;5 s) | Paginación, vistas SQL (`v_stock_bajo`, `v_factura`, `v_cuenta_pagar`, `v_nomina`) y `reporting.py` | CP-NF-02 (Medición de tiempos en consultas y exportación PDF/CSV) |
| **RNF-03** | Escalabilidad (200 usuarios) | Pool de conexiones PostgreSQL (máximo 5 por instancia, ajustable) y API FastAPI | CP-NF-03 (Prueba de carga concurrente simulada; pendiente de ejecutar) |
| **RNF-04** | Seguridad (JWT + RBAC + RLS) | Supabase Auth, `require_roles()`, ALTER TABLE ... ENABLE ROW LEVEL SECURITY | CP-NF-04 (Pruebas HTTP 401/403 y revisión de RLS activado en BD) |
| **RNF-05** | Auditoría e integridad | HTTPS/TLS, CHECK constraints, Decimal y trigger `fn_auditar()` | CP-NF-05 (Validación de DDL `01_schema.sql` y pruebas de mutación) |
| **RNF-06** | Mantenibilidad y reutilización | Arquitectura en capas, `crud_router`, `events.py`, `reporting.py` y `reglas.py` puras | CP-NF-06 (Documentación `/docs` OpenAPI y cobertura de pruebas unitarias ≥ 70%) |

### 6.3 Catálogo de Casos de Uso

La numeración va de CU-00 a CU-25 y es la misma de la matriz 6.1. La última columna indica el diagrama de secuencia que detalla el flujo. El rol admin puede ejecutar todos los casos de uso.

| ID | Caso de Uso | Actores | Diagrama |
|---|---|---|---|
| **CU-00** | Inicio de sesión | Todos los roles | D-Secuencia-0 |
| **CU-01** | Gestión de catálogos | Comprador, almacenista, vendedor, rrhh | — |
| **CU-02** | Consulta y filtrado | Todos los roles | — |
| **CU-03** | Gestión de requisiciones | Comprador, almacenista, sistema | D-Secuencia-1 |
| **CU-04** | Emisión y aprobación de órdenes de compra | Comprador, gerente | D-Secuencia-1 |
| **CU-05** | Recepción y devoluciones | Almacenista, comprador | D-Secuencia-2 |
| **CU-06** | Movimientos de stock | Almacenista | — |
| **CU-07** | Conteos cíclicos | Almacenista | — |
| **CU-08** | Alertas de stock | Almacenista, comprador, sistema | D-Secuencia-1 |
| **CU-09** | Cotización y orden de venta | Vendedor | D-Secuencia-3 |
| **CU-10** | Facturación y cuentas por cobrar | Vendedor, contador, gerente (consulta) | D-Secuencia-4 |
| **CU-11** | Despacho, envío y entrega | Almacenista, vendedor | D-Secuencia-5 |
| **CU-12** | Plan de cuentas, periodos y presupuestos | Contador, gerente | — |
| **CU-13** | Asientos automáticos y mayor | Sistema, contador, gerente | D-Secuencia-2, 4, 5 y 6 |
| **CU-14** | Cuentas por pagar y estados financieros | Contador, gerente (consulta) | D-Secuencia-2 |
| **CU-15** | Vacaciones y asistencia | Rrhh, gerente | — |
| **CU-16** | Nómina mensual | Rrhh; gerente y contador (consulta) | D-Secuencia-6 |
| **CU-17** | Administración de usuarios y roles | Administrador | — |
| **CU-18** | Consulta de auditoría | Administrador, gerente, contador | — |
| **CU-19** | Desempeño de proveedores | Todos los roles (consulta) | — |
| **CU-20** | Análisis ABC y rotación | Todos los roles (consulta) | — |
| **CU-21** | Gestión de crédito | Vendedor; todos los roles (consulta) | D-Secuencia-3 |
| **CU-22** | Cobro de facturas | Vendedor, contador | D-Secuencia-4 |
| **CU-23** | Balanza y asientos manuales | Contador, gerente (consulta) | — |
| **CU-24** | Exportación de reportes | Gerente, contador, almacenista (rotación), rrhh (nómina) | — |
| **CU-25** | Tablero de indicadores | Gerente, contador | — |

### 6.4 Evidencia de Pruebas

Los casos de prueba funcionales se comprueban con los siguientes archivos de `backend/tests`. Los marcados como integración requieren una base de datos de prueba (`TEST_DATABASE_URL`).

- **CP-GM:** `test_api_integration.py` (integración), `test_schemas.py` y `test_queries.py`.
- **CP-CO y CP-IN:** `test_compras_inventario_integration.py` (integración), `test_reglas_compras.py` y `test_reglas_inventario.py`.
- **CP-VE y CP-CT:** `test_ventas_contabilidad_integration.py` (integración), `test_reglas_ventas.py` y `test_reglas_contabilidad.py`.
- **CP-RR y CP-RE:** `test_rrhh_reportes_integration.py` (integración), `test_reglas_rrhh.py` y `test_reporting.py`.
- **CP-SE:** `test_seguridad.py`, `test_security.py`, `test_auth_router.py` y `test_api_integration.py` (integración).
- **Eventos (C-05):** `test_events.py`.
