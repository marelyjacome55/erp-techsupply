import { useState } from 'react'
import { DataTable } from '../components/DataTable'
import { FormModal } from '../components/FormModal'
import { LinesEditor, lineaVacia, lineasAPayload, type Linea } from '../components/LinesEditor'
import { Ref } from '../components/Ref'
import { ResourcePage } from '../components/ResourcePage'
import { RemoteSelect } from '../components/RemoteSelect'
import { Alert, Badge, Detalle, Modal, PageHeader, Spinner } from '../components/ui'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { entero, dinero, fecha } from '../lib/format'
import type { Field, Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const ALMACEN = ['almacenista']

export function Existencias() {
  const [almacen, setAlmacen] = useState('')
  const [soloBajo, setSoloBajo] = useState('')
  return (
    <ResourcePage title="Existencias" subtitle="Inventario por producto: existencia, apartado y disponible" path="/inventario/existencias" searchPlaceholder="Buscar por SKU o nombre"
      baseFiltros={{ ...(almacen ? { almacen_id: almacen } : {}), ...(soloBajo ? { solo_bajo: 'true' } : {}) }}
      toolbar={() => (
        <>
          <div style={{ minWidth: 220 }}><RemoteSelect de="almacen" value={almacen} onChange={setAlmacen} vacio="Todos los almacenes" /></div>
          <label className="actions"><input type="checkbox" checked={!!soloBajo} onChange={(e) => setSoloBajo(e.target.checked ? 'true' : '')} /> Solo bajo mínimo</label>
        </>
      )}
      columns={[
        { key: 'sku', header: 'SKU' }, { key: 'nombre', header: 'Producto' },
        { key: 'existencia', header: 'Existencia', numeric: true, render: (r) => entero(r.existencia) },
        { key: 'reservado', header: 'Apartado', numeric: true, render: (r) => entero(r.reservado) },
        { key: 'disponible', header: 'Disponible', numeric: true, render: (r) => entero(r.disponible) },
        { key: 'punto_reorden', header: 'Reorden', numeric: true },
        { key: 'bajo_minimo', header: 'Estado', render: (r) => (r.bajo_minimo ? <Badge tono="rojo" texto="Bajo mínimo" /> : <Badge tono="verde" texto="Suficiente" />) },
      ]} />
  )
}

const TIPOS = [
  { value: 'entrada', label: 'Entrada' }, { value: 'salida', label: 'Salida' },
  { value: 'ajuste_entrada', label: 'Ajuste (+)' }, { value: 'ajuste_salida', label: 'Ajuste (−)' },
]
const CAMPOS_MOV: Field[] = [
  { name: 'producto_id', label: 'Producto', type: 'remote', ref: 'producto', required: true },
  { name: 'almacen_id', label: 'Almacén', type: 'remote', ref: 'almacen', required: true },
  { name: 'tipo', label: 'Tipo de movimiento', type: 'select', options: TIPOS, required: true },
  { name: 'cantidad', label: 'Cantidad', type: 'number', required: true, min: 1 },
  { name: 'referencia', label: 'Referencia / motivo', type: 'text', full: true, help: 'En los ajustes el motivo es obligatorio (mínimo 5 caracteres)' },
]

export function Movimientos() {
  const [abierto, setAbierto] = useState<(() => void) | null>(null)
  return (
    <>
      <ResourcePage title="Movimientos de inventario" subtitle="Bitácora de entradas, salidas y ajustes" path="/inventario/movimientos" noSearch defaultSort="-fecha"
        writeRoles={ALMACEN} onCreate={(r) => setAbierto(() => r)} createText="+ Registrar movimiento"
        filtros={[{ name: 'tipo', label: 'Tipo', options: TIPOS }]}
        columns={[
          { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'producto_id', header: 'Producto', render: (r) => <Ref de="producto" id={r.producto_id} /> },
          { key: 'almacen_id', header: 'Almacén', render: (r) => <Ref de="almacen" id={r.almacen_id} /> },
          { key: 'tipo', header: 'Tipo', render: (r) => <Badge tono={r.tipo.includes('entrada') ? 'verde' : 'ambar'} texto={TIPOS.find((t) => t.value === r.tipo)?.label ?? r.tipo} /> },
          { key: 'cantidad', header: 'Cantidad', numeric: true, sort: 'cantidad' }, { key: 'referencia', header: 'Referencia' },
        ]} />
      {abierto && <FormModal title="Registrar movimiento" fields={CAMPOS_MOV} onClose={() => setAbierto(null)}
        onSubmit={async (p) => { await api.post('/inventario/movimientos', p); abierto() }} />}
    </>
  )
}

export function Alertas() {
  const { ejecutar } = useAccion()
  return (
    <ResourcePage title="Alertas de inventario" subtitle="Avisos por existencia baja" path="/inventario/alertas" searchPlaceholder="Buscar en el mensaje" defaultSort="-fecha"
      filtros={[{ name: 'atendida', label: 'Estado', options: [{ value: 'false', label: 'Pendientes' }, { value: 'true', label: 'Atendidas' }] }]}
      columns={[
        { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) }, { key: 'tipo', header: 'Tipo', render: (r) => <Badge estado={r.tipo} tono="ambar" /> },
        { key: 'mensaje', header: 'Mensaje' },
        { key: 'atendida', header: 'Estado', render: (r) => <Badge tono={r.atendida ? 'verde' : 'rojo'} texto={r.atendida ? 'Atendida' : 'Pendiente'} /> },
      ]}
      rowActions={(r, recargar) => !r.atendida && <AtenderBtn id={r.id} ejecutar={ejecutar} recargar={recargar} />} />
  )
}
function AtenderBtn({ id, ejecutar, recargar }: { id: string; ejecutar: ReturnType<typeof useAccion>['ejecutar']; recargar: () => void }) {
  const { puede } = useAuth()
  if (!puede('almacenista', 'comprador')) return null
  return <button className="btn sm" onClick={async () => { if (await ejecutar(() => api.post(`/inventario/alertas/${id}/atender`), 'Alerta atendida')) recargar() }}>Marcar atendida</button>
}

