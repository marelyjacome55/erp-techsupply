import { useState } from 'react'
import { DataTable } from '../components/DataTable'
import { FormModal } from '../components/FormModal'
import { LinesEditor, lineaVacia, lineasAPayload, type Linea } from '../components/LinesEditor'
import { Ref } from '../components/Ref'
import { RemoteSelect } from '../components/RemoteSelect'
import { ResourcePage } from '../components/ResourcePage'
import { Alert, Badge, ConfirmDialog, Detalle, Modal, Spinner } from '../components/ui'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { dinero, fecha } from '../lib/format'
import type { Field, Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const ESTADOS_OC = ['emitida', 'aprobada', 'parcial', 'recibida', 'cancelada'].map((e) => ({ value: e, label: e.charAt(0).toUpperCase() + e.slice(1) }))

const CAMPOS_REQ: Field[] = [
  { name: 'producto_id', label: 'Producto', type: 'remote', ref: 'producto', required: true },
  { name: 'cantidad_sugerida', label: 'Cantidad sugerida', type: 'number', required: true, min: 1 },
]

export function Requisiciones() {
  const { ejecutar, ocupado } = useAccion()
  const { puede } = useAuth()
  const [nueva, setNueva] = useState<(() => void) | null>(null)
  const [aviso, setAviso] = useState<string | null>(null)
  return (
    <>
      {aviso && <Alert kind="info">{aviso}</Alert>}
      <ResourcePage title="Requisiciones" subtitle="Solicitudes de compra, manuales o generadas por existencia baja" path="/compras/requisiciones" noSearch defaultSort="-fecha"
        writeRoles={['comprador']} onCreate={(r) => setNueva(() => r)} createText="+ Nueva requisición"
        filtros={[{ name: 'estado', label: 'Estado', options: ['pendiente', 'ordenada', 'cancelada'].map((e) => ({ value: e, label: e })) }]}
        toolbar={(recargar) => puede('comprador', 'almacenista') && (
          <button className="btn" disabled={ocupado} onClick={async () => {
            const r = await ejecutar(() => api.post<Row>('/compras/requisiciones/generar-automaticas'))
            if (r) { setAviso(`${r.productos_bajo_minimo} productos bajo su punto de reorden; ${r.requisiciones_pendientes.length} requisiciones pendientes.`); recargar() }
          }}>Generar automáticas</button>
        )}
        columns={[
          { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) }, { key: 'producto_id', header: 'Producto', render: (r) => <Ref de="producto" id={r.producto_id} /> },
          { key: 'cantidad_sugerida', header: 'Cantidad sugerida', numeric: true }, { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} tono={r.estado === 'pendiente' ? 'ambar' : undefined} /> },
        ]}
        rowActions={(r, recargar) => r.estado === 'pendiente' && puede('comprador') && (
          <button className="btn sm" onClick={async () => { if (await ejecutar(() => api.post(`/compras/requisiciones/${r.id}/cancelar`), 'Requisición cancelada')) recargar() }}>Cancelar</button>
        )} />
      {nueva && <FormModal title="Nueva requisición" fields={CAMPOS_REQ} onClose={() => setNueva(null)} onSubmit={async (p) => { await api.post('/compras/requisiciones', p); nueva() }} />}
    </>
  )
}

export function OrdenesCompra() {
  const [nueva, setNueva] = useState<(() => void) | null>(null)
  const [detalle, setDetalle] = useState<{ id: string; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Órdenes de compra" subtitle="Pedidos a proveedores" path="/compras/ordenes" searchPlaceholder="Buscar por folio" defaultSort="-fecha"
        writeRoles={['comprador']} onCreate={(r) => setNueva(() => r)} createText="+ Nueva orden"
        filtros={[{ name: 'estado', label: 'Estado', options: ESTADOS_OC }]}
        onRowClick={(r, recargar) => setDetalle({ id: r.id, recargar })}
        columns={[
          { key: 'folio', header: 'Folio', sort: 'folio' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'proveedor_id', header: 'Proveedor', render: (r) => <Ref de="proveedor" id={r.proveedor_id} /> }, { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> },
        ]} />
      {nueva && <NuevaOrden onClose={() => setNueva(null)} onDone={nueva} />}
      {detalle && <DetalleOrden id={detalle.id} onClose={() => setDetalle(null)} onChanged={detalle.recargar} />}
    </>
  )
}

