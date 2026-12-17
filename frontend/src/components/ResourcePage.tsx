import { useState, type ReactNode } from 'react'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import type { Field, Row } from '../lib/form'
import { limpiarCacheLookups, useAccion, usePaged } from '../hooks/data'
import { DataTable, type Column } from './DataTable'
import { FormModal } from './FormModal'
import { Pagination } from './Pagination'
import { SearchInput } from './SearchInput'
import { Alert, ConfirmDialog, PageHeader } from './ui'

export interface FiltroUI { name: string; label: string; options: { value: string; label: string }[] }

export interface ResourcePageProps {
  title: string
  subtitle?: string
  path: string
  columns: Column[]
  /** Si se define, se habilita crear/editar con este formulario */
  fields?: Field[]
  writeRoles?: string[]
  searchPlaceholder?: string
  noSearch?: boolean
  defaultSort?: string
  filtros?: FiltroUI[]
  baseFiltros?: Record<string, string>
  createText?: string
  /** Texto del botón de baja: si se define, se muestra «Eliminar» con este nombre */
  deleteText?: string
  onRowClick?: (row: Row, recargar: () => void) => void
  rowActions?: (row: Row, recargar: () => void) => ReactNode
  toolbar?: (recargar: () => void) => ReactNode
  /** Reemplaza el alta estándar (p. ej. formulario con renglones) */
  onCreate?: (recargar: () => void) => void
  canCreate?: boolean
  empty?: string
  limit?: number
}

/**
 * Pantalla de listado completa y reutilizable: búsqueda, filtros, orden, paginación y,
 * si se indican campos, alta, edición y baja con confirmación. Se usa en ~25 pantallas.
 */
export function ResourcePage(p: ResourcePageProps) {
  const { puede } = useAuth()
  const [filtroVals, setFiltroVals] = useState<Record<string, string>>({})
  const filtros = { ...(p.baseFiltros ?? {}), ...Object.fromEntries(Object.entries(filtroVals).filter(([, v]) => v !== '')) }
  const lista = usePaged(p.path, { sort: p.defaultSort, filtros, limit: p.limit })
  const [edicion, setEdicion] = useState<{ row: Row | null } | null>(null)
  const [borrar, setBorrar] = useState<Row | null>(null)
  const { ejecutar } = useAccion()
  const escribe = p.writeRoles ? puede(...p.writeRoles) : false
  const recargar = () => { limpiarCacheLookups(); lista.reload() }

  const columnas: Column[] = [...p.columns]
  const conAcciones = (p.fields && escribe) || p.rowActions
  if (conAcciones) {
    columnas.push({
      key: '_acciones', header: '', render: (row) => (
        <span className="actions" onClick={(e) => e.stopPropagation()}>
          {p.rowActions?.(row, recargar)}
          {p.fields && escribe && <button className="btn sm" onClick={() => setEdicion({ row })}>Editar</button>}
          {p.fields && escribe && p.deleteText && <button className="btn sm danger" onClick={() => setBorrar(row)}>{p.deleteText}</button>}
        </span>
      ),
    })
  }

  return (
    <>
      <PageHeader title={p.title} subtitle={p.subtitle}>
        {p.toolbar?.(recargar)}
        {(p.fields || p.onCreate) && escribe && p.canCreate !== false && (
          <button className="btn primary" onClick={() => (p.onCreate ? p.onCreate(recargar) : setEdicion({ row: null }))}>{p.createText ?? '+ Nuevo'}</button>
        )}
      </PageHeader>
      <div className="card">
        <div className="toolbar">
          {!p.noSearch && <SearchInput onSearch={lista.setQ} placeholder={p.searchPlaceholder} />}
          {p.filtros?.map((f) => (
            <select key={f.name} className="select" aria-label={f.label} value={filtroVals[f.name] ?? ''} onChange={(e) => setFiltroVals((v) => ({ ...v, [f.name]: e.target.value }))}>
              <option value="">{f.label}: todos</option>
              {f.options.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
            </select>
          ))}
        </div>
        {lista.error && <div style={{ padding: 14 }}><Alert>{lista.error}</Alert></div>}
        <DataTable columns={columnas} rows={lista.items} loading={lista.loading} sort={lista.sort} onSort={lista.alternarOrden}
          onRowClick={p.onRowClick ? (r) => p.onRowClick!(r, recargar) : undefined} empty={p.empty} />
        <Pagination total={lista.total} limit={lista.limit} offset={lista.offset} onChange={lista.setOffset} />
      </div>

      {edicion && p.fields && (
        <FormModal title={edicion.row ? `Editar ${p.title.toLowerCase()}` : (p.createText ?? 'Nuevo registro').replace(/^\+\s*/, '')} fields={p.fields} row={edicion.row}
          onSubmit={async (payload) => {
            if (edicion.row) await api.patch(`${p.path}/${edicion.row.id}`, payload)
            else await api.post(p.path, payload)
            recargar()
          }}
          onClose={() => setEdicion(null)} />
      )}
      {borrar && (
        <ConfirmDialog title="Confirmar" danger confirmText={p.deleteText} message="¿Seguro? Si el registro ya tiene movimientos se conservará su historial."
          onCancel={() => setBorrar(null)}
          onConfirm={async () => { await ejecutar(() => api.del(`${p.path}/${borrar.id}`), 'Registro actualizado'); setBorrar(null); recargar() }} />
      )}
    </>
  )
}
