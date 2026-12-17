import type { ReactNode } from 'react'
import { Spinner } from './ui'
import type { Row } from '../lib/form'

export interface Column<T = Row> {
  key: string
  header: string
  render?: (row: T) => ReactNode
  /** Nombre del campo del backend por el que se puede ordenar */
  sort?: string
  numeric?: boolean
}

interface Props<T> {
  columns: Column<T>[]
  rows: T[]
  loading?: boolean
  sort?: string
  onSort?: (campo: string) => void
  onRowClick?: (row: T) => void
  empty?: string
  footer?: ReactNode
  rowKey?: (row: T, i: number) => string
}

/** Tabla genérica: ordenable, con estado de carga y mensaje de vacío. */
export function DataTable<T extends Row>({ columns, rows, loading, sort, onSort, onRowClick, empty = 'No hay registros para mostrar.', footer, rowKey }: Props<T>) {
  if (loading && rows.length === 0) return <Spinner />
  if (!loading && rows.length === 0) return <div className="empty">{empty}</div>
  const campo = sort?.replace(/^-/, '')
  return (
    <div className="table-wrap" style={{ opacity: loading ? 0.6 : 1 }}>
      <table className="table">
        <thead>
          <tr>
            {columns.map((c) => (
              <th key={c.key} className={`${c.numeric ? 'num' : ''} ${c.sort && onSort ? 'sortable' : ''}`}
                onClick={c.sort && onSort ? () => onSort(c.sort!) : undefined}
                aria-sort={c.sort && campo === c.sort ? (sort!.startsWith('-') ? 'descending' : 'ascending') : undefined}>
                {c.header}{c.sort && campo === c.sort ? (sort!.startsWith('-') ? ' ▼' : ' ▲') : ''}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={rowKey ? rowKey(r, i) : (r.id ?? i)} className={onRowClick ? 'clickable' : ''} onClick={onRowClick ? () => onRowClick(r) : undefined}>
              {columns.map((c) => <td key={c.key} className={c.numeric ? 'num' : ''}>{c.render ? c.render(r) : (r[c.key] ?? '—')}</td>)}
            </tr>
          ))}
        </tbody>
        {footer && <tfoot>{footer}</tfoot>}
      </table>
    </div>
  )
}
