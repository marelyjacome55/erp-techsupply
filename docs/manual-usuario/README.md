# Manual de Usuario

**ERP TechSupply Solutions**

**Equipo:** Jacome Hernández Marely y Flores Aguilar Denisse · **Grupo:** ISW-502 · **Fecha:** diciembre de 2026

> Versión en Word: [TS-Manual-Usuario.docx](TS-Manual-Usuario.docx) · Documentos relacionados: [Manual Técnico](../manual-tecnico/README.md) y [Requisitos (SRS)](../srs/README.md)

**Ir a:** [1. Introducción](#1-introducción) · [2. Primeros Pasos](#2-primeros-pasos) · [3. Seguridad](#3-seguridad) · [4. Gestión Maestra](#4-gestión-maestra) · [5. Compras](#5-compras) · [6. Inventario](#6-inventario) · [7. Ventas](#7-ventas) · [8. Contabilidad](#8-contabilidad) · [9. Recursos Humanos](#9-recursos-humanos) · [10. Reportería](#10-reportería) · [11. Precauciones y Mensajes](#11-precauciones-y-mensajes) · [12. Preguntas Frecuentes y Glosario](#12-preguntas-frecuentes-y-glosario)

## 1. Introducción

### 1.1 Propósito del manual

Este manual explica, paso a paso, cómo usar el **ERP TechSupply Solutions**. Está dirigido a las personas que trabajan con el sistema y no requiere conocimientos de informática. La instalación y la configuración se explican en el **Manual Técnico**.

### 1.2 Qué se puede hacer con el sistema

El sistema reúne en un solo lugar el trabajo de las áreas de la empresa. Los módulos están conectados: por ejemplo, al recibir una compra aumenta el inventario y se registra la deuda con el proveedor, sin capturar los datos dos veces.

<a id="tabla-1"></a>

**Tabla 1.** Módulos del sistema.

| Módulo | Para qué sirve |
|---|---|
| **Gestión Maestra** | Registrar productos, proveedores, clientes, almacenes, rutas, departamentos y empleados. En el menú aparece como Catálogos. |
| **Compras** | Solicitar, pedir, autorizar y recibir mercancía. |
| **Inventario** | Consultar existencias, registrar movimientos y hacer conteos. |
| **Ventas** | Cotizar, vender, facturar, enviar y cobrar. |
| **Contabilidad** | Consultar pólizas y estados financieros, pagar a proveedores y cerrar periodos. |
| **Recursos Humanos** | Registrar asistencia y vacaciones, y generar la nómina. |
| **Reportería** | Consultar el tablero y descargar reportes en PDF o CSV. |
| **Seguridad** | Administrar usuarios y revisar el historial de cambios. |

### 1.3 Cómo leer este manual

- Cada tarea indica **quién** puede hacerla y en qué parte del **menú** está. El administrador puede hacer todas, por lo que solo se menciona cuando la tarea es exclusiva de él.
- Los números entre paréntesis, como **(1)**, señalan el recuadro rojo con ese mismo número en la imagen.
- Las imágenes usan datos de ejemplo.
- Los campos marcados con un asterisco (*) en la pantalla son obligatorios.

## 2. Primeros Pasos

### 2.1 Qué se necesita

- Una computadora con internet y un navegador actualizado, como Chrome, Edge o Firefox.
- La dirección del sistema. En la instalación local es `http://localhost:5173`.
- Un correo y una contraseña, que entrega el administrador.

### 2.2 Entrar al sistema

1. Abre la dirección del sistema en el navegador.
2. Escribe tu **correo (1)** y tu **contraseña (2)**.
3. Presiona **Entrar (3)**.

<a id="figura-1"></a>

<p align="center">
  <img src="img/fig-01-acceso.png" alt="Pantalla de inicio de sesión" width="360"><br>
  <em><strong>Figura 1.</strong> Pantalla de inicio de sesión.</em>
</p>

Si los datos no coinciden, aparece el aviso de la Figura [2](#figura-2). Revisa el correo, las mayúsculas y vuelve a intentarlo. El sistema no tiene opción para recuperar la contraseña: si la olvidaste, pide al administrador que la restablezca.

<a id="figura-2"></a>

<p align="center">
  <img src="img/fig-02-acceso-error.png" alt="Aviso de correo o contraseña incorrectos" width="360"><br>
  <em><strong>Figura 2.</strong> Aviso de correo o contraseña incorrectos.</em>
</p>

### 2.3 Conocer la pantalla principal

- **Menú (1):** muestra las secciones disponibles para tu rol.
- **Usuario y rol (2):** indica con qué cuenta entraste.
- **Cerrar sesión (3):** úsalo siempre al terminar, sobre todo en una computadora compartida.

<a id="figura-3"></a>

<p align="center">
  <img src="img/fig-03-inicio.png" alt="Pantalla de inicio de un vendedor" width="760"><br>
  <em><strong>Figura 3.</strong> Pantalla de inicio de un vendedor.</em>
</p>

Gerentes y contadores ven aquí el **Tablero** (sección 10.1). En una pantalla pequeña, el menú se abre con el botón **☰ Menú**.

La sesión termina al cerrar la pestaña y también vence después de un tiempo. Si el sistema regresa a la pantalla de acceso, vuelve a entrar; lo que no se haya guardado se pierde.

### 2.4 Operaciones comunes en todas las pantallas

Las listas del sistema funcionan igual. La Figura [4](#figura-4) usa como ejemplo la lista de productos.

- **Buscar (1):** escribe parte del dato y la lista se actualiza sola.
- **Filtrar (2):** elige una opción, por ejemplo, solo los registros activos.
- **Ordenar (3):** haz clic en un encabezado; con otro clic se invierte el orden. No todas las columnas se pueden ordenar.
- **Crear:** usa el botón azul de la parte superior derecha.
- **Editar (4):** cambia los datos y presiona **Guardar**.
- **Ver el detalle:** en órdenes, cotizaciones, conteos, asientos y auditoría, haz clic en el renglón.
- **Cambiar de página:** usa **Anterior** y **Siguiente**, al final de la lista.

<a id="figura-4"></a>

<p align="center">
  <img src="img/fig-04-productos-busqueda.png" alt="Búsqueda, filtro y orden en una lista" width="760"><br>
  <em><strong>Figura 4.</strong> Búsqueda, filtro y orden en una lista.</em>
</p>

**Dar de baja o eliminar.** **Dar de baja** conserva el registro y su historial, pero ya no se puede usar en operaciones nuevas; para reactivarlo, edítalo y marca **Activo**. **Eliminar** lo borra, y solo funciona si ningún otro registro lo utiliza.

Si no ves un botón de los que menciona el manual, tu rol no tiene ese permiso o el registro ya no está en el estado que permite la acción.

### 2.5 Roles y permisos

Cada usuario tiene uno o más roles. La Tabla [2](#tabla-2) resume su trabajo y la Tabla [3](#tabla-3) indica el acceso a cada pantalla.

<a id="tabla-2"></a>

**Tabla 2.** Responsabilidad de cada rol.

| Rol | Qué hace en el sistema |
|---|---|
| **admin** | Administra los usuarios y puede realizar cualquier operación. |
| **comprador** | Registra proveedores y productos, atiende requisiciones y crea órdenes de compra. |
| **almacenista** | Recibe y devuelve mercancía, controla el inventario y despacha los envíos. |
| **vendedor** | Registra clientes y rutas, cotiza, vende, factura y cobra. |
| **contador** | Lleva la contabilidad, paga a proveedores, factura, cobra y cierra periodos. |
| **gerente** | Autoriza compras y vacaciones, define presupuestos y consulta los resultados. |
| **rrhh** | Registra empleados, asistencia y vacaciones, y genera la nómina. |

<a id="tabla-3"></a>

**Tabla 3.** Acceso de cada rol a las pantallas.

| Pantalla | comprador | almacenista | vendedor | contador | gerente | rrhh |
|---|---|---|---|---|---|---|
| **Tablero** | — | — | — | Consulta | Consulta | — |
| **Productos** | Opera | Opera | Consulta | Consulta | Consulta | Consulta |
| **Proveedores** | Opera | Consulta | Consulta | Consulta | Consulta | Consulta |
| **Clientes** | Consulta | Consulta | Opera | Consulta | Consulta | Consulta |
| **Almacenes** | Consulta | Opera | Consulta | Consulta | Consulta | Consulta |
| **Rutas de entrega** | Consulta | Consulta | Opera | Consulta | Consulta | Consulta |
| **Departamentos** | Consulta | Consulta | Consulta | Consulta | Consulta | Opera |
| **Empleados** | — | — | — | Consulta | Consulta | Opera |
| **Existencias y Análisis ABC** | Consulta | Consulta | Consulta | Consulta | Consulta | Consulta |
| **Movimientos** | Consulta | Opera | Consulta | Consulta | Consulta | Consulta |
| **Alertas** | Opera | Opera | Consulta | Consulta | Consulta | Consulta |
| **Conteos cíclicos** | Consulta | Opera | Consulta | Consulta | Consulta | Consulta |
| **Requisiciones** | Opera | Opera | Consulta | Consulta | Consulta | Consulta |
| **Órdenes de compra** | Opera | Opera | Consulta | Consulta | Opera | Consulta |
| **Recepciones** | Consulta | Consulta | Consulta | Consulta | Consulta | Consulta |
| **Cotizaciones** | Consulta | Consulta | Opera | Consulta | Consulta | Consulta |
| **Órdenes de venta** | Consulta | Opera | Opera | Opera | Consulta | Consulta |
| **Facturas y cobros** | Consulta | Consulta | Opera | Opera | Consulta | Consulta |
| **Cuentas por cobrar** | — | — | Consulta | Consulta | Consulta | — |
| **Asientos** | — | — | — | Opera | Consulta | — |
| **Mayor, Balanza y Estados financieros** | — | — | — | Consulta | Consulta | — |
| **Cuentas por pagar** | — | — | — | Opera | Consulta | — |
| **Plan de cuentas y Periodos** | — | — | — | Opera | Consulta | — |
| **Presupuestos** | — | — | — | Opera | Opera | — |
| **Asistencia** | — | — | — | — | Consulta | Opera |
| **Vacaciones** | — | — | — | — | Opera | Opera |
| **Nómina** | — | — | — | Consulta | Consulta | Opera |
| **Usuarios** | — | — | — | — | — | — |
| **Auditoría** | — | — | — | Consulta | Consulta | — |
| **Centro de reportes** | — | Consulta | — | Consulta | Consulta | Consulta |

**Opera** significa que el rol puede registrar o autorizar al menos una acción en esa pantalla; **Consulta**, que solo puede ver la información; y **—**, que no tiene acceso. El rol admin opera todas las pantallas y es el único que entra a **Usuarios**.

Al abrir una sección sin permiso aparece el aviso de la Figura [5](#figura-5). Si la necesitas para tu trabajo, solicita el acceso al administrador.

<a id="figura-5"></a>

<p align="center">
  <img src="img/fig-05-sin-permiso.png" alt="Aviso de una sección sin permiso" width="760"><br>
  <em><strong>Figura 5.</strong> Aviso de una sección sin permiso.</em>
</p>

## 3. Seguridad

En este módulo se dan de alta los usuarios y se revisa quién hizo cada cambio.

### 3.1 Crear un usuario

**Quién:** administrador. **Menú:** Seguridad > Usuarios.

1. Presiona **+ Nuevo usuario**.
2. Escribe el **correo (1)** con el que entrará la persona y su nombre.
3. Define una **contraseña inicial (2)** de 8 caracteres o más y entrégala por un medio seguro.
4. Marca uno o más **roles (3)**, solo los necesarios para su trabajo.
5. Presiona **Crear usuario (4)**.

<a id="figura-6"></a>

<p align="center">
  <img src="img/fig-06-usuario-nuevo.png" alt="Alta de un usuario" width="520"><br>
  <em><strong>Figura 6.</strong> Alta de un usuario.</em>
</p>

### 3.2 Cambiar roles o quitar el acceso

**Quién:** administrador. **Menú:** Seguridad > Usuarios.

1. Localiza a la persona en la lista. Puedes usar el **buscador (2)**.
2. Presiona **Editar (4)**.

<a id="figura-7"></a>

<p align="center">
  <img src="img/fig-07-usuarios.png" alt="Lista de usuarios con sus roles" width="760"><br>
  <em><strong>Figura 7.</strong> Lista de usuarios con sus roles.</em>
</p>

3. En la ventana que se abre, marca o desmarca los **roles (1)**.
4. Para quitar el acceso, desmarca **Cuenta activa (2)**. El usuario no se borra y su historial se conserva.
5. Presiona **Guardar (3)**.

<a id="figura-8"></a>

<p align="center">
  <img src="img/fig-08-usuario-editar.png" alt="Edición de roles y estado de un usuario" width="520"><br>
  <em><strong>Figura 8.</strong> Edición de roles y estado de un usuario.</em>
</p>

Por seguridad, no puedes desactivar tu propia cuenta y siempre debe quedar al menos un administrador activo.

### 3.3 Consultar la auditoría

**Quién:** gerente y contador. **Menú:** Seguridad > Auditoría.

1. Filtra por **tabla (1)**, por ejemplo, producto o factura.
2. Si lo necesitas, filtra por **acción (2)**: INSERT es un alta; UPDATE, un cambio, y DELETE, una eliminación.
3. Haz clic en el **renglón (3)** para ver el detalle.

<a id="figura-9"></a>

<p align="center">
  <img src="img/fig-09-auditoria.png" alt="Historial de cambios del sistema" width="760"><br>
  <em><strong>Figura 9.</strong> Historial de cambios del sistema.</em>
</p>

El detalle muestra los **datos del cambio (1)** y la **comparación (2)** de los valores de antes y después. La columna Usuario muestra el inicio del identificador de la cuenta, no su nombre; "Sistema" indica un cambio hecho fuera de una sesión de usuario.

<a id="figura-10"></a>

<p align="center">
  <img src="img/fig-10-auditoria-detalle.png" alt="Detalle de un cambio en la auditoría" width="700"><br>
  <em><strong>Figura 10.</strong> Detalle de un cambio en la auditoría.</em>
</p>

## 4. Gestión Maestra

Aquí se registran los datos que usan los demás módulos. Está en el menú **Catálogos**. Conviene capturarlos en este orden: departamentos y empleados; proveedores y productos; almacenes; rutas y clientes.

### 4.1 Departamentos

**Quién:** Recursos Humanos. **Menú:** Catálogos > Departamentos.

1. Para crear uno, presiona **+ Nuevo departamento (1)**, escribe el nombre y la descripción, y guarda.
2. Para corregirlo, usa **Editar (2)**.
3. Para borrarlo, usa **Eliminar (3)**. No se permite si tiene empleados o presupuestos.

<a id="figura-11"></a>

<p align="center">
  <img src="img/fig-11-departamentos.png" alt="Lista de departamentos" width="760"><br>
  <em><strong>Figura 11.</strong> Lista de departamentos.</em>
</p>

### 4.2 Empleados

**Quién:** Recursos Humanos. **Menú:** Catálogos > Empleados.

1. Presiona **+ Nuevo empleado**.
2. Escribe el **nombre (1)** y el puesto, y elige el **departamento (2)**.
3. Indica el **salario mensual (3)** y la **fecha de contrato (4)**, que define los días de vacaciones.
4. Presiona **Guardar (5)**.

<a id="figura-12"></a>

<p align="center">
  <img src="img/fig-12-empleado-nuevo.png" alt="Alta de un empleado" width="520"><br>
  <em><strong>Figura 12.</strong> Alta de un empleado.</em>
</p>

En la lista puedes **buscar (1)** por nombre o puesto y **filtrar (2)** por estado. Cuando una persona deje la empresa, usa **Dar de baja (3)**. Registrar a un empleado no le crea una cuenta: para que entre al sistema, el administrador debe crear su usuario.

<a id="figura-13"></a>

<p align="center">
  <img src="img/fig-13-empleados.png" alt="Lista de empleados" width="760"><br>
  <em><strong>Figura 13.</strong> Lista de empleados.</em>
</p>

### 4.3 Proveedores

**Quién:** comprador. **Menú:** Catálogos > Proveedores.

1. Presiona **+ Nuevo proveedor**.
2. Escribe el **nombre (1)**, que no se puede repetir.
3. En **condiciones de pago (2)**, escribe los días de crédito, por ejemplo, "30 días". El sistema usa ese número para calcular cuándo vence cada deuda.
4. Si lo deseas, califica al proveedor en **evaluación (3)**, de 1 a 5.
5. Presiona **Guardar (4)**.

<a id="figura-14"></a>

<p align="center">
  <img src="img/fig-14-proveedor-nuevo.png" alt="Alta de un proveedor" width="520"><br>
  <em><strong>Figura 14.</strong> Alta de un proveedor.</em>
</p>

Desde la lista puedes **crear (1)**, **editar (2)** y **dar de baja (3)**.

<a id="figura-15"></a>

<p align="center">
  <img src="img/fig-15-proveedores.png" alt="Lista de proveedores" width="760"><br>
  <em><strong>Figura 15.</strong> Lista de proveedores.</em>
</p>

### 4.4 Productos

**Quién:** comprador y almacenista. **Menú:** Catálogos > Productos.

1. Presiona **+ Nuevo producto**.
2. Escribe el **SKU (1)**, que es la clave única del producto, y completa el nombre, la categoría, la línea y el proveedor.
3. Indica el **precio de venta (2)**, sin IVA, y el **costo (3)**.
4. Define el **punto de reorden (4)**: cuando lo disponible sea menor que ese número, el sistema creará una alerta y una requisición.
5. Presiona **Guardar (5)**.

<a id="figura-16"></a>

<p align="center">
  <img src="img/fig-16-producto-nuevo.png" alt="Alta de un producto" width="520"><br>
  <em><strong>Figura 16.</strong> Alta de un producto.</em>
</p>

Un producto nuevo empieza sin existencias. Se agregan al recibir una compra (sección 5.4) o con un movimiento de entrada (sección 6.2).

### 4.5 Almacenes

**Quién:** almacenista. **Menú:** Catálogos > Almacenes.

1. Presiona **+ Nuevo almacén (1)**.
2. Escribe el código, la ubicación y la capacidad, y guarda. El almacén aparecerá en la **lista (2)**.

<a id="figura-17"></a>

<p align="center">
  <img src="img/fig-17-almacenes.png" alt="Lista de almacenes" width="760"><br>
  <em><strong>Figura 17.</strong> Lista de almacenes.</em>
</p>

### 4.6 Rutas de entrega

**Quién:** vendedor. **Menú:** Catálogos > Rutas de entrega.

1. Presiona **+ Nueva ruta (1)**.
2. Escribe el nombre y el transportista, y guarda. La ruta aparecerá en la **lista (2)**.

<a id="figura-18"></a>

<p align="center">
  <img src="img/fig-18-rutas.png" alt="Lista de rutas de entrega" width="760"><br>
  <em><strong>Figura 18.</strong> Lista de rutas de entrega.</em>
</p>

### 4.7 Clientes

**Quién:** vendedor. **Menú:** Catálogos > Clientes.

1. Presiona **+ Nuevo cliente**.
2. Escribe el **nombre (1)** y los datos de contacto.
3. Elige la **ruta de entrega (2)** que se usará en sus envíos.
4. Define el **límite de crédito (3)**.
5. Presiona **Guardar (4)**.

<a id="figura-19"></a>

<p align="center">
  <img src="img/fig-19-cliente-nuevo.png" alt="Alta de un cliente" width="520"><br>
  <em><strong>Figura 19.</strong> Alta de un cliente.</em>
</p>

> **Importante:** todas las ventas se validan contra el límite de crédito. Si lo dejas en 0, no podrás crear órdenes de venta para ese cliente. El límite se consulta en la **lista (2)** y se cambia con **Editar**.

<a id="figura-20"></a>

<p align="center">
  <img src="img/fig-20-clientes.png" alt="Lista de clientes con su límite de crédito" width="760"><br>
  <em><strong>Figura 20.</strong> Lista de clientes con su límite de crédito.</em>
</p>

## 5. Compras

El proceso de compra sigue este orden: requisición, orden de compra, aprobación y recepción. Si algo llega mal, se registra en la recepción o con una devolución.

<a id="tabla-4"></a>

**Tabla 4.** Estados de una orden de compra.

| Estado | Significado | Qué sigue |
|---|---|---|
| **Emitida** | Se creó y espera autorización. | El gerente la aprueba. |
| **Aprobada** | Está autorizada. | El almacén recibe la mercancía. |
| **Parcial** | Llegó solo una parte. | Recibir lo pendiente. |
| **Recibida** | Llegó todo lo pedido. | Pagar al proveedor (sección 8.1). |
| **Cancelada** | Ya no tiene efecto. | Nada. |

### 5.1 Requisiciones

**Quién:** comprador; el almacenista puede generar las automáticas. **Menú:** Compras > Requisiciones.

Una requisición avisa que hace falta comprar un producto. El sistema la crea sola cuando lo disponible baja del punto de reorden. También puedes hacerlo tú:

1. Para revisar todos los productos bajo su mínimo, presiona **Generar automáticas (1)**. El **resultado (2)** aparece en la parte superior.
2. Para pedir un producto en particular, presiona **+ Nueva requisición (3)**.
3. Si ya no hace falta, usa **Cancelar (4)**. Solo se puede mientras esté pendiente.

<a id="figura-21"></a>

<p align="center">
  <img src="img/fig-21-requisiciones.png" alt="Lista de requisiciones" width="760"><br>
  <em><strong>Figura 21.</strong> Lista de requisiciones.</em>
</p>

En la requisición manual, elige el **producto (1)**, escribe la **cantidad (2)** y presiona **Guardar (3)**. Solo puede haber una pendiente por producto.

<a id="figura-22"></a>

<p align="center">
  <img src="img/fig-22-requisicion-nueva.png" alt="Requisición manual" width="520"><br>
  <em><strong>Figura 22.</strong> Requisición manual.</em>
</p>

La requisición es un aviso y no se convierte sola en una orden. Después de crear la orden de compra, cancela la requisición para que no se pida dos veces.

### 5.2 Crear una orden de compra

**Quién:** comprador. **Menú:** Compras > Órdenes de compra.

1. Presiona **+ Nueva orden**.
2. Elige el **proveedor (1)**.
3. Agrega el **producto, la cantidad y el precio (2)**. Si dejas vacío el precio, se usa el último de ese proveedor o el costo del producto.
4. Para pedir otro producto, usa **+ Agregar renglón (3)**.
5. Presiona **Crear orden (4)**.

<a id="figura-23"></a>

<p align="center">
  <img src="img/fig-23-orden-compra-nueva.png" alt="Nueva orden de compra" width="700"><br>
  <em><strong>Figura 23.</strong> Nueva orden de compra.</em>
</p>

En la lista puedes **crear (1)** otra orden, **filtrar por estado (2)** y hacer clic en un **renglón (3)** para ver su detalle.

<a id="figura-24"></a>

<p align="center">
  <img src="img/fig-24-ordenes-compra.png" alt="Lista de órdenes de compra" width="760"><br>
  <em><strong>Figura 24.</strong> Lista de órdenes de compra.</em>
</p>

El comprador puede cancelar una orden emitida o aprobada desde su detalle, siempre que no tenga recepciones.

### 5.3 Aprobar una orden de compra

**Quién:** gerente. **Menú:** Compras > Órdenes de compra.

1. Haz clic en la orden con estado **Emitida**.
2. Revisa el **proveedor, el total (1)** y los productos.
3. Presiona **Aprobar (2)**.

<a id="figura-25"></a>

<p align="center">
  <img src="img/fig-25-orden-compra-aprobar.png" alt="Aprobación de una orden de compra" width="700"><br>
  <em><strong>Figura 25.</strong> Aprobación de una orden de compra.</em>
</p>

### 5.4 Recibir mercancía

**Quién:** almacenista y comprador. **Menú:** Compras > Órdenes de compra.

1. Abre la orden aprobada o parcial y presiona **Registrar recepción**.
2. Elige el **almacén que recibe (1)**.
3. Escribe la **cantidad recibida (2)** de cada producto. Si algo no llegó, escribe 0.
4. Elige la **condición (3)** y agrega observaciones si hace falta.
5. Presiona **Registrar (4)**.

<a id="figura-26"></a>

<p align="center">
  <img src="img/fig-26-recepcion.png" alt="Registro de una recepción" width="700"><br>
  <em><strong>Figura 26.</strong> Registro de una recepción.</em>
</p>

<a id="tabla-5"></a>

**Tabla 5.** Condición de la mercancía recibida.

| Condición | Qué hace el sistema |
|---|---|
| **Bueno** | La suma al inventario y registra la deuda con el proveedor. |
| **Dañado (se rechaza)** | No la suma al inventario ni la cobra, y la cantidad sigue pendiente de recibir. |
| **Precio distinto** | La acepta y la suma al inventario, pero marca la recepción con diferencias para revisarla. |

Si falta mercancía, la orden queda como **Parcial (1)** y la tabla muestra lo **pedido, recibido y pendiente (2)**. Cuando llegue el resto, usa otra vez **Registrar recepción (4)**.

<a id="figura-27"></a>

<p align="center">
  <img src="img/fig-27-orden-compra-parcial.png" alt="Orden con una recepción parcial" width="700"><br>
  <em><strong>Figura 27.</strong> Orden con una recepción parcial.</em>
</p>

### 5.5 Devolver mercancía al proveedor

**Quién:** almacenista y comprador. **Menú:** Compras > Órdenes de compra.

1. Abre la orden y, en la sección Recepciones, presiona **Devolver** junto al producto (recuadro 3 de la Figura [27](#figura-27)).
2. Escribe la **cantidad (1)**, sin pasar del máximo indicado.
3. Escribe el **motivo (2)**, que es obligatorio.
4. Presiona **Registrar devolución (3)**.

<a id="figura-28"></a>

<p align="center">
  <img src="img/fig-28-devolucion.png" alt="Devolución al proveedor" width="520"><br>
  <em><strong>Figura 28.</strong> Devolución al proveedor.</em>
</p>

La devolución reduce el inventario y la deuda con el proveedor. No es necesaria para lo que se marcó como dañado, porque nunca entró al inventario.

### 5.6 Consultar recepciones

**Quién:** todos los roles. **Menú:** Compras > Recepciones.

Usa el **filtro (1)** para ver solo las conformes o las que tuvieron diferencias. La **lista (2)** muestra la fecha, el almacén y las observaciones.

<a id="figura-29"></a>

<p align="center">
  <img src="img/fig-29-recepciones.png" alt="Lista de recepciones" width="760"><br>
  <em><strong>Figura 29.</strong> Lista de recepciones.</em>
</p>

## 6. Inventario

El inventario cambia solo al recibir compras, devolver mercancía y despachar ventas. En este módulo se consulta y se corrige.

### 6.1 Consultar existencias

**Quién:** todos los roles. **Menú:** Inventario > Existencias.

- Busca el producto por **SKU o nombre (1)**.
- Elige un **almacén (2)** o consulta todos.
- Marca **Solo bajo mínimo (3)** para ver lo que falta comprar.
- En cada **renglón (4)**, la existencia es lo que hay en el almacén; lo apartado está comprometido en ventas, y lo disponible es lo que aún se puede vender.

<a id="figura-30"></a>

<p align="center">
  <img src="img/fig-30-existencias.png" alt="Existencias por producto" width="760"><br>
  <em><strong>Figura 30.</strong> Existencias por producto.</em>
</p>

### 6.2 Registrar un movimiento o ajuste

**Quién:** almacenista. **Menú:** Inventario > Movimientos.

1. Presiona **+ Registrar movimiento** y elige el producto y el almacén.
2. Selecciona el **tipo (1)**: entrada, salida, ajuste (+) para sumar o ajuste (−) para restar.
3. Escribe la **cantidad (2)**.
4. Escribe la **referencia o motivo (3)**. En los ajustes es obligatorio, con 5 caracteres o más.
5. Presiona **Guardar (4)**.

<a id="figura-31"></a>

<p align="center">
  <img src="img/fig-31-movimiento-nuevo.png" alt="Registro de un movimiento de inventario" width="520"><br>
  <em><strong>Figura 31.</strong> Registro de un movimiento de inventario.</em>
</p>

> **Importante:** no registres aquí las compras ni las ventas, porque se contarían dos veces. Usa los movimientos para existencias iniciales, mermas y correcciones.

La lista es un **historial (2)** que no se edita ni se borra; se puede **filtrar por tipo (1)**. Si te equivocaste, registra un ajuste contrario.

<a id="figura-32"></a>

<p align="center">
  <img src="img/fig-32-movimientos.png" alt="Historial de movimientos" width="760"><br>
  <em><strong>Figura 32.</strong> Historial de movimientos.</em>
</p>

El sistema no permite sacar más de lo que hay. En ese caso muestra **Stock insuficiente (1)** y no guarda el movimiento.

<a id="figura-33"></a>

<p align="center">
  <img src="img/fig-33-error-stock.png" alt="Aviso de existencia insuficiente" width="520"><br>
  <em><strong>Figura 33.</strong> Aviso de existencia insuficiente.</em>
</p>

### 6.3 Hacer un conteo cíclico

**Quién:** almacenista. **Menú:** Inventario > Conteos cíclicos.

1. Cuenta físicamente los productos y presiona **+ Nuevo conteo**.
2. Elige el **almacén (1)**.
3. Agrega cada **producto y la cantidad contada (2)**.
4. Presiona **Registrar conteo (3)**.

<a id="figura-34"></a>

<p align="center">
  <img src="img/fig-34-conteo-nuevo.png" alt="Nuevo conteo cíclico" width="700"><br>
  <em><strong>Figura 34.</strong> Nuevo conteo cíclico.</em>
</p>

Después, haz clic en el conteo para ver la **comparación (1)** entre la cantidad del sistema (teórico) y la contada. Verifica las diferencias y presiona **Aplicar diferencias como ajustes (2)**. **Este paso corrige el inventario y no se puede deshacer.**

<a id="figura-35"></a>

<p align="center">
  <img src="img/fig-35-conteo-aplicar.png" alt="Diferencias de un conteo" width="700"><br>
  <em><strong>Figura 35.</strong> Diferencias de un conteo.</em>
</p>

### 6.4 Atender alertas

**Quién:** almacenista y comprador. **Menú:** Inventario > Alertas.

Cada alerta indica que un producto bajó de su punto de reorden. **Filtra (1)** las pendientes y, cuando ya te ocupaste de una, presiona **Marcar atendida (2)**. Si el producto vuelve a tener suficiente existencia, la alerta se cierra sola.

<a id="figura-36"></a>

<p align="center">
  <img src="img/fig-36-alertas.png" alt="Alertas de existencia baja" width="760"><br>
  <em><strong>Figura 36.</strong> Alertas de existencia baja.</em>
</p>

### 6.5 Análisis ABC y rotación

**Quién:** todos los roles. **Menú:** Inventario > Análisis ABC.

Escribe el **periodo en días (1)**, de 1 a 730, y consulta la **clase (2)** de cada producto. La clase A agrupa los productos que concentran la mayor parte del valor consumido, cerca del 80 %; la B, los intermedios, y la C, los de menor valor. Conviene vigilar con más cuidado los de clase A.

<a id="figura-37"></a>

<p align="center">
  <img src="img/fig-37-analisis-abc.png" alt="Análisis ABC y rotación de inventario" width="760"><br>
  <em><strong>Figura 37.</strong> Análisis ABC y rotación de inventario.</em>
</p>

## 7. Ventas

El proceso de venta sigue este orden: cotización (opcional), orden de venta, factura, envío, despacho y entrega. El cobro puede registrarse en cualquier momento después de facturar, completo o en partes.

<a id="tabla-6"></a>

**Tabla 6.** Estados de una orden de venta.

| Estado | Significado | Qué sigue |
|---|---|---|
| **Confirmada** | Se apartó el inventario y se validó el crédito. | Facturar o cancelar. |
| **Facturada** | Ya tiene factura. | Preparar y despachar el envío. |
| **Enviada** | La mercancía salió del almacén. | Confirmar la entrega. |
| **Entregada** | El cliente la recibió. | Cobrar lo pendiente. |
| **Cancelada** | Se liberó el inventario apartado. | Nada. |

### 7.1 Crear una cotización

**Quién:** vendedor. **Menú:** Ventas > Cotizaciones.

1. Presiona **+ Nueva cotización**.
2. Elige el **cliente (1)** y la **vigencia (2)**. El sistema propone 15 días.
3. Agrega los **productos (3)**. Si dejas vacío el precio, se usa el de lista. El IVA se calcula solo.
4. Presiona **Crear (4)**.

<a id="figura-38"></a>

<p align="center">
  <img src="img/fig-38-cotizacion-nueva.png" alt="Nueva cotización" width="700"><br>
  <em><strong>Figura 38.</strong> Nueva cotización.</em>
</p>

La cotización no aparta inventario ni valida el crédito. En la lista, **Marcar vencidas (1)** actualiza las que pasaron su fecha. También puedes **filtrar por estado (2)** y hacer clic en un **renglón (3)** para ver el detalle.

<a id="figura-39"></a>

<p align="center">
  <img src="img/fig-39-cotizaciones.png" alt="Lista de cotizaciones" width="760"><br>
  <em><strong>Figura 39.</strong> Lista de cotizaciones.</em>
</p>

### 7.2 Convertir una cotización en orden de venta

**Quién:** vendedor. **Menú:** Ventas > Cotizaciones.

1. Haz clic en una cotización abierta y vigente.
2. Revisa los productos y los **totales (1)**.
3. Presiona **Convertir en orden de venta (2)** y confirma.

<a id="figura-40"></a>

<p align="center">
  <img src="img/fig-40-cotizacion-detalle.png" alt="Detalle de una cotización" width="700"><br>
  <em><strong>Figura 40.</strong> Detalle de una cotización.</em>
</p>

### 7.3 Crear una orden de venta directa

**Quién:** vendedor. **Menú:** Ventas > Órdenes de venta.

1. Presiona **+ Nueva orden**.
2. Elige el **cliente (1)** y revisa su **crédito disponible (3)**.
3. Elige el **vendedor (2)** que recibirá la comisión, si la lista está disponible.
4. Agrega los **productos (4)**. El descuento es un importe en pesos por renglón, no un porcentaje.
5. Presiona **Crear (5)**.

<a id="figura-41"></a>

<p align="center">
  <img src="img/fig-41-orden-venta-nueva.png" alt="Nueva orden de venta" width="700"><br>
  <em><strong>Figura 41.</strong> Nueva orden de venta.</em>
</p>

**Comisiones:** la lista de vendedores solo aparece para quien también puede consultar empleados, como el administrador. Si la orden se crea sin vendedor o viene de una cotización, su comisión no se suma a ninguna nómina. Para asignarla, pide al administrador que cree la orden directamente.

Si la venta supera el **crédito disponible (1)**, el sistema muestra un **aviso (2)** y no crea la orden. El cliente debe pagar parte de su adeudo, o se debe revisar su límite de crédito.

<a id="figura-42"></a>

<p align="center">
  <img src="img/fig-42-error-credito.png" alt="Aviso de límite de crédito excedido" width="760"><br>
  <em><strong>Figura 42.</strong> Aviso de límite de crédito excedido.</em>
</p>

En la lista puedes **crear (1)**, **filtrar por estado (2)** y abrir una **orden (3)**. El resto del proceso se hace desde su detalle.

<a id="figura-43"></a>

<p align="center">
  <img src="img/fig-43-ordenes-venta.png" alt="Lista de órdenes de venta" width="760"><br>
  <em><strong>Figura 43.</strong> Lista de órdenes de venta.</em>
</p>

### 7.4 Facturar una orden

**Quién:** vendedor y contador. **Menú:** Ventas > Órdenes de venta.

1. Abre una orden **confirmada (1)** y revisa sus datos.
2. Presiona **Facturar (2)**.

<a id="figura-44"></a>

<p align="center">
  <img src="img/fig-44-orden-venta-detalle.png" alt="Orden de venta confirmada" width="700"><br>
  <em><strong>Figura 44.</strong> Orden de venta confirmada.</em>
</p>

3. Lee el **aviso (1)** y confirma con **Facturar (2)**.

<a id="figura-45"></a>

<p align="center">
  <img src="img/fig-45-facturar.png" alt="Confirmación de la factura" width="520"><br>
  <em><strong>Figura 45.</strong> Confirmación de la factura.</em>
</p>

> **Importante:** una orden facturada ya no se puede cancelar desde el sistema. Si hay un error, usa **Cancelar orden** (recuadro 3 de la Figura [44](#figura-44)) antes de facturar. La factura es un registro interno y no incluye el timbrado fiscal ante el SAT.

### 7.5 Enviar y entregar

**Quién:** almacenista y vendedor; solo el almacenista despacha. **Menú:** Ventas > Órdenes de venta.

1. Abre la orden facturada y presiona **Preparar envío**.
2. Elige la **ruta (1)**; si la dejas vacía, se usa la del cliente. Escribe la **guía de rastreo (2)**, si existe.
3. Presiona **Crear envío (3)**.

<a id="figura-46"></a>

<p align="center">
  <img src="img/fig-46-envio-preparar.png" alt="Preparación del envío" width="520"><br>
  <em><strong>Figura 46.</strong> Preparación del envío.</em>
</p>

Cuando la mercancía salga, el almacenista abre la orden, revisa los **datos del envío (1)** y presiona **Despachar (2)**. En ese momento se descuenta el inventario.

<a id="figura-47"></a>

<p align="center">
  <img src="img/fig-47-envio-despachar.png" alt="Despacho de un envío" width="700"><br>
  <em><strong>Figura 47.</strong> Despacho de un envío.</em>
</p>

Cuando el cliente reciba el pedido, con el envío **en camino (1)**, presiona **Marcar entregado (2)**.

<a id="figura-48"></a>

<p align="center">
  <img src="img/fig-48-envio-entregar.png" alt="Confirmación de la entrega" width="700"><br>
  <em><strong>Figura 48.</strong> Confirmación de la entrega.</em>
</p>

### 7.6 Cobrar una factura

**Quién:** vendedor y contador. **Menú:** Ventas > Facturas y cobros.

1. **Filtra (1)** las facturas pendientes y revisa su **saldo (2)**.
2. Presiona **Registrar pago (3)**.

<a id="figura-49"></a>

<p align="center">
  <img src="img/fig-49-facturas.png" alt="Facturas y su saldo" width="760"><br>
  <em><strong>Figura 49.</strong> Facturas y su saldo.</em>
</p>

3. Escribe el **monto (1)**, completo o parcial. Debajo aparece el **saldo pendiente (2)**.
4. Elige el **medio de pago (3)**: efectivo, transferencia o tarjeta.
5. Presiona **Registrar pago (4)**.

<a id="figura-50"></a>

<p align="center">
  <img src="img/fig-50-cobro.png" alt="Registro de un cobro" width="520"><br>
  <em><strong>Figura 50.</strong> Registro de un cobro.</em>
</p>

Si el monto es mayor que el saldo, aparece el **aviso (1)** de la Figura [51](#figura-51) y no se guarda. Revisa bien el importe: un cobro registrado no se puede borrar.

<a id="figura-51"></a>

<p align="center">
  <img src="img/fig-51-error-pago.png" alt="Aviso de un pago mayor al saldo" width="520"><br>
  <em><strong>Figura 51.</strong> Aviso de un pago mayor al saldo.</em>
</p>

### 7.7 Consultar las cuentas por cobrar

**Quién:** vendedor, contador y gerente. **Menú:** Ventas > Cuentas por cobrar.

Las **tarjetas (1)** muestran el total y lo agrupan según los días transcurridos desde la factura: 0-30, 31-60, 61-90 y más de 90. La **lista (2)** indica las facturas pendientes.

<a id="figura-52"></a>

<p align="center">
  <img src="img/fig-52-cuentas-por-cobrar.png" alt="Cuentas por cobrar y antigüedad de saldos" width="760"><br>
  <em><strong>Figura 52.</strong> Cuentas por cobrar y antigüedad de saldos.</em>
</p>

## 8. Contabilidad

La mayoría de las pólizas se crean solas al recibir compras, facturar, despachar, cobrar, pagar y generar la nómina. El gerente puede consultar este módulo; salvo en los presupuestos, quien registra es el contador.

### 8.1 Pagar a un proveedor

**Quién:** contador. **Menú:** Contabilidad > Cuentas por pagar.

1. **Filtra (1)** las cuentas vencidas o vigentes y revisa la columna **Vence (2)**.
2. Presiona **Pagar (3)**.

<a id="figura-53"></a>

<p align="center">
  <img src="img/fig-53-cuentas-por-pagar.png" alt="Cuentas por pagar" width="760"><br>
  <em><strong>Figura 53.</strong> Cuentas por pagar.</em>
</p>

3. Escribe el **monto (1)**, completo o parcial, sin pasar del saldo.
4. Elige el **medio de pago (2)**.
5. Presiona **Registrar pago (3)**.

<a id="figura-54"></a>

<p align="center">
  <img src="img/fig-54-pago-proveedor.png" alt="Registro de un pago a proveedor" width="520"><br>
  <em><strong>Figura 54.</strong> Registro de un pago a proveedor.</em>
</p>

El sistema solo registra el pago. La transferencia o la entrega del dinero se hace por fuera.

### 8.2 Consultar asientos

**Quién:** contador y gerente. **Menú:** Contabilidad > Asientos.

**Busca (1)** por número, descripción o referencia, como el folio de una factura, y haz clic en un **renglón (3)** para ver su detalle. El botón **(2)** sirve para registrar un asiento manual.

<a id="figura-55"></a>

<p align="center">
  <img src="img/fig-55-asientos.png" alt="Lista de asientos contables" width="760"><br>
  <em><strong>Figura 55.</strong> Lista de asientos contables.</em>
</p>

El detalle muestra los **datos generales (1)** y las **cuentas afectadas (2)**.

<a id="figura-56"></a>

<p align="center">
  <img src="img/fig-56-asiento-detalle.png" alt="Detalle de un asiento" width="700"><br>
  <em><strong>Figura 56.</strong> Detalle de un asiento.</em>
</p>

### 8.3 Registrar un asiento manual

**Quién:** contador. **Menú:** Contabilidad > Asientos.

1. Presiona **+ Asiento manual**.
2. Escribe la **descripción (1)** y revisa la fecha, que no puede ser futura.
3. Agrega las **cuentas (2)** con su importe en debe o en haber, nunca en ambos en el mismo renglón.
4. Comprueba que aparezca **Cuadra (3)**. El botón se activa solo cuando ambas sumas son iguales.
5. Presiona **Registrar (4)**.

<a id="figura-57"></a>

<p align="center">
  <img src="img/fig-57-asiento-manual.png" alt="Registro de un asiento manual" width="700"><br>
  <em><strong>Figura 57.</strong> Registro de un asiento manual.</em>
</p>

Un asiento no se edita ni se borra. Para corregirlo, registra otro con los importes invertidos.

### 8.4 Libro mayor

**Quién:** contador y gerente. **Menú:** Contabilidad > Libro mayor.

Elige la **cuenta (1)** y, si lo necesitas, el **rango de fechas (2)**. Al final aparece el **saldo (3)**.

<a id="figura-58"></a>

<p align="center">
  <img src="img/fig-58-libro-mayor.png" alt="Libro mayor de una cuenta" width="760"><br>
  <em><strong>Figura 58.</strong> Libro mayor de una cuenta.</em>
</p>

### 8.5 Balanza de comprobación

**Quién:** contador y gerente. **Menú:** Contabilidad > Balanza.

El **aviso (1)** confirma si el debe es igual al haber, y los **totales (2)** muestran ambas sumas. Puedes elegir un rango de fechas y usar **Descargar PDF (3)**.

<a id="figura-59"></a>

<p align="center">
  <img src="img/fig-59-balanza.png" alt="Balanza de comprobación" width="760"><br>
  <em><strong>Figura 59.</strong> Balanza de comprobación.</em>
</p>

### 8.6 Estados financieros

**Quién:** contador y gerente. **Menú:** Contabilidad > Estados financieros.

Elige el **rango de fechas (1)** para el estado de resultados. El **resumen (2)** muestra los ingresos, los gastos y la utilidad, e indica si el balance cuadra. Más abajo está el detalle por cuenta.

<a id="figura-60"></a>

<p align="center">
  <img src="img/fig-60-estados-financieros.png" alt="Estado de resultados y balance general" width="760"><br>
  <em><strong>Figura 60.</strong> Estado de resultados y balance general.</em>
</p>

### 8.7 Plan de cuentas

**Quién:** contador. **Menú:** Contabilidad > Plan de cuentas.

1. Para agregar una cuenta, presiona **+ Nueva cuenta (1)** y escribe el código (de 3 a 10 dígitos), el nombre, el tipo, la naturaleza y el nivel.
2. Para localizar cuentas, **filtra por tipo (2)**.
3. Para corregir una, usa **Editar (3)**. Evita cambiar las cuentas iniciales, porque el sistema las usa en las pólizas automáticas.

<a id="figura-61"></a>

<p align="center">
  <img src="img/fig-61-plan-cuentas.png" alt="Plan de cuentas" width="760"><br>
  <em><strong>Figura 61.</strong> Plan de cuentas.</em>
</p>

### 8.8 Presupuestos

**Quién:** contador y gerente. **Menú:** Contabilidad > Presupuestos.

1. Presiona **+ Nuevo presupuesto (1)**.
2. Elige el departamento, el año y el monto, y guarda. Aparecerá en la **lista (2)**.

<a id="figura-62"></a>

<p align="center">
  <img src="img/fig-62-presupuestos.png" alt="Presupuesto anual por departamento" width="760"><br>
  <em><strong>Figura 62.</strong> Presupuesto anual por departamento.</em>
</p>

### 8.9 Cerrar un periodo

**Quién:** contador. **Menú:** Contabilidad > Periodos.

1. Comprueba que el mes esté completo: facturas, cobros, pagos, nómina y balanza cuadrada.
2. Presiona **Cerrar periodo** en el renglón del mes.
3. Lee la **advertencia (1)** y confirma con **Cerrar periodo (2)**.

<a id="figura-63"></a>

<p align="center">
  <img src="img/fig-63-periodo-cerrar.png" alt="Confirmación del cierre de un periodo" width="520"><br>
  <em><strong>Figura 63.</strong> Confirmación del cierre de un periodo.</em>
</p>

> **Advertencia:** el sistema no permite reabrir un periodo. Si cierras el mes en curso, se bloquean las operaciones que generan pólizas con fecha de ese mes, como recibir compras, facturar, despachar, cobrar y pagar.

## 9. Recursos Humanos

Los empleados se registran en **Catálogos > Empleados** (sección 4.2).

### 9.1 Registrar la asistencia

**Quién:** Recursos Humanos. **Menú:** Recursos humanos > Asistencia.

1. En la pestaña **Registro diario (1)**, presiona **+ Registrar asistencia (2)**.

<a id="figura-64"></a>

<p align="center">
  <img src="img/fig-64-asistencia.png" alt="Registro diario de asistencia" width="760"><br>
  <em><strong>Figura 64.</strong> Registro diario de asistencia.</em>
</p>

2. Elige el **empleado (1)** y la **fecha (2)**, que no puede ser futura.
3. Selecciona el **estado (3)**: presente, falta o retardo.
4. Presiona **Guardar (4)**.

<a id="figura-65"></a>

<p align="center">
  <img src="img/fig-65-asistencia-nueva.png" alt="Alta de una asistencia" width="520"><br>
  <em><strong>Figura 65.</strong> Alta de una asistencia.</em>
</p>

Cada falta descuenta un día de sueldo en la nómina; los retardos no descuentan. En la pestaña **Resumen mensual**, elige el **mes (1)** para ver los **totales por empleado (2)**.

<a id="figura-66"></a>

<p align="center">
  <img src="img/fig-66-asistencia-resumen.png" alt="Resumen mensual de asistencia" width="760"><br>
  <em><strong>Figura 66.</strong> Resumen mensual de asistencia.</em>
</p>

### 9.2 Solicitar vacaciones

**Quién:** Recursos Humanos. **Menú:** Recursos humanos > Vacaciones.

1. Presiona **Consultar saldo**, elige al **empleado (1)** y revisa sus **días disponibles (2)**.

<a id="figura-67"></a>

<p align="center">
  <img src="img/fig-67-vacaciones-saldo.png" alt="Saldo de vacaciones de un empleado" width="520"><br>
  <em><strong>Figura 67.</strong> Saldo de vacaciones de un empleado.</em>
</p>

2. Cierra la ventana y presiona **+ Solicitar vacaciones**.
3. Elige al **empleado (1)**, el **primer día (2)** y el **último día (3)**, dentro del mismo año.
4. Presiona **Solicitar (4)**.

<a id="figura-68"></a>

<p align="center">
  <img src="img/fig-68-vacaciones-nueva.png" alt="Solicitud de vacaciones" width="520"><br>
  <em><strong>Figura 68.</strong> Solicitud de vacaciones.</em>
</p>

Se cuentan solo los días de lunes a viernes. El sistema rechaza las fechas pasadas, las que se enciman con otra solicitud y las que superan el saldo.

### 9.3 Aprobar vacaciones

**Quién:** gerente y Recursos Humanos. **Menú:** Recursos humanos > Vacaciones.

1. Revisa el empleado y las fechas en el **renglón (1)**.
2. Presiona **Aprobar (2)**.

<a id="figura-69"></a>

<p align="center">
  <img src="img/fig-69-vacaciones-aprobar.png" alt="Aprobación de vacaciones" width="760"><br>
  <em><strong>Figura 69.</strong> Aprobación de vacaciones.</em>
</p>

Recursos Humanos puede cancelar una solicitud mientras esté pendiente; una ya aprobada no se puede cancelar.

### 9.4 Generar la nómina

**Quién:** Recursos Humanos. **Menú:** Recursos humanos > Nómina.

1. Elige el **mes (1)**.
2. Revisa los **totales (2)** y el **desglose por empleado (3)**. Es una vista previa y todavía no se guarda.
3. Si hay un error, corrige primero la asistencia o el salario.
4. Presiona **Generar nómina (4)**.

<a id="figura-70"></a>

<p align="center">
  <img src="img/fig-70-nomina.png" alt="Vista previa de la nómina" width="760"><br>
  <em><strong>Figura 70.</strong> Vista previa de la nómina.</em>
</p>

5. Lee el **aviso (1)** y confirma con **Generar (2)**.

<a id="figura-71"></a>

<p align="center">
  <img src="img/fig-71-nomina-generar.png" alt="Confirmación de la nómina" width="520"><br>
  <em><strong>Figura 71.</strong> Confirmación de la nómina.</em>
</p>

> **Importante:** la nómina de cada empleado se genera una sola vez por mes y no se puede corregir después. Hazlo al final del mes, cuando la asistencia y las ventas estén completas.

El neto se obtiene así: sueldo, menos faltas, más comisiones (2 % de las ventas sin IVA ya facturadas), menos una retención general del 10 %. Esa retención es una simplificación del proyecto y no sustituye el cálculo real de ISR e IMSS.

En la pestaña **Historial** puedes **buscar por empleado (1)** y ver las **nóminas generadas (2)**.

<a id="figura-72"></a>

<p align="center">
  <img src="img/fig-72-nomina-historial.png" alt="Historial de nómina" width="760"><br>
  <em><strong>Figura 72.</strong> Historial de nómina.</em>
</p>

## 10. Reportería

### 10.1 Consultar el tablero

**Quién:** gerente y contador. **Menú:** General > Tablero.

Al entrar al sistema, el tablero muestra los **indicadores del mes (1)**, la **cantidad de órdenes por estado (2)** y los **productos con mejor resultado (3)**. La utilidad incluye la nómina, por lo que puede ser negativa aunque haya ventas.

<a id="figura-73"></a>

<p align="center">
  <img src="img/fig-73-tablero.png" alt="Tablero de indicadores" width="760"><br>
  <em><strong>Figura 73.</strong> Tablero de indicadores.</em>
</p>

### 10.2 Descargar un reporte

**Quién:** según la Tabla [7](#tabla-7). **Menú:** Reportes > Centro de reportes.

1. Localiza el **reporte (1)** y elige las fechas, los días o el mes, si los pide.
2. Presiona **Descargar PDF (2)** para imprimir o compartir, o **Descargar CSV (3)** para abrirlo en Excel.

<a id="figura-74"></a>

<p align="center">
  <img src="img/fig-74-reportes.png" alt="Centro de reportes" width="760"><br>
  <em><strong>Figura 74.</strong> Centro de reportes.</em>
</p>

<a id="tabla-7"></a>

**Tabla 7.** Reportes disponibles.

| Reporte | Contenido | Roles |
|---|---|---|
| **Rotación de inventario y ABC** | Salidas, valor, rotación y clase de cada producto. | gerente, contador y almacenista |
| **Rentabilidad por producto** | Ingresos, costo, utilidad y margen. | gerente y contador |
| **Cuentas por cobrar** | Facturas pendientes y su antigüedad. | gerente y contador |
| **Balanza de comprobación** | Debe, haber y saldo por cuenta. | gerente y contador |
| **Nómina del mes** | Sueldo, comisiones, descuentos y neto. | rrhh, gerente y contador |

Cada persona ve solo los reportes de su rol. El archivo se guarda en la carpeta de descargas del navegador.

<a id="figura-75"></a>

<p align="center">
  <img src="img/fig-75-reporte-pdf.png" alt="Ejemplo de un reporte en PDF" width="600"><br>
  <em><strong>Figura 75.</strong> Ejemplo de un reporte en PDF.</em>
</p>

## 11. Precauciones y Mensajes

### 11.1 Acciones que no se pueden deshacer

Antes de confirmar una de estas acciones, revisa los datos con calma.

<a id="tabla-8"></a>

**Tabla 8.** Acciones sin opción para deshacer.

| Acción | Qué hacer si hubo un error |
|---|---|
| **Registrar un movimiento** | Registrar un ajuste contrario. |
| **Aplicar un conteo** | Hacer un conteo nuevo. |
| **Recibir mercancía** | Registrar una devolución al proveedor. |
| **Facturar una orden** | El sistema no permite cancelar la factura. Avisar al contador. |
| **Despachar o entregar un envío** | Avisar al almacenista y al contador para corregir con un ajuste de inventario y un asiento. |
| **Registrar un cobro o un pago** | Avisar al contador. No registrar otro para compensar. |
| **Registrar un asiento** | Registrar otro con los importes invertidos. |
| **Generar la nómina** | El sistema no permite corregirla. Avisar al contador. |
| **Aprobar vacaciones** | No se pueden cancelar. Avisar al administrador. |
| **Cerrar un periodo** | No se puede reabrir desde el sistema. Avisar al administrador. |

### 11.2 Mensajes frecuentes

<a id="tabla-9"></a>

**Tabla 9.** Mensajes del sistema y su solución.

| Mensaje | Qué significa | Qué hacer |
|---|---|---|
| **Correo o contraseña incorrectos** | Algún dato no coincide. | Escribirlo de nuevo o pedir ayuda al administrador. |
| **Tu usuario no está registrado o está inactivo en el ERP** | La cuenta fue desactivada o no se ha dado de alta. | Avisar al administrador. |
| **No hay conexión con el servidor** | El sistema está apagado o no hay internet. | Revisar la conexión y avisar al administrador. |
| **Registro duplicado** | Ya existe un registro con ese nombre, clave o código. | Buscarlo en la lista, incluso entre los dados de baja. |
| **No se puede eliminar: otros registros dependen de éste** | El registro está en uso. | Conservarlo. Si la pantalla lo permite, darlo de baja. |
| **Stock insuficiente** | No hay existencia disponible suficiente en un solo almacén. | Consultar Existencias y reducir la cantidad o comprar más. |
| **Límite de crédito excedido** | El adeudo más esta venta supera el límite. | Cobrar parte del adeudo o revisar el límite del cliente. |
| **La cotización está vencida** | Pasó su fecha de vigencia. | Crear una nueva. |
| **El pago excede el saldo pendiente** | El monto es mayor que la deuda. | Escribir el saldo indicado o una cantidad menor. |
| **Periodo cerrado o fecha fuera del periodo** | El mes contable ya se cerró. | Consultar al contador. |

## 12. Preguntas Frecuentes y Glosario

### 12.1 Preguntas frecuentes

**¿Cómo cambio mi contraseña?** El sistema no tiene esa opción. Pide al administrador que la restablezca.

**¿Por qué no encuentro un botón?** Tu rol no tiene ese permiso o el registro ya avanzó de estado. Por ejemplo, **Facturar** solo aparece en órdenes confirmadas.

**¿Por qué un producto tiene existencia, pero no lo puedo vender?** Parte puede estar apartada para otras ventas o repartida en varios almacenes. Cada renglón de la orden se surte desde un solo almacén; si necesitas juntar piezas de varios almacenes, crea una orden por cada parte.

**¿Puedo modificar una orden ya creada?** No. Cancélala, si su estado lo permite, y crea otra.

**¿Puedo cobrar antes de entregar?** Sí. El cobro está disponible desde que se factura.

**¿Puedo vender a un cliente que paga de contado?** Sí, pero necesita un límite de crédito igual o mayor al total de la venta, con IVA. Después de facturar, registra el cobro.

**¿Se puede usar en el teléfono?** Sí, desde el navegador, si el sistema está disponible en la red. En la instalación local se usa en la misma computadora.

### 12.2 Glosario

<a id="tabla-10"></a>

**Tabla 10.** Términos usados en el sistema.

| Término | Significado |
|---|---|
| **Apartado** | Mercancía comprometida en una orden de venta que todavía no sale del almacén. |
| **Asiento o póliza** | Registro contable de una operación. |
| **Conteo cíclico** | Revisión física de algunos productos para compararlos con el sistema. |
| **CSV** | Archivo de datos que se abre en Excel. |
| **Debe y haber** | Las dos columnas de un asiento. Sus sumas siempre deben ser iguales. |
| **Disponible** | Existencia menos lo apartado. |
| **Folio** | Número único de un documento, como OC-2026-00001. |
| **Punto de reorden** | Cantidad mínima deseada. Debajo de ella, el sistema avisa que hay que comprar. |
| **Remisión** | Documento que acompaña un envío. |
| **Requisición** | Aviso de que hace falta comprar un producto. |
| **Rol** | Conjunto de permisos de un usuario. |
| **Rotación** | Relación entre lo que salió en un periodo y lo que hay en existencia. |
| **SKU** | Clave única de un producto. |
