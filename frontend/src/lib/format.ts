/** Formatos de presentación (importes, fechas, estados). */
const moneda = new Intl.NumberFormat('es-MX', { style: 'currency', currency: 'MXN' })
const numero = new Intl.NumberFormat('es-MX')

export function dinero(v: unknown): string {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  return Number.isFinite(n) ? moneda.format(n) : '—'
}

export function entero(v: unknown): string {
  if (v === null || v === undefined || v === '') return '—'
  const n = Number(v)
  return Number.isFinite(n) ? numero.format(n) : '—'
}

/** '2026-12-16' → '16/12/2026' (sin convertir zonas horarias); un timestamp se muestra con su hora local. */
export function fecha(v: unknown): string {
  if (typeof v !== 'string' || !v) return '—'
  const solo = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v)
  if (solo) return `${solo[3]}/${solo[2]}/${solo[1]}`
  const d = new Date(v)
  if (Number.isNaN(d.getTime())) return v
  return d.toLocaleString('es-MX', { dateStyle: 'short', timeStyle: 'short' })
}

export function hoyISO(): string {
  const d = new Date()
  const mes = String(d.getMonth() + 1).padStart(2, '0')
  const dia = String(d.getDate()).padStart(2, '0')
  return `${d.getFullYear()}-${mes}-${dia}`
}

export function mesActual(): string {
  return hoyISO().slice(0, 7)
}

export type Tono = 'verde' | 'rojo' | 'ambar' | 'azul' | 'gris'

const TONOS: Record<string, Tono> = {
  // órdenes de compra y venta
  emitida: 'azul', aprobada: 'azul', parcial: 'ambar', recibida: 'verde', cancelada: 'rojo',
  confirmada: 'azul', facturada: 'ambar', enviada: 'ambar', entregada: 'verde',
  // otros documentos
  abierta: 'azul', aceptada: 'verde', vencida: 'rojo', pendiente: 'ambar', atendida: 'verde',
  preparado: 'azul', en_camino: 'ambar', entregado: 'verde', conforme: 'verde', con_diferencias: 'ambar',
  abierto: 'azul', aplicado: 'verde', presente: 'verde', falta: 'rojo', retardo: 'ambar',
  bueno: 'verde', danado: 'rojo', precio_distinto: 'ambar',
  A: 'rojo', B: 'ambar', C: 'gris',
}

export function tonoDe(estado: string): Tono {
  return TONOS[estado] ?? 'gris'
}

export function etiqueta(estado: string): string {
  const e = estado.replace(/_/g, ' ')
  return e.charAt(0).toUpperCase() + e.slice(1)
}
