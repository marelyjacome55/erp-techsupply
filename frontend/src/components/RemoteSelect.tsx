import { useLookup } from '../hooks/data'
import type { LookupName } from '../lib/form'

/** Lista desplegable que se llena con los registros de un catálogo del backend. */
export function RemoteSelect({ de, value, onChange, id, required, disabled, vacio = 'Selecciona…' }: {
  de: LookupName; value: string; onChange: (v: string) => void; id?: string; required?: boolean; disabled?: boolean; vacio?: string
}) {
  const { opciones, cargando } = useLookup(de)
  return (
    <select className="select" id={id} value={value} required={required} disabled={disabled || cargando} onChange={(e) => onChange(e.target.value)}>
      <option value="">{cargando ? 'Cargando…' : vacio}</option>
      {opciones.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
    </select>
  )
}
