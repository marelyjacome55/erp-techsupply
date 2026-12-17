<span class="mark"></span>[1. **Propósito, Alcance y Contexto del
Negocio**](#propósito-alcance-y-contexto-del-negocio)
<span class="mark"></span>

[**1.1 Propósito y Alcance**](#propósito-y-alcance)

[**1.2 Contexto Organizacional**](#contexto-organizacional)

[**1.3 Actores y Roles del Sistema**](#actores-y-roles-del-sistema)

[**1.4 Glosario de Términos**](#glosario-de-términos)
<span class="mark"></span>

[**2. Levantamiento de Información**](#levantamiento-de-información)
<span class="mark"></span>

[**2.1 Resumen de Entrevistas Simuladas por
área**](#resumen-de-entrevistas-simuladas-por-área)

[**2.2 Comparativa de Procesos**](#comparativa-de-procesos)
<span class="mark"></span>

[**3. Requisitos Funcionales (RF)**](#requisitos-funcionales-rf)
<span class="mark"></span>

[**3.1 Módulo de Gestión Maestra
(RF-GM)**](#módulo-de-gestión-maestra-rf-gm)

[**3.2 Módulo de Compras (RF-CO)**](#módulo-de-compras-rf-co)

[**3.3 Módulo de Inventario (RF-IN)**](#módulo-de-inventario-rf-in)

[**3.4 Módulo de Ventas (RF-VE)**](#módulo-de-ventas-rf-ve)

[**3.5 Módulo de Contabilidad (RF-CT)**](#módulo-de-contabilidad-rf-ct)
<span class="mark"></span>

[**3.6 Módulo de Recursos Humanos
(RF-RR)**](#módulo-de-recursos-humanos-rf-rr)

[**3.7 Módulo de Reportería (RF-RE)**](#módulo-de-reportería-rf-re)

[**3.8 Módulo de Seguridad (RF-SE)**](#módulo-de-seguridad-rf-se)

[**4. Requisitos No Funcionales (RNF)**](#requisitos-no-funcionales-rnf)

[**5. Restricciones, Dependencias y
Supuestos**](#restricciones-dependencias-y-supuestos)
<span class="mark"></span>

[**5.1 Restricciones Técnicas y de
Diseño**](#restricciones-técnicas-y-de-diseño)

[**5.2 Dependencias Externas**](#dependencias-externas)

[**5.3 Supuestos del Negocio**](#supuestos-del-negocio)

[**6. Matriz de Trazabilidad**](#matriz-de-trazabilidad)

[**6.1 Trazabilidad de Requisitos Funcionales
(RF)**](#trazabilidad-de-requisitos-funcionales-rf)

[**6.2 Trazabilidad de Requisitos No Funcionales
(RNF)**](#trazabilidad-de-requisitos-no-funcionales-rnf)
<span class="mark"></span>

<span class="mark"></span>

> <span class="mark"></span>

### <span class="mark"></span>

**<span class="mark">  
</span>**

### **Propósito, Alcance y Contexto del Negocio<span class="mark"></span>**

#### **1.1 Propósito y Alcance**

Este documento define los requisitos funcionales y no funcionales del
**Sistema ERP de TechSupply Solutions**. Sirve como referencia única
para el equipo de desarrollo, validación de pruebas y elaboración del
Documento de Arquitectura de Software (SAD).

El alcance cubre la operación centralizada de la distribuidora en **ocho
módulos**: Gestión Maestra, Compras, Inventario, Ventas, Contabilidad,
Recursos Humanos (RRHH), Reportería y Seguridad.

#### **1.2 Contexto Organizacional**

TechSupply Solutions es una empresa mediana dedicada a la distribución
de componentes electrónicos y suministros de TI en Latinoamérica. Con
más de 80 colaboradores repartidos en tres sedes (oficina administrativa
central, almacén logístico y oficina comercial), la operación actual
depende de hojas de cálculo, registros en papel y un software contable
heredado. Esto genera duplicidad de datos, errores de captura,
desajustes entre almacén y ventas, y retrasos en los reportes
financieros. El ERP sustituye esa fragmentación por una plataforma web
única con base de datos relacional normalizada y trazabilidad en tiempo
real.

#### **1.3 Actores y Roles del Sistema**

Los roles definidos en la base de datos (<span class="mark">rol</span>)
y en el control de acceso (RBAC) del backend son:

| **Rol / Actor**                                             | **Descripción y alcance principal**                                                                                                     |
|-------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------|
| **Administrador (**<span class="mark">admin</span>**)**     | Control total de seguridad: gestiona usuarios, roles y consulta la bitácora de auditoría.                                               |
| **Gerente (**<span class="mark">gerente</span>**)**         | Consulta tableros gerenciales, reportes de rentabilidad, estados financieros, presupuestos y saldos de vacaciones.                      |
| **Comprador (**<span class="mark">comprador</span>**)**     | Gestiona requisiciones, emite órdenes de compra, registra recepciones y devoluciones a proveedores.                                     |
| **Almacenista (**<span class="mark">almacenista</span>**)** | Registra movimientos de inventario, conteos cíclicos, ajustes y despachos/entregas de pedidos.                                          |
| **Vendedor (**<span class="mark">vendedor</span>**)**       | Elabora cotizaciones, las convierte a órdenes de venta, gestiona facturación y seguimiento de envíos.                                   |
| **Contador (**<span class="mark">contador</span>**)**       | Administra el plan de cuentas, consulta el mayor general, estados financieros, cuentas por pagar/cobrar y registra pagos a proveedores. |
| **Recursos Humanos (**<span class="mark">rrhh</span>**)**   | Registra asistencia, gestiona solicitudes de vacaciones y ejecuta el cálculo y generación de nómina mensual.                            |
| **Servicio de Identidad (Externo)**                         | Proveedor externo encargado de la autenticación y emisión de tokens JWT (Supabase Auth).                                                |

#### <span class="mark"></span>

#### <span class="mark"></span>

#### **1.4 Glosario de Términos<span class="mark"></span>**

- **SKU (Stock Keeping Unit):** Código único que identifica cada
  producto dentro del catálogo maestro.

- **Punto de reorden:** Nivel mínimo de existencias configurado por
  producto; cuando el stock disponible baja de ese umbral se genera una
  alerta o requisición.

- **Stock reservado:** Unidades comprometidas por órdenes de venta
  confirmadas que aún no salen físicamente del almacén; no pueden
  venderse de nuevo.

- **Clasificación ABC:** Segmentación del inventario según su valor y
  rotación (A: mayor impacto, B: intermedio, C: menor impacto).

- **Partida doble (Cuadre contable):** Regla que exige que la suma de
  cargos (*Debe*) sea igual a la suma de abonos (*Haber*) en todo
  asiento contable antes de confirmar la transacción.

- **Periodo contable cerrado:** Mes fiscal bloqueado en el sistema que
  impide registrar o modificar asientos contables dentro de su rango de
  fechas.

- **Antigüedad de saldo:** Clasificación de las facturas pendientes de
  cobro según los días transcurridos desde su emisión o vencimiento.

**<span class="mark">  
</span>**

### **2. Levantamiento de Información** <span class="mark"></span>

#### **2.1 Resumen de Entrevistas Simuladas por área**

| **Área / Rol**                                                   | **Preguntas clave aplicadas**                                                    | **Problemas detectados (Pain points)**                                                                                 | **Necesidades prioritarias**                                                                                                                   |
|------------------------------------------------------------------|----------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------|
| **Compras** (<span class="mark">comprador</span>)                | ¿Cómo detectan qué hay que comprar? ¿Cómo dan seguimiento a las entregas?        | Requisiciones por correo o papel; órdenes hechas en Word; seguimiento manual por teléfono sin histórico de precios.    | Requisiciones automáticas por stock bajo, órdenes vinculadas a proveedores y recepción validada contra la orden.                               |
| **Almacén / Inventario** (<span class="mark">almacenista</span>) | ¿Cómo controlan entradas, salidas y mermas? ¿Qué tan confiables son sus conteos? | Papeletas manuales, distintos códigos para el mismo artículo y desajustes frecuentes entre el físico y lo registrado.  | Código único (SKU), movimientos inmutables en tiempo real, conteos cíclicos y alertas de stock bajo u obsoleto.                                |
| **Ventas** (<span class="mark">vendedor</span>)                  | ¿Cómo verifican si hay producto antes de vender? ¿Cómo manejan el crédito?       | Verificación telefónica de existencias (con errores frecuentes) y cobranza sin visibilidad del saldo real del cliente. | Apartado automático de stock al confirmar pedidos, validación de crédito, facturación con IVA (16%) y seguimiento de envíos.                   |
| **Contabilidad** (<span class="mark">contador</span>)            | ¿Cuánto tardan en conciliar y sacar reportes? ¿Cómo controlan el presupuesto?    | Contabilidad desacoplada de la operación, conciliaciones manuales y estados financieros atrasados.                     | Asientos automáticos de partida doble por cada operación, bloqueo de periodos cerrados, balanza en tiempo real y control de cuentas por pagar. |
| **RRHH** (<span class="mark">rrhh</span>)                        | ¿Cómo calculan la nómina, las faltas y las comisiones de vendedores?             | Captura dispersa de incidencias y cálculo manual de comisiones y retenciones.                                          | Registro centralizado de asistencia y vacaciones, vista previa de nómina mensual y póliza contable automática al generarla.                    |
| **Gerencia** (<span class="mark">gerente</span>)                 | ¿Qué información requieren para tomar decisiones semanales?                      | No existen reportes consolidados en tiempo real ni visibilidad de rentabilidad o margen operativo.                     | Dashboards actualizados, reportes exportables (PDF/CSV) y consulta directa de estados financieros y cuentas críticas.                          |

#### <span class="mark"></span>

#### **2.2 Comparativa de Procesos<span class="mark"></span>**

| **Proceso**      | **Estado Actual (AS-IS)**                                                                                       | **Flujo Deseado en el ERP (TO-BE)**                                                                                                                                                |
|------------------|-----------------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| **Compras**      | Solicitudes por correo/papel, búsqueda manual de proveedores, órdenes en Word y recepción sin control estricto. | Requisición automática ante stock bajo, emisión de OC con folio único, validación de cantidad/estado en recepción, devoluciones e integración automática a cuentas por pagar.      |
| **Inventario**   | Conteos irregulares, múltiples codificaciones y sin registro de quién ni cuándo modificó una existencia.        | Catálogo único (SKU/código de barras), movimientos inmutables que actualizan el stock automáticamente, conteos cíclicos con cálculo de diferencias y alertas automáticas.          |
| **Ventas**       | Pedidos por teléfono, validación manual de disponibilidad y facturación en un sistema aparte.                   | Cotización convertible a orden de venta (con apartado automático de stock), facturación integrada con IVA (16%), seguimiento de envíos y control de saldo de clientes.             |
| **Contabilidad** | Registro manual posterior, conciliaciones lentas y reportes quincenales.                                        | Pólizas automáticas generadas por eventos (compras, ventas, pagos y nómina), validación de cuadre (*Debe = Haber*), bloqueo de periodos cerrados y estados financieros al momento. |
| **RRHH**         | Control manual de faltas y vacaciones; nómina desconectada de comisiones y contabilidad.                        | Asistencia sin fechas futuras, control de saldo de vacaciones, cálculo de nómina con comisiones y descuentos por faltas, y generación de su póliza contable en un solo paso.       |

**<span class="mark">  
</span>**

### **3. Requisitos Funcionales (RF)<span class="mark"></span>**

A continuación se especifican los requisitos funcionales del sistema,
agrupados en los ocho módulos implementados. Cada requisito incluye su
descripción verificable, las reglas clave observadas en la
implementación y su criterio de aceptación.

#### **3.1 Módulo de Gestión Maestra (RF-GM)**

- **RF-GM-01 (Administración de Catálogos Maestros):** El sistema debe
  permitir registrar, consultar, actualizar y desactivar productos,
  proveedores, clientes, almacenes y rutas de entrega en una base de
  datos centralizada.

  - **Reglas clave:**

    - Cada producto requiere un sku único, opcionalmente un
      codigo_barras único, categoria, linea, precio \>= 0, costo \>= 0 y
      punto_reorden \>= 0.

    - Cada proveedor debe tener un nombre único y permite registrar una
      evaluación entre 1 y 5.

    - Cada cliente permite definir limite_credito \>= 0, zona_entrega y
      ruta_id.

    - Cada almacén requiere un codigo único y capacidad \> 0 si se
      especifica.

  - **Criterio de aceptación:** Al crear un registro con datos válidos
    en cualquiera de los catálogos, el sistema devuelve el objeto con un
    identificador UUID único; si se intenta duplicar un sku,
    codigo_barras, nombre de proveedor o código de almacén, o ingresar
    valores negativos en precios/costos/límites, el sistema rechaza la
    operación.

- **RF-GM-02 (Búsqueda, Filtrado y Ordenamiento):** El sistema debe
  permitir buscar por texto, filtrar por campos clave, ordenar y paginar
  los listados de cualquier catálogo maestro.

  - **Reglas clave:** La consulta se ejecuta mediante el componente
    reutilizable de CRUD genérico (crud_router), respetando los límites
    de paginación (limit y offset).

  - **Criterio de aceptación:** El usuario puede consultar cualquier
    catálogo aplicando filtros o búsqueda textual y obtener una
    respuesta paginada con items, total, limit y offset.

#### **3.2 Módulo de Compras (RF-CO)**

- **RF-CO-01 (Requisiciones de Compra):** El sistema debe permitir
  consultar, filtrar y cancelar requisiciones en estado pendiente, así
  como generar requisiciones automáticas cuando el stock disponible
  alcance el punto de reorden.

  - **Reglas clave:** Los estados permitidos para una requisición son
    pendiente, ordenada y cancelada, y la cantidad_sugerida debe ser
    mayor a 0.

  - **Criterio de aceptación:** Una requisición creada mantiene estado
    pendiente y puede cancelarse si aún no ha sido ordenada; no se
    permite cancelar una requisición en estado ordenada.

<span class="mark">  
</span>

- **RF-CO-02 (Órdenes de Compra):** El sistema debe permitir emitir
  órdenes de compra vinculadas a un proveedor (y opcionalmente a una
  requisición) con una o más líneas de producto.

  - **Reglas clave:** Cada orden se identifica por un folio único, no
    permite repetir el mismo producto dentro de una misma orden y sus
    estados válidos son emitida, aprobada, parcial, recibida y
    cancelada. Si una línea no especifica precio, se toma el último
    precio registrado en historial_precio del proveedor o, en su
    defecto, el costo base del producto.

  - **Criterio de aceptación:** Al emitir una orden válida, el sistema
    la guarda con estado emitida, devuelve el detalle con subtotales por
    línea y cantidades pendientes, y registra la referencia en el
    historial.

- **RF-CO-03 (Recepción de Bienes y Devoluciones):** El sistema debe
  permitir registrar recepciones físicas (conformes o con diferencias)
  contra una orden de compra en un almacén específico, así como
  registrar devoluciones de mercancía.

  - **Reglas clave:** Cada línea de recepción indica cantidad_recibida
    \>= 0 y estado_item (bueno, danado o precio_distinto). Al registrar
    una devolución se exige cantidad \> 0 y un motivo.

  - **Criterio de aceptación:** Al confirmar una recepción se actualiza
    el estado de la orden (parcial o recibida), se genera
    automáticamente la cuenta por pagar correspondiente en Contabilidad
    y cualquier devolución registra el ajuste inverso.

#### **3.3 Módulo de Inventario (RF-IN)**

- **RF-IN-01 (Control de Stock y Movimientos):** El sistema debe
  mantener el registro de existencias por producto y almacén, y
  registrar cada entrada, salida, ajuste_entrada y ajuste_salida en una
  bitácora de movimientos con fecha y referencia.

  - **Reglas clave:** La combinación (producto_id, almacen_id) es única.
    El stock no puede ser negativo (cantidad \>= 0) y el stock apartado
    nunca puede superar la existencia física (reservado \<= cantidad).

  - **Criterio de aceptación:** Cada operación que afecte inventario
    genera un registro en movimiento con cantidad \> 0 y actualiza de
    forma consistente la tabla stock sin violar la restricción reservado
    \<= cantidad.

- **RF-IN-02 (Conteos Cíclicos y Ajustes):** El sistema debe permitir
  abrir conteos físicos por almacén, capturar el stock_fisico por
  producto y calcular automáticamente la diferencia frente al
  stock_teorico antes de aplicar el ajuste.

  - **Reglas clave:** Los estados permitidos para un conteo son abierto
    y aplicado. La columna diferencia se calcula en la base de datos
    como stock_fisico - stock_teorico.

  - **Criterio de aceptación:** Al registrar un producto en un conteo
    abierto, el sistema muestra la diferencia exacta; al aplicarlo, el
    estado cambia a aplicado y se generan los ajustes de inventario
    correspondientes.

<span class="mark">  
</span>

- **RF-IN-03 (Alertas de Stock):** El sistema debe generar y listar
  alertas automáticas clasificadas por tipo (stock_bajo, obsoleto,
  credito u orden), indicando el mensaje, la fecha y si ya fueron
  atendidas.

  - **Criterio de aceptación:** Cuando un evento de cambio de stock
    cumple la condición de umbral mínimo, el bus de eventos genera una
    alerta visible en el módulo de Inventario con atendida = false.

#### **3.4 Módulo de Ventas (RF-VE)**

- **RF-VE-01 (Cotizaciones y Órdenes de Venta):** El sistema debe
  permitir consultar cotizaciones con su detalle y convertir una
  cotización aceptada en una orden de venta, apartando automáticamente
  el inventario requerido.

  - **Reglas clave:** Al convertir una cotización a orden de venta se
    reserva el stock correspondiente en el almacén de cada línea. Una
    orden confirmada puede cancelarse, liberando el stock apartado.

  - **Criterio de aceptación:** Al convertir la cotización, el sistema
    devuelve la orden de venta con sus líneas y totales y aumenta el
    campo reservado en stock; al cancelar la orden, reservado regresa a
    su valor previo.

- **RF-VE-02 (Facturación y Cuentas por Cobrar):** El sistema debe
  permitir facturar una orden de venta aplicando el 16% de IVA,
  generando un único registro de factura por orden y disparando su
  asiento contable automático.

  - **Reglas clave:** Una orden de venta solo puede tener una factura
    (ux_factura_orden). La vista v_factura calcula en tiempo real
    pagado, saldo y el indicador pagada. Las cuentas por cobrar deben
    reportar su total y desglose por antigüedad de saldo.

  - **Criterio de aceptación:** Al facturar una orden, se genera la
    factura con subtotal, impuestos (16%) y total, se publica el evento
    contable y no se permite facturar dos veces la misma orden.

- **RF-VE-03 (Despacho y Seguimiento de Envíos):** El sistema debe
  permitir generar un único envío por orden de venta y despacharlo desde
  almacén.

  - **Reglas clave:** Una orden de venta solo admite un envío
    (ux_envio_orden). Al despachar un envío en estado preparado, se
    libera el stock reservado, se registra el movimiento de salida con
    la remisión como referencia, el envío pasa a en_camino, la orden
    pasa a enviada y se publica el evento venta.despachada con el costo
    total.

  - **Criterio de aceptación:** No es posible despachar un envío que ya
    no esté en estado preparado. Al completarse el despacho, disminuye
    reservado y cantidad en stock y existe el movimiento de salida
    asociado a la remisión.

**<span class="mark">  
</span>**

#### **3.5 Módulo de Contabilidad (RF-CT)<span class="mark"></span>**

- **RF-CT-01 (Plan de Cuentas, Periodos y Presupuestos):** El sistema
  debe permitir administrar el plan de cuentas (código, nombre, tipo y
  naturaleza), consultar los periodos contables (abiertos o cerrados) y
  gestionar presupuestos por departamento y ejercicio.

  - **Reglas clave:** Los roles contador y gerente pueden consultar la
    información; solo contador edita el plan de cuentas y tanto contador
    como gerente pueden actualizar presupuestos.

  - **Criterio de aceptación:** Las consultas permiten filtrar por tipo,
    naturaleza, cerrado, departamento_id y ejercicio, y un usuario sin
    el rol autorizado recibe error de permisos.

- **RF-CT-02 (Asientos Automáticos y Mayor General):** El sistema debe
  generar asientos contables de partida doble en respuesta a eventos de
  otros módulos (compras, devoluciones a proveedor, ventas, pagos a
  proveedor y nómina), permitiendo consultar el detalle de cada asiento
  y el mayor general por cuenta.

  - **Reglas clave:** Los asientos automáticos se registran mediante el
    patrón *Observer* dentro de la misma transacción. Cada asiento se
    asocia a un periodo contable y obtiene un folio secuencial (AS). El
    mayor general calcula el saldo corrido según la naturaleza de la
    cuenta usando lo acumulado antes de la fecha desde.

  - **Criterio de aceptación:** Al confirmarse una factura de venta, una
    devolución a proveedor o un pago, existe el asiento correspondiente
    con la suma de debe igual a la de haber; si falla la póliza, se
    revierte toda la transacción operativa.

- **RF-CT-03 (Cuentas por Pagar y Estados Financieros):** El sistema
  debe registrar automáticamente cuentas por pagar al recibir mercancía,
  permitir abonos totales o parciales a proveedores y generar el estado
  de resultados y balance general para un rango de fechas.

  - **Reglas clave:** La vista v_cuenta_pagar calcula saldo y el
    indicador vencida. No se permite registrar pagos a una cuenta ya
    liquidada ni pagos cuyo monto supere el saldo pendiente
    (respondiendo con error HTTP 409). Al pagar, se registra
    pago_proveedor, se actualiza pagado y se genera el asiento contable.

  - **Criterio de aceptación:** Intentar pagar más del saldo devuelve
    error 409; un pago válido reduce el saldo restante exactamente en el
    monto pagado y crea la póliza contable correspondiente.

#### **3.6 Módulo de Recursos Humanos (RF-RR)**

- **RF-RR-01 (Asistencia y Vacaciones):** El sistema debe permitir
  consultar el saldo anual de vacaciones de cada empleado (por defecto
  el año en curso) y controlar sus registros de asistencia y faltas.

  - **Reglas clave:** La consulta de saldo de vacaciones está
    restringida a los roles rrhh y gerente.

  - **Criterio de aceptación:** Al consultar un empleado y un año válido
    (2000 a 2100), el sistema devuelve su saldo disponible para ese
    periodo.

<span class="mark">  
</span>

- **RF-RR-02 (Cálculo y Generación de Nómina Mensual):** El sistema debe
  permitir obtener una vista previa del cálculo de nómina de un periodo
  (AAAA-MM) sin guardarla y generar la nómina definitiva registrando el
  desglose por empleado y publicando el evento hacia Contabilidad.

  - **Reglas clave:** El cálculo considera salario, comisiones de
    órdenes de venta en estados comisionables dentro del mes,
    descuento_faltas y retenciones. No se permite generar nómina de un
    mes futuro (error 422). Se aplica bloqueo transaccional
    (pg_advisory_xact_lock) para evitar generaciones simultáneas y no se
    duplica la nómina de un empleado en el mismo periodo (error 409). Al
    guardar, se publica nomina.generada para que Contabilidad cree la
    póliza.

  - **Criterio de aceptación:** La vista previa muestra total_bruto,
    total_retenciones y total_neto sin modificar la BD; al generar la
    nómina de un mes válido se crean los registros en nomina y se genera
    el asiento contable automático.

#### **3.7 Módulo de Reportería (RF-RE)**

- **RF-RE-01 (Exportación Multiformato):** El sistema debe permitir
  exportar los reportes del sistema (rotación de inventario,
  rentabilidad, cuentas por cobrar, balanza de comprobación y nómina) en
  formato json, csv o pdf mediante el componente reutilizable de
  reportería (reporting.py).

  - **Reglas clave:** En JSON los importes decimales se serializan como
    texto para evitar pérdida de centavos; en PDF las columnas numéricas
    se alinean a la derecha y se entrega con Content-Type:
    application/pdf; en CSV se entrega con text/csv; charset=utf-8.

  - **Criterio de aceptación:** Al solicitar cualquier reporte soportado
    en formato json, csv o pdf, el sistema responde con el archivo o
    estructura válida y los datos consistentes con los cálculos de
    negocio.

- **RF-RE-02 (Cálculo de Margen):** El sistema debe calcular el
  porcentaje de margen de utilidad con un decimal de precisión; si los
  ingresos son menores o iguales a cero, debe devolver null (None) en
  lugar de producir un error de división entre cero.

  - **Criterio de aceptación:** Un reporte con ingresos 0 devuelve
    margen nulo sin lanzar excepciones.

#### **3.8 Módulo de Seguridad (RF-SE)**

- **RF-SE-01 (Gestión de Usuarios y Roles - RBAC):** El sistema debe
  permitir al administrador listar, buscar y paginar usuarios con sus
  roles asignados, así como modificar su estado o permisos mediante
  control de acceso basado en roles.

  - **Reglas clave:** Solo el rol admin puede acceder a la
    administración de usuarios. Ningún usuario puede desactivar su
    propia cuenta (error 409) y no se permite desactivar o quitar el rol
    al último administrador activo del sistema (error 409).

  - **Criterio de aceptación:** Un usuario sin rol admin no puede
    consultar /usuarios; si el único administrador activo intenta
    desactivarse o quitarse el rol, el sistema bloquea el cambio con un
    mensaje claro.

<span class="mark">  
</span>

- **RF-SE-02 (Auditoría Automática de Cambios):** El sistema debe
  registrar automáticamente en la bitácora de auditoría toda inserción,
  actualización o eliminación en las tablas operativas y de negocio
  mediante *triggers* de PostgreSQL (fn_auditar()).

  - **Criterio de aceptación:** Al crear, editar o eliminar un registro
    en una tabla auditada (como cuenta_pagar o pago_proveedor), se
    genera de forma transparente el registro correspondiente en
    auditoría sin intervención del cliente.

### **4. Requisitos No Funcionales (RNF)**

Cada requisito no funcional establece una meta medible y un método de
verificación concreto.

| **ID**     | **Categoría**                          | **Requisito**                                                                                                                                                                                                                                                                          | **Meta / Métrica**                                                                                      | **Método de verificación**                                                                                 |
|------------|----------------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------|------------------------------------------------------------------------------------------------------------|
| **RNF-01** | **Disponibilidad**                     | El sistema debe mantenerse operativo para las tres sedes de la empresa durante el horario laboral y fuera de él.                                                                                                                                                                       | 99.5% de *uptime* (máximo ~3.6 horas de inactividad al mes).                                            | Monitoreo continuo del endpoint /health y registros del proveedor de despliegue.                           |
| **RNF-02** | **Rendimiento**                        | Las operaciones de consulta en catálogos, transacciones y listados deben responder sin retrasos perceptibles, y los reportes deben generarse en un tiempo razonable.                                                                                                                   | Consultas estándar \< 2 segundos; generación de reportes (JSON/CSV/PDF) \< 5 segundos.                  | Pruebas de rendimiento y medición de tiempos de respuesta en API REST.                                     |
| **RNF-03** | **Escalabilidad**                      | La arquitectura y el *pool* de conexiones a PostgreSQL deben soportar el crecimiento operativo sin degradar el servicio.                                                                                                                                                               | Hasta 200 usuarios simultáneos.                                                                         | Pruebas de carga concurrente simulando 200 sesiones activas.                                               |
| **RNF-04** | **Seguridad (Autenticación y Acceso)** | Todo acceso a la API debe exigir un token JWT válido emitido por Supabase Auth y validar los permisos mediante control de acceso basado en roles (RBAC). Las tablas en PostgreSQL deben tener *Row Level Security* (RLS) activado para impedir accesos por la API pública de Supabase. | 100% de endpoints privados protegidos; 0 accesos sin rol autorizado.                                    | Pruebas de seguridad con y sin token (401/403) y revisión de políticas RLS en BD.                          |
| **RNF-05** | **Seguridad (Auditoría e Integridad)** | Las comunicaciones deben viajar cifradas (HTTPS/TLS) y los datos sensibles almacenarse de forma segura. Toda modificación en tablas operativas debe quedar registrada de manera automática e inmutable mediante *triggers* (fn_auditar()).                                             | 100% de tablas de negocio (excepto auditoria) auditadas y cifradas en tránsito y reposo.                | Revisión del script DDL (01_schema.sql), pruebas de modificación y verificación de registros en auditoria. |
| **RNF-06** | **Mantenibilidad y Reutilización**     | El código debe mantener separación clara de responsabilidades por capas (presentación, API REST, reglas puras de negocio, servicios/acceso a datos y persistencia) y apoyarse en componentes reutilizables (CRUD genérico, reportería y bus de eventos).                               | Documentación OpenAPI/Swagger generada automáticamente y cobertura mínima de pruebas unitarias del 70%. | Inspección de estructura modular, /docs y reporte de cobertura de pytest / pruebas frontend.               |

### <span class="mark"></span>

### **5. Restricciones, Dependencias y Supuestos<span class="mark"></span>**

#### **5.1 Restricciones Técnicas y de Diseño**

- **Base de datos relacional normalizada:** El esquema en PostgreSQL
  debe mantenerse normalizado (mínimo en 3FN), usando identificadores
  UUID, claves foráneas, restricciones CHECK para evitar valores
  inválidos (como precios negativos o reservado \> cantidad) y
  transacciones atómicas.

- **Transaccionalidad por eventos:** Los manejadores suscritos al bus de
  eventos (C-05 Notificaciones / events.py) se ejecutan dentro de la
  misma transacción de base de datos que la operación origen; si un
  suscriptor (por ejemplo, Contabilidad) falla al generar su asiento, se
  revierte toda la operación.

- **Precisión monetaria:** Los cálculos de importes, impuestos, nómina y
  saldos deben realizarse usando el tipo Decimal en backend y
  numeric(14,2) en PostgreSQL para evitar errores de redondeo; en
  respuestas JSON de reportes, los decimales se serializan como texto.

- **Separación de capas y reutilización:** Los catálogos maestros y
  consultas estándar de solo lectura deben reutilizar el componente
  crud_router en lugar de duplicar endpoints, y las reglas de negocio
  puras deben mantenerse aisladas en módulos reglas.py.

#### **5.2 Dependencias Externas**

- **Supabase Auth:** La autenticación de usuarios y la
  emisión/validación de tokens JWT dependen de la disponibilidad del
  proyecto configurado en Supabase.

- **Supabase PostgreSQL:** La persistencia de datos, vistas calculadas
  (v_stock_bajo, v_balance_prueba, v_saldo_cliente, v_factura,
  v_cuenta_pagar) y *triggers* de auditoría dependen del servidor
  PostgreSQL externo.

- **Librería ReportLab:** La exportación de reportes en formato PDF
  depende de esta librería en el entorno de ejecución del backend.

#### **5.3 Supuestos del Negocio**

- La tasa de impuesto aplicable a la facturación y devoluciones de
  compra es del **16% (IVA)** por defecto.

- La zona horaria operativa de la empresa para el cálculo de fechas de
  corte, vencimientos y periodos de nómina es America/Mexico_City
  (configurable por variable de entorno).

- Cada usuario del sistema tiene asignado al menos un rol válido dentro
  del catálogo (admin, comprador, almacenista, vendedor, contador,
  gerente, rrhh) y no puede haber menos de un administrador activo.

### **6. Matriz de Trazabilidad**

La siguiente matriz vincula cada requisito funcional (RF) y no funcional
(RNF) con su caso de uso asociado, el módulo o componente reutilizable
que lo implementa en el código/base de datos real, y el identificador
del caso de prueba (CP) o evidencia de verificación correspondiente.

#### **6.1 Trazabilidad de Requisitos Funcionales (RF)**

| **ID Requisito** | **Caso de Uso (CU)**                          | **Módulo / Componente**       | **Implementación real (archivos / endpoints / BD)**                                                         | **Caso de Prueba (CP)**                                                  |
|------------------|-----------------------------------------------|-------------------------------|-------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------|
| **RF-GM-01**     | CU-01 Gestión de catálogos                    | Gestión Maestra / crud_router | Tablas producto, proveedor, cliente, almacen, ruta_entrega; ProductoOut, ClienteIn/Out, AlmacenIn/Out       | CP-GM-01 (Alta, edición y validación de únicos/negativos)                |
| **RF-GM-02**     | CU-02 Consulta y filtrado                     | Gestión Maestra / crud_router | app.components.crud.router (crud_router con searchable, filterable, sortable, paginación)                   | CP-GM-02 (Búsqueda textual, filtros y paginación)                        |
| **RF-CO-01**     | CU-03 Gestión de requisiciones                | Compras / crud_router         | Tabla requisicion; GET /compras/requisiciones, POST /compras/requisiciones/{id}/cancelar                    | CP-CO-01 (Consulta y cancelación de requisición pendiente)               |
| **RF-CO-02**     | CU-04 Emisión de órdenes de compra            | Compras                       | Tablas orden_compra, detalle_oc, historial_precio; POST /compras/ordenes, detalle_orden()                   | CP-CO-02 (Emisión con folio único y cálculo de subtotales)               |
| **RF-CO-03**     | CU-05 Recepción y devoluciones                | Compras / C-05 Eventos        | Tablas recepcion, detalle_recepcion, devolucion_compra; GET /compras/recepciones, GET /compras/devoluciones | CP-CO-03 (Recepción conforme/con diferencias y devolución)               |
| **RF-IN-01**     | CU-06 Movimientos de stock                    | Inventario                    | Tablas stock, movimiento; registrar_movimiento()                                                            | CP-IN-01 (Entradas/salidas y restricción reservado \<= cantidad)         |
| **RF-IN-02**     | CU-07 Conteos cíclicos                        | Inventario                    | Tablas conteo, detalle_conteo (columna generada diferencia)                                                 | CP-IN-02 (Cálculo de diferencia y aplicación de conteo)                  |
| **RF-IN-03**     | CU-08 Alertas de stock                        | Inventario / C-05 Eventos     | Tabla alerta, vista v_stock_bajo; events.py (publicar, suscribir)                                           | CP-IN-03 (Generación y listado de alertas stock_bajo)                    |
| **RF-VE-01**     | CU-09 Cotización a orden de venta             | Ventas                        | GET /ventas/cotizaciones/{id}, POST /ventas/cotizaciones/{id}/convertir, POST /ventas/ordenes/{id}/cancelar | CP-VE-01 (Conversión con apartado y liberación al cancelar)              |
| **RF-VE-02**     | CU-10 Facturación y CxC                       | Ventas / C-05 Eventos         | POST /ventas/ordenes/{id}/facturar, FacturaPendienteOut, CuentasPorCobrarOut                                | CP-VE-02 (IVA 16%, factura única por orden y antigüedad de saldo)        |
| **RF-VE-03**     | CU-11 Despacho y envíos                       | Ventas / Inventario           | despachar_envio() en ventas/service.py; publica venta.despachada                                            | CP-VE-03 (Liberación de reserva, salida por remisión y cambio de estado) |
| **RF-CT-01**     | CU-12 Plan de cuentas y presupuestos          | Contabilidad / crud_router    | GET/POST /contabilidad/cuentas, /periodos, /presupuestos                                                    | CP-CT-01 (Filtros y permisos RBAC contador/gerente)                      |
| **RF-CT-02**     | CU-13 Asientos automáticos y mayor            | Contabilidad / C-05 Eventos   | suscriptores.py, mayor(), asiento_venta(), asiento_devolucion_compra(), vista v_balance_prueba              | CP-CT-02 (Cuadre *Debe = Haber*, atomicidad y saldo corrido)             |
| **RF-CT-03**     | CU-14 Cuentas por pagar y estados financieros | Contabilidad                  | v_cuenta_pagar, POST /contabilidad/cuentas-por-pagar/{id}/pagos, GET /contabilidad/estados-financieros      | CP-CT-03 (Pago parcial/total y rechazo HTTP 409 por exceso)              |
| **RF-RR-01**     | CU-15 Vacaciones y asistencia                 | RRHH                          | GET /rrhh/empleados/{id}/vacaciones, aprobar_vacaciones(), cancelar_vacaciones(), dias_vacaciones()         | CP-RR-01 (Cálculo de días por antigüedad y aprobación/cancelación)       |
| **RF-RR-02**     | CU-16 Nómina mensual                          | RRHH / C-05 Eventos           | GET /rrhh/nomina-calculo, calcular_nomina(), generar_nomina() (publica nomina.generada)                     | CP-RR-02 (Vista previa, bloqueo de mes futuro 422 y duplicados 409)      |
| **RF-RE-01**     | CU-12 / CU-14 / CU-16 (Transversal)           | Reportería / C-03 Reportería  | app/components/reporting.py (Columna, serializable(), texto(), exportación JSON/CSV/PDF con ReportLab)      | CP-RE-01 (Descarga válida en JSON, CSV y PDF alineado)                   |
| **RF-RE-02**     | CU-14 / Reportes                              | Reportería / C-03 Reportería  | Cálculo de margen con manejo de ingresos menores o iguales a cero (null)                                    | CP-RE-02 (Reporte con ingresos 0 sin división entre cero)                |
| **RF-SE-01**     | CU-16+ Admin usuarios y RBAC                  | Seguridad                     | seguridad/router.py (GET /usuarios), seguridad/reglas.py (validar_cambio()), require_roles()                | CP-SE-01 (Bloqueo sin admin, auto-desactivación y último admin 409)      |
| **RF-SE-02**     | Transversal                                   | Seguridad / Auditoría         | Trigger fn_auditar() en 01_schema.sql sobre todas las tablas excepto auditoria                              | CP-SE-02 (Registro automático en auditoria ante INSERT/UPDATE/DELETE)    |

#### <span class="mark"></span>

#### **6.2 Trazabilidad de Requisitos No Funcionales (RNF)<span class="mark"></span>**

| **ID Requisito** | **Categoría**                  | **Mecanismo / Componente**                                                           | **Evidencia de Verificación**                                                 |
|------------------|--------------------------------|--------------------------------------------------------------------------------------|-------------------------------------------------------------------------------|
| **RNF-01**       | Disponibilidad (99.5%)         | Endpoint /health y arquitectura de despliegue                                        | CP-NF-01 (Monitoreo de disponibilidad y logs)                                 |
| **RNF-02**       | Rendimiento (\<2 s / \<5 s)    | Índices, vistas SQL (v_stock_bajo, v_balance_prueba, v_saldo_cliente) y reporting.py | CP-NF-02 (Medición de tiempos en consultas y exportación PDF/CSV)             |
| **RNF-03**       | Escalabilidad (200 usuarios)   | Pool de conexiones PostgreSQL y API FastAPI                                          | CP-NF-03 (Prueba de carga concurrente simulada)                               |
| **RNF-04**       | Seguridad (JWT + RBAC + RLS)   | Supabase Auth, require_roles(), ALTER TABLE ... ENABLE ROW LEVEL SECURITY            | CP-NF-04 (Pruebas HTTP 401/403 y revisión de políticas RLS en BD)             |
| **RNF-05**       | Auditoría e integridad         | HTTPS/TLS, CHECK constraints, Decimal y trigger fn_auditar()                         | CP-NF-05 (Validación de DDL 01_schema.sql y pruebas de mutación)              |
| **RNF-06**       | Mantenibilidad y reutilización | Arquitectura en capas, crud_router, events.py, reporting.py y reglas.py puras        | CP-NF-06 (Documentación /docs OpenAPI y cobertura de pruebas unitarias ≥ 70%) |

<span class="mark"></span>