export function Conteos() {
  const [nuevo, setNuevo] = useState<(() => void) | null>(null)
  const [detalle, setDetalle] = useState<{ id: string; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Conteos cíclicos" subtitle="Conteo físico contra el stock teórico" path="/inventario/conteos" noSearch defaultSort="-fecha"
        writeRoles={ALMACEN} onCreate={(r) => setNuevo(() => r)} createText="+ Nuevo conteo"
        filtros={[{ name: 'estado', label: 'Estado', options: [{ value: 'abierto', label: 'Abierto' }, { value: 'aplicado', label: 'Aplicado' }] }]}
        onRowClick={(r, recargar) => setDetalle({ id: r.id, recargar })}
        columns={[
          { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) }, { key: 'almacen_id', header: 'Almacén', render: (r) => <Ref de="almacen" id={r.almacen_id} /> },
          { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> },
        ]} />
      {nuevo && <NuevoConteo onClose={() => setNuevo(null)} onDone={nuevo} />}
      {detalle && <DetalleConteo id={detalle.id} onClose={() => { setDetalle(null) }} onChanged={detalle.recargar} />}
    </>
  )
}

function NuevoConteo({ onClose, onDone }: { onClose: () => void; onDone: () => void }) {
  const [almacen, setAlmacen] = useState('')
  const [lineas, setLineas] = useState<Linea[]>([lineaVacia()])
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  async function guardar() {
    if (!almacen) return setError('Elige el almacén.')
    const r = lineasAPayload(lineas, { cantidadClave: 'stock_fisico' })
    if (r.error) return setError(r.error)
    setError(null)
    if (await ejecutar(() => api.post('/inventario/conteos', { almacen_id: almacen, lineas: r.lineas }), 'Conteo registrado')) { onDone(); onClose() }
  }
  return (
    <Modal title="Nuevo conteo cíclico" wide onClose={onClose} footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado} onClick={guardar}>Registrar conteo</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="stack">
        <div className="field"><label>Almacén *</label><RemoteSelect de="almacen" value={almacen} onChange={setAlmacen} /></div>
        <LinesEditor lineas={lineas} onChange={setLineas} etiquetaCantidad="Contado" />
        <p className="muted" style={{ margin: 0 }}>El sistema calcula el stock teórico y la diferencia.</p>
      </div>
    </Modal>
  )
}

