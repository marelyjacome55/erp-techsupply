import { RemoteSelect } from './RemoteSelect'
import type { LookupName } from '../lib/form'

export interface Linea { producto_id: string; cantidad: string; precio?: string; descuento?: string }

/** Editor de renglones (producto + cantidad + precio opcional) para cotizaciones, órdenes y conteos. */
export function LinesEditor({ lineas, onChange, conPrecio, conDescuento, etiquetaCantidad = 'Cantidad', etiquetaPrecio = 'Precio (opcional)', de = 'producto' }: {
  lineas: Linea[]; onChange: (l: Linea[]) => void; conPrecio?: boolean; conDescuento?: boolean; etiquetaCantidad?: string; etiquetaPrecio?: string; de?: LookupName
}) {
  const cambiar = (i: number, parcial: Partial<Linea>) => onChange(lineas.map((l, j) => (j === i ? { ...l, ...parcial } : l)))
  return (
    <div>
      <table className="lines">
        <thead><tr><th>Producto</th><th style={{ width: 110 }}>{etiquetaCantidad}</th>{conPrecio && <th style={{ width: 140 }}>{etiquetaPrecio}</th>}{conDescuento && <th style={{ width: 120 }}>Descuento</th>}<th /></tr></thead>
        <tbody>
          {lineas.map((l, i) => (
            <tr key={i}>
              <td><RemoteSelect de={de} value={l.producto_id} onChange={(v) => cambiar(i, { producto_id: v })} /></td>
              <td><input className="input" aria-label="Cantidad" inputMode="numeric" value={l.cantidad} onChange={(e) => cambiar(i, { cantidad: e.target.value })} /></td>
              {conPrecio && <td><input className="input" aria-label="Precio" inputMode="decimal" value={l.precio ?? ''} onChange={(e) => cambiar(i, { precio: e.target.value })} /></td>}
              {conDescuento && <td><input className="input" aria-label="Descuento" inputMode="decimal" value={l.descuento ?? ''} onChange={(e) => cambiar(i, { descuento: e.target.value })} /></td>}
              <td><button type="button" className="btn sm" aria-label="Quitar renglón" disabled={lineas.length === 1} onClick={() => onChange(lineas.filter((_, j) => j !== i))}>✕</button></td>
            </tr>
          ))}
        </tbody>
      </table>
      <button type="button" className="btn sm" style={{ marginTop: 8 }} onClick={() => onChange([...lineas, { producto_id: '', cantidad: '', precio: '', descuento: '' }])}>+ Agregar renglón</button>
    </div>
  )
}

export const lineaVacia = (): Linea => ({ producto_id: '', cantidad: '', precio: '', descuento: '' })

/** Convierte los renglones capturados en el cuerpo de la API; devuelve un error legible si algo falta. */
export function lineasAPayload(lineas: Linea[], opciones: { precio?: boolean; descuento?: boolean; cantidadClave?: string } = {}): { lineas?: Record<string, unknown>[]; error?: string } {
  const clave = opciones.cantidadClave ?? 'cantidad'
  const usadas = lineas.filter((l) => l.producto_id || l.cantidad.trim())
  if (usadas.length === 0) return { error: 'Agrega al menos un producto.' }
  const vistos = new Set<string>()
  const out: Record<string, unknown>[] = []
  for (const [i, l] of usadas.entries()) {
    if (!l.producto_id) return { error: `Renglón ${i + 1}: elige un producto.` }
    if (vistos.has(l.producto_id)) return { error: 'Un producto aparece más de una vez; súmalo en un solo renglón.' }
    vistos.add(l.producto_id)
    const n = Number(l.cantidad)
    if (!Number.isInteger(n) || n < (clave === 'stock_fisico' ? 0 : 1)) return { error: `Renglón ${i + 1}: la cantidad debe ser un número entero${clave === 'stock_fisico' ? ' (0 o más)' : ' mayor que 0'}.` }
    const fila: Record<string, unknown> = { producto_id: l.producto_id, [clave]: n }
    if (opciones.precio && l.precio?.trim()) {
      if (!/^\d+(\.\d{1,2})?$/.test(l.precio.trim())) return { error: `Renglón ${i + 1}: precio inválido (máximo 2 decimales).` }
      fila.precio_unitario = l.precio.trim()
    }
    if (opciones.descuento && l.descuento?.trim()) {
      if (!/^\d+(\.\d{1,2})?$/.test(l.descuento.trim())) return { error: `Renglón ${i + 1}: descuento inválido.` }
      fila.descuento = l.descuento.trim()
    }
    out.push(fila)
  }
  return { lineas: out }
}