function NuevaOrden({ onClose, onDone }: { onClose: () => void; onDone: () => void }) {
  const [proveedor, setProveedor] = useState('')
  const [lineas, setLineas] = useState<Linea[]>([lineaVacia()])
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  async function guardar() {
    if (!proveedor) return setError('Elige el proveedor.')
    const r = lineasAPayload(lineas, { precio: true })
    if (r.error) return setError(r.error)
    setError(null)
    if (await ejecutar(() => api.post('/compras/ordenes', { proveedor_id: proveedor, lineas: r.lineas }), 'Orden de compra creada')) { onDone(); onClose() }
  }
  return (
    <Modal title="Nueva orden de compra" wide onClose={onClose} footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado} onClick={guardar}>Crear orden</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="stack">
        <div className="field"><label>Proveedor *</label><RemoteSelect de="proveedor" value={proveedor} onChange={setProveedor} /></div>
        <LinesEditor lineas={lineas} onChange={setLineas} conPrecio etiquetaPrecio="Precio (opcional)" />
        <p className="muted" style={{ margin: 0 }}>Si dejas el precio vacío se usa el último precio del proveedor o el costo del producto.</p>
      </div>
    </Modal>
  )
}

function DetalleOrden({ id, onClose, onChanged }: { id: string; onClose: () => void; onChanged: () => void }) {
  const { data, loading, error, reload } = useFetch<Row>(`/compras/ordenes/${id}`)
  const { puede } = useAuth()
  const { ejecutar, ocupado } = useAccion()
  const [recibiendo, setRecibiendo] = useState(false)
  const [cancelando, setCancelando] = useState(false)
  const [devolviendo, setDevolviendo] = useState<Row | null>(null)
  const cambio = () => { reload(); onChanged() }
  const e = data?.estado as string | undefined
  return (
    <>
      <Modal title={data ? `Orden ${data.folio}` : 'Orden de compra'} wide onClose={onClose}
        footer={data && <>
          {e === 'emitida' && puede('gerente') && <button className="btn primary" disabled={ocupado} onClick={async () => { if (await ejecutar(() => api.post(`/compras/ordenes/${id}/aprobar`), 'Orden aprobada')) cambio() }}>Aprobar</button>}
          {(e === 'aprobada' || e === 'parcial') && puede('almacenista', 'comprador') && <button className="btn primary" onClick={() => setRecibiendo(true)}>Registrar recepción</button>}
          {(e === 'emitida' || e === 'aprobada') && puede('comprador') && <button className="btn danger" onClick={() => setCancelando(true)}>Cancelar orden</button>}
        </>}>
        {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
        {data && <>
          <Detalle items={[['Proveedor', <Ref de="proveedor" id={data.proveedor_id} />], ['Fecha', fecha(data.fecha)], ['Estado', <Badge estado={data.estado} />], ['Total', dinero(data.total)]]} />
          <DataTable rows={data.lineas} columns={[
            { key: 'sku', header: 'SKU' }, { key: 'nombre', header: 'Producto' }, { key: 'cantidad', header: 'Pedido', numeric: true },
            { key: 'aceptada', header: 'Recibido', numeric: true }, { key: 'pendiente', header: 'Pendiente', numeric: true },
            { key: 'precio_unitario', header: 'Precio', numeric: true, render: (r) => dinero(r.precio_unitario) }, { key: 'subtotal', header: 'Subtotal', numeric: true, render: (r) => dinero(r.subtotal) },
          ]} />
          {data.recepciones.length > 0 && <>
            <h3 style={{ margin: '18px 0 8px', fontSize: 15 }}>Recepciones</h3>
            {data.recepciones.map((rc: Row) => (
              <div key={rc.id} className="card card-pad" style={{ marginBottom: 10 }}>
                <div className="actions" style={{ marginBottom: 6 }}><strong>{fecha(rc.fecha)}</strong><Badge estado={rc.estado} /><span className="muted">Almacén: <Ref de="almacen" id={rc.almacen_id} /></span></div>
                {rc.observaciones && <p className="muted" style={{ margin: '0 0 6px' }}>{rc.observaciones}</p>}
                <DataTable rows={rc.lineas} columns={[
                  { key: 'detalle_oc_id', header: 'Producto', render: (l) => data.lineas.find((x: Row) => x.id === l.detalle_oc_id)?.nombre ?? '—' },
                  { key: 'cantidad_recibida', header: 'Cantidad', numeric: true }, { key: 'estado_item', header: 'Condición', render: (l) => <Badge estado={l.estado_item} /> },
                  { key: 'acc', header: '', render: (l) => l.estado_item !== 'danado' && puede('almacenista', 'comprador') && <button className="btn sm" onClick={() => setDevolviendo(l)}>Devolver</button> },
                ]} />
              </div>
            ))}
          </>}
        </>}
      </Modal>
      {recibiendo && data && <Recepcion orden={data} onClose={() => setRecibiendo(false)} onDone={cambio} />}
      {devolviendo && <FormModal title="Devolver al proveedor" onClose={() => setDevolviendo(null)} submitText="Registrar devolución"
        fields={[{ name: 'cantidad', label: `Cantidad (máx. ${devolviendo.cantidad_recibida})`, type: 'number', required: true, min: 1, max: devolviendo.cantidad_recibida }, { name: 'motivo', label: 'Motivo', type: 'text', required: true, full: true, help: 'Mínimo 3 caracteres' }]}
        onSubmit={async (p) => { await api.post('/compras/devoluciones', { ...p, detalle_recepcion_id: devolviendo.id }); cambio() }} />}
      {cancelando && <ConfirmDialog title="Cancelar orden" danger confirmText="Sí, cancelar" message="La orden quedará cancelada y ya no podrá recibirse."
        onCancel={() => setCancelando(false)} onConfirm={async () => { if (await ejecutar(() => api.post(`/compras/ordenes/${id}/cancelar`), 'Orden cancelada')) cambio(); setCancelando(false) }} />}
    </>
  )
}

function Recepcion({ orden, onClose, onDone }: { orden: Row; onClose: () => void; onDone: () => void }) {
  const pendientes = (orden.lineas as Row[]).filter((l) => l.pendiente > 0)
  const [almacen, setAlmacen] = useState('')
  const [obs, setObs] = useState('')
  const [filas, setFilas] = useState(pendientes.map((l) => ({ id: l.id as string, cantidad: String(l.pendiente), estado: 'bueno' })))
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  async function guardar() {
    if (!almacen) return setError('Elige el almacén que recibe.')
    const lineas: Record<string, unknown>[] = []
    for (const [i, f] of filas.entries()) {
      if (f.cantidad.trim() === '' || Number(f.cantidad) === 0) continue
      const n = Number(f.cantidad)
      if (!Number.isInteger(n) || n < 0) return setError(`${pendientes[i].nombre}: cantidad inválida.`)
      if (n > pendientes[i].pendiente) return setError(`${pendientes[i].nombre}: solo hay ${pendientes[i].pendiente} pendientes.`)
      lineas.push({ detalle_oc_id: f.id, cantidad_recibida: n, estado_item: f.estado })
    }
    if (!lineas.length) return setError('Captura al menos una cantidad recibida.')
    setError(null)
    if (await ejecutar(() => api.post(`/compras/ordenes/${orden.id}/recepciones`, { almacen_id: almacen, observaciones: obs.trim() || null, lineas }), 'Recepción registrada')) { onDone(); onClose() }
  }
  return (
    <Modal title="Registrar recepción" wide onClose={onClose} footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado} onClick={guardar}>Registrar</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="form-grid">
        <div className="field"><label>Almacén que recibe *</label><RemoteSelect de="almacen" value={almacen} onChange={setAlmacen} /></div>
        <div className="field"><label>Observaciones</label><input className="input" value={obs} onChange={(e) => setObs(e.target.value)} /></div>
      </div>
      <table className="lines" style={{ marginTop: 14 }}>
        <thead><tr><th>Producto</th><th>Pendiente</th><th style={{ width: 110 }}>Recibido</th><th style={{ width: 170 }}>Condición</th></tr></thead>
        <tbody>{pendientes.map((l, i) => (
          <tr key={l.id}>
            <td>{l.nombre}</td><td>{l.pendiente}</td>
            <td><input className="input" aria-label={`Recibido ${l.nombre}`} value={filas[i].cantidad} onChange={(e) => setFilas((f) => f.map((x, j) => (j === i ? { ...x, cantidad: e.target.value } : x)))} /></td>
            <td><select className="select" aria-label={`Condición ${l.nombre}`} value={filas[i].estado} onChange={(e) => setFilas((f) => f.map((x, j) => (j === i ? { ...x, estado: e.target.value } : x)))}>
              <option value="bueno">Bueno</option><option value="danado">Dañado (se rechaza)</option><option value="precio_distinto">Precio distinto</option></select></td>
          </tr>))}</tbody>
      </table>
    </Modal>
  )
}

export function Recepciones() {
  return (
    <ResourcePage title="Recepciones" subtitle="Mercancía recibida contra órdenes de compra" path="/compras/recepciones" noSearch defaultSort="-fecha"
      filtros={[{ name: 'estado', label: 'Estado', options: [{ value: 'conforme', label: 'Conforme' }, { value: 'con_diferencias', label: 'Con diferencias' }] }]}
      columns={[
        { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) }, { key: 'almacen_id', header: 'Almacén', render: (r) => <Ref de="almacen" id={r.almacen_id} /> },
        { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> }, { key: 'observaciones', header: 'Observaciones' },
      ]} />
  )
}
