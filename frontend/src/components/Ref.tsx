import { useLookup } from '../hooks/data'
import type { LookupName } from '../lib/form'

/** Muestra el nombre legible de un registro relacionado a partir de su id (producto, cliente, etc.). */
export function Ref({ de, id }: { de: LookupName; id: unknown }) {
  const { nombreDe } = useLookup(de)
  return <>{nombreDe(id)}</>
}
