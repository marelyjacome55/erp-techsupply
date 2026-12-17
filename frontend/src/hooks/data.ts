import { useCallback, useEffect, useRef, useState } from 'react'
import { api, type Page, type Params } from '../lib/api'
import { LOOKUPS, type LookupName, type Row } from '../lib/form'
import { useToast } from '../components/ui'

/** Carga un recurso con estado de carga/error y opción de recargar. */
export function useFetch<T>(path: string | null, params?: Params) {
  const [data, setData] = useState<T | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [loading, setLoading] = useState(path !== null)
  const [tick, setTick] = useState(0)
  const clave = JSON.stringify([path, params])
  useEffect(() => {
    if (path === null) { setLoading(false); return }
    let vigente = true
    setLoading(true)
    api.get<T>(path, params)
      .then((d) => { if (vigente) { setData(d); setError(null) } })
      .catch((e: Error) => { if (vigente) setError(e.message) })
      .finally(() => { if (vigente) setLoading(false) })
    return () => { vigente = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [clave, tick])
  const reload = useCallback(() => setTick((t) => t + 1), [])
  return { data, error, loading, reload }
}

/** Lista paginada con búsqueda, orden y filtros (usada por todas las pantallas de listado). */
export function usePaged<T = Row>(path: string, opts: { limit?: number; sort?: string; filtros?: Params } = {}) {
  const limit = opts.limit ?? 15
  const [q, setQ] = useState('')
  const [sort, setSort] = useState(opts.sort ?? '')
  const [offset, setOffset] = useState(0)
  const filtroClave = JSON.stringify(opts.filtros ?? {})
  useEffect(() => { setOffset(0) }, [q, filtroClave, sort])
  const params: Params = { q, sort, limit, offset, ...(opts.filtros ?? {}) }
  const { data, error, loading, reload } = useFetch<Page<T>>(path, params)
  const alternarOrden = (campo: string) => setSort((s) => (s === campo ? `-${campo}` : campo))
  return { items: data?.items ?? [], total: data?.total ?? 0, limit, offset, setOffset, q, setQ, sort, alternarOrden, error, loading, reload }
}

// ---------- catálogos para listas desplegables (con caché de sesión) ----------
const cache = new Map<string, Promise<Row[]>>()

function cargarLookup(nombre: LookupName): Promise<Row[]> {
  const def = LOOKUPS[nombre]
  const params: Record<string, string> = { limit: '100', ...(('params' in def ? def.params : undefined) ?? {}) }
  const clave = nombre + JSON.stringify(params)
  let p = cache.get(clave)
  if (!p) {
    p = api.get<Page<Row>>(def.path, params).then((r) => r.items)
    p.catch(() => cache.delete(clave))
    cache.set(clave, p)
  }
  return p
}

export function limpiarCacheLookups() { cache.clear() }

export function useLookup(nombre: LookupName) {
  const [rows, setRows] = useState<Row[]>([])
  const [cargando, setCargando] = useState(true)
  useEffect(() => {
    let vigente = true
    cargarLookup(nombre).then((r) => { if (vigente) setRows(r) }).catch(() => undefined).finally(() => { if (vigente) setCargando(false) })
    return () => { vigente = false }
  }, [nombre])
  const label = LOOKUPS[nombre].label
  const opciones = rows.map((r) => ({ value: String(r.id), label: label(r) }))
  const mapa = new Map(rows.map((r) => [String(r.id), r]))
  return { rows, opciones, mapa, cargando, nombreDe: (id: unknown) => (id && mapa.get(String(id)) ? label(mapa.get(String(id))!) : '—') }
}

/** Ejecuta una acción del usuario avisando del resultado y evitando doble clic. */
export function useAccion() {
  const avisar = useToast()
  const [ocupado, setOcupado] = useState(false)
  const enCurso = useRef(false)
  const ejecutar = useCallback(async <T,>(fn: () => Promise<T>, exito?: string): Promise<T | undefined> => {
    if (enCurso.current) return undefined
    enCurso.current = true
    setOcupado(true)
    try {
      const r = await fn()
      if (exito) avisar(exito, 'ok')
      return r
    } catch (e) {
      avisar((e as Error).message, 'error')
      return undefined
    } finally {
      enCurso.current = false
      setOcupado(false)
    }
  }, [avisar])
  return { ocupado, ejecutar }
}
