export function Pagination({ total, limit, offset, onChange }: { total: number; limit: number; offset: number; onChange: (offset: number) => void }) {
  if (total === 0) return null
  const desde = offset + 1
  const hasta = Math.min(offset + limit, total)
  const pagina = Math.floor(offset / limit) + 1
  const paginas = Math.ceil(total / limit)
  return (
    <div className="pagination">
      <span>Mostrando {desde}–{hasta} de {total}</span>
      <span className="actions">
        <button className="btn sm" disabled={offset === 0} onClick={() => onChange(Math.max(0, offset - limit))}>← Anterior</button>
        <span>Página {pagina} de {paginas}</span>
        <button className="btn sm" disabled={offset + limit >= total} onClick={() => onChange(offset + limit)}>Siguiente →</button>
      </span>
    </div>
  )
}
