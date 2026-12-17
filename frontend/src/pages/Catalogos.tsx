import { useParams } from 'react-router-dom'
import { Badge } from '../components/ui'
import { Ref } from '../components/Ref'
import { ResourcePage, type FiltroUI } from '../components/ResourcePage'
import type { Column } from '../components/DataTable'
import { dinero } from '../lib/format'
import type { Field, LookupName } from '../lib/form'
import { Alert } from '../components/ui'

const activo: Column = { key: 'activo', header: 'Estado', render: (r) => <Badge tono={r.activo ? 'verde' : 'gris'} texto={r.activo ? 'Activo' : 'Baja'} /> }
const FILTRO_ACTIVO: FiltroUI = { name: 'activo', label: 'Estado', options: [{ value: 'true', label: 'Activos' }, { value: 'false', label: 'De baja' }] }
const ref = (de: LookupName, campo: string) => (r: Record<string, unknown>) => <Ref de={de} id={r[campo]} />
const remoto = (name: string, label: string, de: LookupName, required = false): Field => ({ name, label, type: 'remote', required, ref: de })

interface Config { title: string; subtitle: string; path: string; writeRoles: string[]; columns: Column[]; fields: Field[]; filtros?: FiltroUI[]; defaultSort: string; deleteText?: string; createText: string; placeholder: string }

