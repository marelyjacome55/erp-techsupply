/** Definición de campos de formulario y construcción del cuerpo (payload) que espera la API. */
export type Row = Record<string, any> // eslint-disable-line @typescript-eslint/no-explicit-any

export type FieldType = 'text' | 'textarea' | 'number' | 'money' | 'date' | 'month' | 'select' | 'remote' | 'checkbox'

export interface Lookup {
  path: string
  label: (row: Row) => string
  params?: Record<string, string>
}

export interface Field {
  name: string
  label: string
  type: FieldType
  required?: boolean
  options?: { value: string; label: string }[]
  /** Catálogo del que se llena la lista (tipo 'remote') */
  ref?: LookupName
  min?: number
  max?: number
  help?: string
  placeholder?: string
  defaultValue?: string | boolean
  full?: boolean
  onlyCreate?: boolean
}

export const LOOKUPS = {
  producto: { path: '/productos', label: (r: Row) => `${r.sku} · ${r.nombre}`, params: { activo: 'true' } },
  proveedor: { path: '/proveedores', label: (r: Row) => r.nombre, params: { activo: 'true' } },
  cliente: { path: '/clientes', label: (r: Row) => r.nombre, params: { activo: 'true' } },
  almacen: { path: '/almacenes', label: (r: Row) => `${r.codigo} · ${r.ubicacion}` },
  ruta: { path: '/rutas-entrega', label: (r: Row) => r.nombre },
  departamento: { path: '/departamentos', label: (r: Row) => r.nombre },
  empleado: { path: '/empleados', label: (r: Row) => `${r.nombre} (${r.puesto})`, params: { activo: 'true' } },
} satisfies Record<string, Lookup>

export type LookupName = keyof typeof LOOKUPS

export function valoresIniciales(fields: Field[], row?: Row | null): Record<string, string | boolean> {
  const v: Record<string, string | boolean> = {}
  for (const f of fields) {
    const actual = row?.[f.name]
    if (f.type === 'checkbox') v[f.name] = row ? Boolean(actual) : Boolean(f.defaultValue ?? false)
    else if (actual !== undefined && actual !== null) v[f.name] = String(actual)
    else v[f.name] = row ? '' : String(f.defaultValue ?? '')
  }
  return v
}

/** Valida los campos obligatorios y rangos; devuelve un error por campo. */
export function validar(fields: Field[], values: Record<string, string | boolean>, editando: boolean): Record<string, string> {
  const errores: Record<string, string> = {}
  for (const f of fields) {
    if (editando && f.onlyCreate) continue
    const v = values[f.name]
    if (f.type === 'checkbox') continue
    const texto = String(v ?? '').trim()
    if (f.required && texto === '') { errores[f.name] = 'Este campo es obligatorio'; continue }
    if (texto === '') continue
    if (f.type === 'number' || f.type === 'money') {
      const n = Number(texto)
      if (!Number.isFinite(n)) errores[f.name] = 'Escribe un número válido'
      else if (f.min !== undefined && n < f.min) errores[f.name] = `Debe ser al menos ${f.min}`
      else if (f.max !== undefined && n > f.max) errores[f.name] = `No puede pasar de ${f.max}`
      else if (f.type === 'number' && !Number.isInteger(n)) errores[f.name] = 'Debe ser un número entero'
      else if (f.type === 'money' && !/^\d+(\.\d{1,2})?$/.test(texto)) errores[f.name] = 'Usa hasta 2 decimales'
    }
  }
  return errores
}

export function construirPayload(fields: Field[], values: Record<string, string | boolean>, editando: boolean): Row {
  const out: Row = {}
  for (const f of fields) {
    if (editando && f.onlyCreate) continue
    const v = values[f.name]
    if (f.type === 'checkbox') { out[f.name] = Boolean(v); continue }
    const texto = String(v ?? '').trim()
    if (texto === '') { out[f.name] = f.required ? undefined : null; continue }
    if (f.type === 'number') out[f.name] = Number(texto)
    else if (f.type === 'money') out[f.name] = texto // se envía como texto para no perder centavos
    else out[f.name] = texto
  }
  return out
}
