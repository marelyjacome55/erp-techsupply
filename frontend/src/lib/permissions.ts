/** Control de acceso por roles (misma regla que el backend: el administrador siempre pasa). */
export const ADMIN = 'admin'

export function canAccess(roles: readonly string[], allowed?: readonly string[]): boolean {
  if (!allowed || allowed.length === 0) return true
  if (roles.includes(ADMIN)) return true
  return allowed.some((r) => roles.includes(r))
}

export interface ItemMenu { to: string; label: string; roles?: string[] }
export interface GrupoMenu { titulo: string; items: ItemMenu[] }

const GERENCIA = ['gerente', 'contador']

export const MENU: GrupoMenu[] = [
  { titulo: 'General', items: [{ to: '/', label: 'Tablero' }] },
  {
    titulo: 'Catálogos',
    items: [
      { to: '/catalogos/productos', label: 'Productos' },
      { to: '/catalogos/proveedores', label: 'Proveedores' },
      { to: '/catalogos/clientes', label: 'Clientes' },
      { to: '/catalogos/almacenes', label: 'Almacenes' },
      { to: '/catalogos/rutas-entrega', label: 'Rutas de entrega' },
      { to: '/catalogos/departamentos', label: 'Departamentos' },
      { to: '/catalogos/empleados', label: 'Empleados', roles: ['rrhh', 'gerente', 'contador'] },
    ],
  },
  {
    titulo: 'Inventario',
    items: [
      { to: '/inventario/existencias', label: 'Existencias' },
      { to: '/inventario/movimientos', label: 'Movimientos' },
      { to: '/inventario/alertas', label: 'Alertas' },
      { to: '/inventario/conteos', label: 'Conteos cíclicos' },
      { to: '/inventario/analisis', label: 'Análisis ABC' },
    ],
  },
  {
    titulo: 'Compras',
    items: [
      { to: '/compras/requisiciones', label: 'Requisiciones' },
      { to: '/compras/ordenes', label: 'Órdenes de compra' },
      { to: '/compras/recepciones', label: 'Recepciones' },
    ],
  },
  {
    titulo: 'Ventas',
    items: [
      { to: '/ventas/cotizaciones', label: 'Cotizaciones' },
      { to: '/ventas/ordenes', label: 'Órdenes de venta' },
      { to: '/ventas/facturas', label: 'Facturas y cobros' },
      { to: '/ventas/cuentas-por-cobrar', label: 'Cuentas por cobrar', roles: ['vendedor', ...GERENCIA] },
    ],
  },
  {
    titulo: 'Contabilidad',
    items: [
      { to: '/contabilidad/asientos', label: 'Asientos', roles: GERENCIA },
      { to: '/contabilidad/mayor', label: 'Libro mayor', roles: GERENCIA },
      { to: '/contabilidad/balanza', label: 'Balanza', roles: GERENCIA },
      { to: '/contabilidad/estados', label: 'Estados financieros', roles: GERENCIA },
      { to: '/contabilidad/cuentas-por-pagar', label: 'Cuentas por pagar', roles: GERENCIA },
      { to: '/contabilidad/cuentas', label: 'Plan de cuentas', roles: GERENCIA },
      { to: '/contabilidad/periodos', label: 'Periodos', roles: GERENCIA },
      { to: '/contabilidad/presupuestos', label: 'Presupuestos', roles: GERENCIA },
    ],
  },
  {
    titulo: 'Recursos humanos',
    items: [
      { to: '/rrhh/asistencia', label: 'Asistencia', roles: ['rrhh', 'gerente'] },
      { to: '/rrhh/vacaciones', label: 'Vacaciones', roles: ['rrhh', 'gerente'] },
      { to: '/rrhh/nomina', label: 'Nómina', roles: ['rrhh', ...GERENCIA] },
    ],
  },
  {
    titulo: 'Seguridad',
    items: [
      { to: '/seguridad/usuarios', label: 'Usuarios', roles: ['admin'] },
      { to: '/seguridad/auditoria', label: 'Auditoría', roles: GERENCIA },
    ],
  },
  { titulo: 'Reportes', items: [{ to: '/reportes', label: 'Centro de reportes', roles: ['rrhh', 'almacenista', ...GERENCIA] }] },
]

export function menuPara(roles: readonly string[]): GrupoMenu[] {
  return MENU.map((g) => ({ ...g, items: g.items.filter((i) => canAccess(roles, i.roles)) })).filter((g) => g.items.length > 0)
}