const CONFIG: Record<string, Config> = {
  productos: {
    title: 'Productos', subtitle: 'Catálogo de productos con precio, costo y punto de reorden', path: '/productos', writeRoles: ['comprador', 'almacenista'],
    defaultSort: 'sku', createText: '+ Nuevo producto', placeholder: 'Buscar por SKU, nombre o código de barras', deleteText: 'Dar de baja', filtros: [FILTRO_ACTIVO],
    columns: [
      { key: 'sku', header: 'SKU', sort: 'sku' }, { key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'categoria', header: 'Categoría', sort: 'categoria' },
      { key: 'precio', header: 'Precio', numeric: true, sort: 'precio', render: (r) => dinero(r.precio) },
      { key: 'costo', header: 'Costo', numeric: true, sort: 'costo', render: (r) => dinero(r.costo) },
      { key: 'punto_reorden', header: 'Reorden', numeric: true }, activo,
    ],
    fields: [
      { name: 'sku', label: 'SKU', type: 'text', required: true }, { name: 'codigo_barras', label: 'Código de barras', type: 'text' },
      { name: 'nombre', label: 'Nombre', type: 'text', required: true, full: true },
      { name: 'categoria', label: 'Categoría', type: 'text', required: true }, { name: 'linea', label: 'Línea', type: 'text', required: true },
      remoto('proveedor_id', 'Proveedor', 'proveedor'),
      { name: 'precio', label: 'Precio de venta', type: 'money', required: true, min: 0 }, { name: 'costo', label: 'Costo', type: 'money', required: true, min: 0 },
      { name: 'punto_reorden', label: 'Punto de reorden', type: 'number', required: true, min: 0, defaultValue: '0', help: 'Con existencia menor a esto se genera una alerta' },
      { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
    ],
  },
  proveedores: {
    title: 'Proveedores', subtitle: 'Empresas a las que se compra', path: '/proveedores', writeRoles: ['comprador'], defaultSort: 'nombre',
    createText: '+ Nuevo proveedor', placeholder: 'Buscar por nombre o contacto', deleteText: 'Dar de baja', filtros: [FILTRO_ACTIVO],
    columns: [
      { key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'contacto', header: 'Contacto' }, { key: 'condiciones_pago', header: 'Condiciones de pago' },
      { key: 'evaluacion', header: 'Evaluación', numeric: true, sort: 'evaluacion', render: (r) => (r.evaluacion ? `${r.evaluacion} / 5` : '—') }, activo,
    ],
    fields: [
      { name: 'nombre', label: 'Nombre', type: 'text', required: true, full: true }, { name: 'contacto', label: 'Contacto', type: 'text' },
      { name: 'direccion', label: 'Dirección', type: 'text' },
      { name: 'condiciones_pago', label: 'Condiciones de pago', type: 'text', placeholder: '30 días', help: 'El número de días define el vencimiento de las cuentas por pagar' },
      { name: 'evaluacion', label: 'Evaluación (1 a 5)', type: 'number', min: 1, max: 5 }, { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
    ],
  },
  clientes: {
    title: 'Clientes', subtitle: 'Clientes con su límite de crédito', path: '/clientes', writeRoles: ['vendedor'], defaultSort: 'nombre',
    createText: '+ Nuevo cliente', placeholder: 'Buscar por nombre o contacto', deleteText: 'Dar de baja', filtros: [FILTRO_ACTIVO],
    columns: [
      { key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'contacto', header: 'Contacto' }, { key: 'zona_entrega', header: 'Zona' },
      { key: 'ruta_id', header: 'Ruta', render: ref('ruta', 'ruta_id') },
      { key: 'limite_credito', header: 'Límite de crédito', numeric: true, sort: 'limite_credito', render: (r) => dinero(r.limite_credito) }, activo,
    ],
    fields: [
      { name: 'nombre', label: 'Nombre', type: 'text', required: true, full: true }, { name: 'contacto', label: 'Contacto', type: 'text' },
      { name: 'direccion', label: 'Dirección', type: 'text' }, { name: 'zona_entrega', label: 'Zona de entrega', type: 'text' },
      remoto('ruta_id', 'Ruta de entrega', 'ruta'),
      { name: 'limite_credito', label: 'Límite de crédito', type: 'money', required: true, min: 0, defaultValue: '0', help: '0 = el cliente no tiene crédito' },
      { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
    ],
  },
  almacenes: {
    title: 'Almacenes', subtitle: 'Bodegas donde se guarda el inventario', path: '/almacenes', writeRoles: ['almacenista'], defaultSort: 'codigo',
    createText: '+ Nuevo almacén', placeholder: 'Buscar por código o ubicación', deleteText: 'Eliminar',
    columns: [{ key: 'codigo', header: 'Código', sort: 'codigo' }, { key: 'ubicacion', header: 'Ubicación' }, { key: 'capacidad', header: 'Capacidad', numeric: true, sort: 'capacidad' }],
    fields: [
      { name: 'codigo', label: 'Código', type: 'text', required: true }, { name: 'ubicacion', label: 'Ubicación', type: 'text', required: true },
      { name: 'capacidad', label: 'Capacidad (unidades)', type: 'number', min: 1 },
    ],
  },
  'rutas-entrega': {
    title: 'Rutas de entrega', subtitle: 'Rutas y transportistas', path: '/rutas-entrega', writeRoles: ['vendedor'], defaultSort: 'nombre',
    createText: '+ Nueva ruta', placeholder: 'Buscar por nombre o transportista', deleteText: 'Eliminar',
    columns: [{ key: 'nombre', header: 'Ruta', sort: 'nombre' }, { key: 'transportista', header: 'Transportista' }],
    fields: [{ name: 'nombre', label: 'Nombre', type: 'text', required: true }, { name: 'transportista', label: 'Transportista', type: 'text' }],
  },
  departamentos: {
    title: 'Departamentos', subtitle: 'Áreas de la empresa', path: '/departamentos', writeRoles: ['rrhh'], defaultSort: 'nombre',
    createText: '+ Nuevo departamento', placeholder: 'Buscar por nombre', deleteText: 'Eliminar',
    columns: [{ key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'descripcion', header: 'Descripción' }],
    fields: [{ name: 'nombre', label: 'Nombre', type: 'text', required: true }, { name: 'descripcion', label: 'Descripción', type: 'text', full: true }],
  },
  empleados: {
    title: 'Empleados', subtitle: 'Personal de la empresa (datos sensibles: solo RR. HH., gerencia y contabilidad)', path: '/empleados', writeRoles: ['rrhh'],
    defaultSort: 'nombre', createText: '+ Nuevo empleado', placeholder: 'Buscar por nombre o puesto', deleteText: 'Dar de baja', filtros: [FILTRO_ACTIVO],
    columns: [
      { key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'puesto', header: 'Puesto', sort: 'puesto' },
      { key: 'departamento_id', header: 'Departamento', render: ref('departamento', 'departamento_id') },
      { key: 'salario', header: 'Salario mensual', numeric: true, sort: 'salario', render: (r) => dinero(r.salario) }, activo,
    ],
    fields: [
      { name: 'nombre', label: 'Nombre', type: 'text', required: true, full: true }, { name: 'puesto', label: 'Puesto', type: 'text', required: true },
      remoto('departamento_id', 'Departamento', 'departamento', true),
      { name: 'salario', label: 'Salario mensual', type: 'money', required: true, min: 0 }, { name: 'fecha_contrato', label: 'Fecha de contrato', type: 'date', help: 'Define la antigüedad para las vacaciones' },
      { name: 'datos_personales', label: 'Datos personales', type: 'textarea' }, { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
    ],
  },
}

export default function Catalogos({ tipo: fijo }: { tipo?: string }) {
  const { tipo: deRuta = '' } = useParams()
  const tipo = fijo ?? deRuta
  const c = CONFIG[tipo]
  if (!c) return <Alert>Catálogo no encontrado.</Alert>
  return <ResourcePage key={tipo} title={c.title} subtitle={c.subtitle} path={c.path} columns={c.columns} fields={c.fields} writeRoles={c.writeRoles}
    defaultSort={c.defaultSort} createText={c.createText} deleteText={c.deleteText} filtros={c.filtros} searchPlaceholder={c.placeholder} />
}
