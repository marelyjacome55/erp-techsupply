/** Cliente HTTP del ERP: agrega la sesión, traduce errores y centraliza la dirección del backend. */
export const API_URL = ((import.meta.env.VITE_API_URL as string | undefined) ?? 'http://127.0.0.1:8000').replace(/\/$/, '')
const API = `${API_URL}/api/v1`

export class ApiError extends Error {
  status: number
  constructor(status: number, message: string) {
    super(message)
    this.status = status
  }
}

export type Params = Record<string, string | number | boolean | null | undefined>
export interface Page<T> { items: T[]; total: number; limit: number; offset: number }

export function buildQuery(params?: Params): string {
  if (!params) return ''
  const q = new URLSearchParams()
  for (const [k, v] of Object.entries(params)) {
    if (v === undefined || v === null || v === '') continue
    q.set(k, String(v))
  }
  const s = q.toString()
  return s ? `?${s}` : ''
}

const TRADUCCIONES: Record<string, (ctx: Record<string, unknown>) => string> = {
  missing: () => 'es obligatorio',
  greater_than: (c) => `debe ser mayor que ${c.gt}`,
  greater_than_equal: (c) => `debe ser al menos ${c.ge}`,
  less_than_equal: (c) => `no puede pasar de ${c.le}`,
  string_too_short: (c) => `necesita al menos ${c.min_length} caracteres`,
  string_too_long: (c) => `admite máximo ${c.max_length} caracteres`,
  string_pattern_mismatch: () => 'tiene un formato inválido',
  uuid_parsing: () => 'debe elegirse de la lista',
  int_parsing: () => 'debe ser un número entero',
  decimal_parsing: () => 'debe ser un importe válido',
  date_from_datetime_parsing: () => 'debe ser una fecha válida',
  date_parsing: () => 'debe ser una fecha válida',
  extra_forbidden: () => 'no es un campo permitido',
}

/** Convierte la respuesta de error de FastAPI en un texto que el usuario entienda. */
export function mensajeDeError(body: unknown, status: number): string {
  const detail = (body as { detail?: unknown } | null)?.detail
  if (typeof detail === 'string') return detail
  if (Array.isArray(detail)) {
    return detail
      .map((e: { loc?: unknown[]; msg?: string; type?: string; ctx?: Record<string, unknown> }) => {
        const campo = (e.loc ?? []).filter((x) => x !== 'body' && typeof x === 'string').pop()
        const texto = e.type && TRANSLATIONS_HAS(e.type) ? TRADUCCIONES[e.type](e.ctx ?? {}) : (e.msg ?? 'valor inválido').replace(/^Value error, /, '')
        return campo ? `${campo}: ${texto}` : texto
      })
      .join('. ')
  }
  if (status === 401) return 'Tu sesión terminó. Inicia sesión de nuevo.'
  if (status === 403) return 'No tienes permiso para realizar esta acción.'
  if (status === 404) return 'No se encontró el registro.'
  if (status >= 500) return 'Error del servidor. Intenta de nuevo en un momento.'
  return 'No se pudo completar la operación.'
}
const TRANSLATIONS_HAS = (t: string) => Object.prototype.hasOwnProperty.call(TRADUCCIONES, t)

let obtenerToken: () => string | null = () => null
let alExpirar: () => void = () => undefined
export function configurarSesion(getToken: () => string | null, onExpire: () => void) {
  obtenerToken = getToken
  alExpirar = onExpire
}

interface Opciones { params?: Params; body?: unknown; blob?: boolean }

async function pedir<T>(method: string, path: string, { params, body, blob }: Opciones = {}): Promise<T> {
  const headers: Record<string, string> = {}
  const token = obtenerToken()
  if (token) headers.Authorization = `Bearer ${token}`
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  let res: Response
  try {
    res = await fetch(`${API}${path}${buildQuery(params)}`, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) })
  } catch {
    throw new ApiError(0, 'No hay conexión con el servidor. Verifica que el backend esté encendido.')
  }
  if (!res.ok) {
    let cuerpo: unknown = null
    try { cuerpo = await res.json() } catch { /* sin cuerpo */ }
    if (res.status === 401) alExpirar()
    throw new ApiError(res.status, mensajeDeError(cuerpo, res.status))
  }
  if (res.status === 204) return undefined as T
  return (blob ? await res.blob() : await res.json()) as T
}

export const api = {
  get: <T>(path: string, params?: Params) => pedir<T>('GET', path, { params }),
  post: <T>(path: string, body?: unknown) => pedir<T>('POST', path, { body }),
  patch: <T>(path: string, body?: unknown) => pedir<T>('PATCH', path, { body }),
  del: (path: string) => pedir<void>('DELETE', path),
  blob: (path: string, params?: Params) => pedir<Blob>('GET', path, { params, blob: true }),
}

/** Inicia sesión con correo y contraseña (el backend consulta a Supabase). Devuelve el token. */
export async function iniciarSesion(email: string, password: string): Promise<string> {
  let res: Response
  try {
    res = await fetch(`${API_URL}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: new URLSearchParams({ username: email, password }),
    })
  } catch {
    throw new ApiError(0, 'No hay conexión con el servidor. Verifica que el backend esté encendido.')
  }
  if (!res.ok) {
    let cuerpo: unknown = null
    try { cuerpo = await res.json() } catch { /* sin cuerpo */ }
    const detalle = (cuerpo as { detail?: unknown } | null)?.detail
    throw new ApiError(res.status, res.status === 400 || res.status === 401
      ? 'Correo o contraseña incorrectos.'
      : typeof detalle === 'string' ? detalle : 'No se pudo iniciar sesión.')
  }
  return ((await res.json()) as { access_token: string }).access_token
}

/** Descarga un archivo que exige sesión (CSV/PDF) usando el token. */
export async function descargar(path: string, params: Params, nombre: string) {
  const blob = await api.blob(path, params)
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = nombre
  document.body.appendChild(a)
  a.click()
  a.remove()
  URL.revokeObjectURL(url)
}