function DetalleConteo({ id, onClose, onChanged }: { id: string; onClose: () => void; onChanged: () => void }) {
  const { data, loading, error, reload } = useFetch<Row>(`/inventario/conteos/${id}`)
  const { puede } = useAuth()
  const { ocupado, ejecutar } = useAccion()
  return (
    <Modal title="Detalle del conteo" wide onClose={onClose}
      footer={data && data.estado === 'abierto' && puede('almacenista') ? <button className="btn primary" disabled={ocupado}
        onClick={async () => { if (await ejecutar(() => api.post(`/inventario/conteos/${id}/aplicar`), 'Diferencias aplicadas al inventario')) { reload(); onChanged() } }}>Aplicar diferencias como ajustes</button> : undefined}>
      {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
      {data && <>
        <Detalle items={[['Fecha', fecha(data.fecha)], ['Almacén', <Ref de="almacen" id={data.almacen_id} />], ['Estado', <Badge estado={data.estado} />]]} />
        <DataTable rows={data.lineas} columns={[
          { key: 'producto_id', header: 'Producto', render: (r) => <Ref de="producto" id={r.producto_id} /> },
          { key: 'stock_teorico', header: 'Teórico', numeric: true }, { key: 'stock_fisico', header: 'Contado', numeric: true },
          { key: 'diferencia', header: 'Diferencia', numeric: true, render: (r) => <Badge tono={r.diferencia === 0 ? 'verde' : 'ambar'} texto={String(r.diferencia)} /> },
        ]} />
      </>}
    </Modal>
  )
}

export function Analisis() {
  const [dias, setDias] = useState('90')
  const n = Number(dias)
  const valido = Number.isInteger(n) && n >= 1 && n <= 730
  const { data, loading, error } = useFetch<Row[]>(valido ? '/inventario/analisis' : null, { dias: n })
  return (
    <>
      <PageHeader title="Análisis ABC y rotación" subtitle="Clasifica los productos por valor de consumo (salidas × costo)">
        <label className="actions">Periodo (días) <input className="input" style={{ width: 90 }} value={dias} onChange={(e) => setDias(e.target.value)} inputMode="numeric" /></label>
      </PageHeader>
      {!valido && <Alert kind="warn">Escribe un número de días entre 1 y 730.</Alert>}
      {error && <Alert>{error}</Alert>}
      <div className="card">
        <DataTable loading={loading} rows={data ?? []} empty="Sin salidas en el periodo." columns={[
          { key: 'sku', header: 'SKU' }, { key: 'nombre', header: 'Producto' }, { key: 'unidades_salidas', header: 'Salidas', numeric: true },
          { key: 'valor_consumo', header: 'Valor de consumo', numeric: true, render: (r) => dinero(r.valor_consumo) },
          { key: 'existencia', header: 'Existencia', numeric: true }, { key: 'rotacion', header: 'Rotación', numeric: true, render: (r) => r.rotacion ?? '—' },
          { key: 'porcentaje_acumulado', header: '% acumulado', numeric: true, render: (r) => `${r.porcentaje_acumulado} %` },
          { key: 'clase', header: 'Clase', render: (r) => <Badge estado={r.clase} texto={`Clase ${r.clase}`} /> },
        ]} />
      </div>
    </>
  )
}
