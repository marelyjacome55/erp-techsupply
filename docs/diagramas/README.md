# Diagramas

Diagramas finales del **ERP TechSupply Solutions**, ordenados según las vistas 4+1. Los números coinciden con las figuras del [Documento de Arquitectura (SAD)](../sad/README.md), donde se explica cada uno.

Cada diagrama está en **PNG**, para verlo o insertarlo en un documento, y en **SVG**, para ampliarlo o editarlo sin perder calidad.

## Arquitectura general

Las capas del sistema y los componentes que comparten.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 1 | Arquitectura en capas del ERP y componentes reutilizables | [PNG](0-arquitectura-general/01-capas.png) · [SVG](0-arquitectura-general/01-capas.svg) |

## Vista lógica

Organización interna del sistema y clases de cada módulo.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 2 | Organización del ERP en paquetes | [PNG](1-vista-logica/02-paquetes.png) · [SVG](1-vista-logica/02-paquetes.svg) |
| 3 | Dependencias entre los módulos del backend | [PNG](1-vista-logica/03-dependencias-modulos.png) · [SVG](1-vista-logica/03-dependencias-modulos.svg) |
| 4 | Mapa general de clases del dominio | [PNG](1-vista-logica/clases/04-clases-general.png) · [SVG](1-vista-logica/clases/04-clases-general.svg) |
| 5 | Clases del módulo de Gestión Maestra | [PNG](1-vista-logica/clases/05-clases-maestra.png) · [SVG](1-vista-logica/clases/05-clases-maestra.svg) |
| 6 | Clases del módulo de Compras | [PNG](1-vista-logica/clases/06-clases-compras.png) · [SVG](1-vista-logica/clases/06-clases-compras.svg) |
| 7 | Clases del módulo de Inventario | [PNG](1-vista-logica/clases/07-clases-inventario.png) · [SVG](1-vista-logica/clases/07-clases-inventario.svg) |
| 8 | Clases del módulo de Ventas | [PNG](1-vista-logica/clases/08-clases-ventas.png) · [SVG](1-vista-logica/clases/08-clases-ventas.svg) |
| 9 | Clases del módulo de Contabilidad | [PNG](1-vista-logica/clases/09-clases-contabilidad.png) · [SVG](1-vista-logica/clases/09-clases-contabilidad.svg) |
| 10 | Clases del módulo de Recursos Humanos | [PNG](1-vista-logica/clases/10-clases-rrhh.png) · [SVG](1-vista-logica/clases/10-clases-rrhh.svg) |
| 11 | Clases del módulo de Seguridad | [PNG](1-vista-logica/clases/11-clases-seguridad.png) · [SVG](1-vista-logica/clases/11-clases-seguridad.svg) |

## Vista de procesos

Diagramas de secuencia: el orden en que ocurre cada operación.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 12 | Secuencia de inicio de sesión y validación del token | [PNG](2-vista-procesos/12-secuencia-inicio-sesion.png) · [SVG](2-vista-procesos/12-secuencia-inicio-sesion.svg) |
| 13 | Secuencia de compra: de la requisición a la orden aprobada | [PNG](2-vista-procesos/13-secuencia-compra-orden.png) · [SVG](2-vista-procesos/13-secuencia-compra-orden.svg) |
| 14 | Secuencia de compra: recepción de mercancía y cuenta por pagar | [PNG](2-vista-procesos/14-secuencia-compra-recepcion.png) · [SVG](2-vista-procesos/14-secuencia-compra-recepcion.svg) |
| 15 | Secuencia de venta: de la cotización a la orden con stock apartado | [PNG](2-vista-procesos/15-secuencia-venta-orden.png) · [SVG](2-vista-procesos/15-secuencia-venta-orden.svg) |
| 16 | Secuencia de venta: facturación y cobro | [PNG](2-vista-procesos/16-secuencia-venta-factura-cobro.png) · [SVG](2-vista-procesos/16-secuencia-venta-factura-cobro.svg) |
| 17 | Secuencia de venta: preparación, despacho y entrega | [PNG](2-vista-procesos/17-secuencia-venta-envio.png) · [SVG](2-vista-procesos/17-secuencia-venta-envio.svg) |
| 18 | Secuencia de generación de la nómina mensual | [PNG](2-vista-procesos/18-secuencia-nomina.png) · [SVG](2-vista-procesos/18-secuencia-nomina.svg) |

## Vista de implementación

Componentes del sistema y sus interfaces.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 19 | Componentes del sistema y sus interfaces | [PNG](3-vista-implementacion/19-componentes.png) · [SVG](3-vista-implementacion/19-componentes.svg) |

## Vista de despliegue

Dónde se ejecuta cada parte. Solo el despliegue local está implementado.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 20 | Despliegue local del ERP (implementación real) | [PNG](4-vista-despliegue/20-despliegue-local.png) · [SVG](4-vista-despliegue/20-despliegue-local.svg) |
| 21 | Despliegue propuesto del ERP en producción (no implementado) | [PNG](4-vista-despliegue/21-despliegue-propuesto.png) · [SVG](4-vista-despliegue/21-despliegue-propuesto.svg) |

## Vista de escenarios

Casos de uso por módulo y actor.

| Fig. | Diagrama | Archivos |
|:---:|---|---|
| 22 | Vista general de los casos de uso del ERP | [PNG](5-vista-escenarios/22-casos-uso-general.png) · [SVG](5-vista-escenarios/22-casos-uso-general.svg) |
| 23 | Casos de uso de Seguridad y Gestión Maestra | [PNG](5-vista-escenarios/23-casos-uso-seguridad-maestra.png) · [SVG](5-vista-escenarios/23-casos-uso-seguridad-maestra.svg) |
| 24 | Casos de uso de Compras e Inventario | [PNG](5-vista-escenarios/24-casos-uso-compras-inventario.png) · [SVG](5-vista-escenarios/24-casos-uso-compras-inventario.svg) |
| 25 | Casos de uso de Ventas | [PNG](5-vista-escenarios/25-casos-uso-ventas.png) · [SVG](5-vista-escenarios/25-casos-uso-ventas.svg) |
| 26 | Casos de uso de Contabilidad | [PNG](5-vista-escenarios/26-casos-uso-contabilidad.png) · [SVG](5-vista-escenarios/26-casos-uso-contabilidad.svg) |
| 27 | Casos de uso de Recursos Humanos y Reportería | [PNG](5-vista-escenarios/27-casos-uso-rrhh-reporteria.png) · [SVG](5-vista-escenarios/27-casos-uso-rrhh-reporteria.svg) |
