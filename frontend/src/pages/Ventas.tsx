import { useEffect, useState } from 'react'
import { DataTable } from '../components/DataTable'
import { FormModal } from '../components/FormModal'
import { LinesEditor, lineaVacia, lineasAPayload, type Linea } from '../components/LinesEditor'
import { Ref } from '../components/Ref'
import { RemoteSelect } from '../components/RemoteSelect'
import { ResourcePage } from '../components/ResourcePage'
import { Alert, Badge, ConfirmDialog, Detalle, KpiCard, Modal, PageHeader, Spinner } from '../components/ui'
import { api } from '../lib/api'
import { useAuth } from '../lib/auth'
import { dinero, fecha, hoyISO } from '../lib/format'
import type { Field, Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const MEDIOS = [{ value: 'efectivo', label: 'Efectivo' }, { value: 'transferencia', label: 'Transferencia' }, { value: 'tarjeta', label: 'Tarjeta' }]
const CAMPOS_PAGO: Field[] = [
  { name: 'monto', label: 'Monto', type: 'money', required: true, min: 0.01 },
  { name: 'medio', label: 'Medio de pago', type: 'select', options: MEDIOS, required: true, defaultValue: 'transferencia' },
]
const ESTADOS_OV = ['confirmada', 'facturada', 'enviada', 'entregada', 'cancelada'].map((e) => ({ value: e, label: e.charAt(0).toUpperCase() + e.slice(1) }))

/** Muestra el crédito disponible del cliente elegido (regla de control de crédito). */
function CreditoCliente({ clienteId, total }: { clienteId: string; total?: number }) {
  const { data } = useFetch<Row>(clienteId ? `/ventas/clientes/${clienteId}/credito` : null)
  if (!clienteId || !data) return null
  const disponible = Number(data.credito_disponible)
  const excede = total !== undefined && total > disponible
  return (
    <Alert kind={excede ? 'warn' : 'info'}>
      Límite {dinero(data.limite_credito)} · adeudo {dinero(data.adeudo_total)} · crédito disponible <strong>{dinero(data.credito_disponible)}</strong>
      {Number(data.limite_credito) === 0 && ' (el cliente no tiene crédito autorizado)'}
    </Alert>
  )
}

function NuevoDocumento({ tipo, onClose, onDone }: { tipo: 'cotizacion' | 'orden'; onClose: () => void; onDone: () => void }) {
  const [cliente, setCliente] = useState('')
  const [vigencia, setVigencia] = useState('')
  const [vendedor, setVendedor] = useState('')
  const [lineas, setLineas] = useState<Linea[]>([lineaVacia()])
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  useEffect(() => { if (tipo === 'cotizacion') { const d = new Date(); d.setDate(d.getDate() + 15); setVigencia(d.toISOString().slice(0, 10)) } }, [tipo])
  async function guardar() {
    if (!cliente) return setError('Elige el cliente.')
    if (tipo === 'cotizacion' && (!vigencia || vigencia < hoyISO())) return setError('La vigencia debe ser hoy o una fecha futura.')
    const r = lineasAPayload(lineas, { precio: true, descuento: tipo === 'orden' })
    if (r.error) return setError(r.error)
    setError(null)
    const cuerpo = tipo === 'cotizacion' ? { cliente_id: cliente, vigencia, lineas: r.lineas } : { cliente_id: cliente, vendedor_id: vendedor || null, lineas: r.lineas }
    if (await ejecutar(() => api.post(tipo === 'cotizacion' ? '/ventas/cotizaciones' : '/ventas/ordenes', cuerpo), tipo === 'cotizacion' ? 'Cotización creada' : 'Orden de venta creada')) { onDone(); onClose() }
  }
  return (
    <Modal title={tipo === 'cotizacion' ? 'Nueva cotización' : 'Nueva orden de venta'} wide onClose={onClose}
      footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado} onClick={guardar}>Crear</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="stack">
        <div className="form-grid">
          <div className="field"><label>Cliente *</label><RemoteSelect de="cliente" value={cliente} onChange={setCliente} /></div>
          {tipo === 'cotizacion' ? <div className="field"><label>Vigente hasta *</label><input className="input" type="date" value={vigencia} onChange={(e) => setVigencia(e.target.value)} /></div>
            : <div className="field"><label>Vendedor (para su comisión)</label><RemoteSelect de="empleado" value={vendedor} onChange={setVendedor} vacio="Sin vendedor" /></div>}
        </div>
        {tipo === 'orden' && <CreditoCliente clienteId={cliente} />}
        <LinesEditor lineas={lineas} onChange={setLineas} conPrecio conDescuento={tipo === 'orden'} etiquetaPrecio="Precio (si difiere de lista)" />
        <p className="muted" style={{ margin: 0 }}>Precios sin IVA; el IVA (16 %) se calcula automáticamente.{tipo === 'orden' && ' Al confirmar la orden se aparta el inventario y se valida el crédito.'}</p>
      </div>
    </Modal>
  )
}

function Totales({ d }: { d: Row }) {
  return <Detalle items={[['Subtotal', dinero(d.subtotal)], ['IVA', dinero(d.impuestos)], ['Total', dinero(d.total)]]} />
}
const columnasLineas = [
  { key: 'sku', header: 'SKU' }, { key: 'nombre', header: 'Producto' }, { key: 'cantidad', header: 'Cant.', numeric: true },
  { key: 'precio_unitario', header: 'Precio', numeric: true, render: (r: Row) => dinero(r.precio_unitario) },
  { key: 'descuento', header: 'Desc.', numeric: true, render: (r: Row) => dinero(r.descuento) },
  { key: 'subtotal', header: 'Subtotal', numeric: true, render: (r: Row) => dinero(r.subtotal) },
]

export function Cotizaciones() {
  const [nueva, setNueva] = useState<(() => void) | null>(null)
  const [detalle, setDetalle] = useState<{ id: string; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Cotizaciones" subtitle="Propuestas a clientes; al aceptarlas se convierten en orden de venta" path="/ventas/cotizaciones" searchPlaceholder="Buscar por folio" defaultSort="-fecha"
        writeRoles={['vendedor']} onCreate={(r) => setNueva(() => r)} createText="+ Nueva cotización"
        filtros={[{ name: 'estado', label: 'Estado', options: ['abierta', 'aceptada', 'vencida'].map((e) => ({ value: e, label: e })) }]}
        onRowClick={(r, recargar) => setDetalle({ id: r.id, recargar })}
        toolbar={(recargar) => <MarcarVencidas recargar={recargar} />}
        columns={[
          { key: 'folio', header: 'Folio', sort: 'folio' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'cliente_id', header: 'Cliente', render: (r) => <Ref de="cliente" id={r.cliente_id} /> }, { key: 'vigencia', header: 'Vigencia', sort: 'vigencia', render: (r) => fecha(r.vigencia) },
          { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> },
        ]} />
      {nueva && <NuevoDocumento tipo="cotizacion" onClose={() => setNueva(null)} onDone={nueva} />}
      {detalle && <DetalleCotizacion id={detalle.id} onClose={() => setDetalle(null)} onChanged={detalle.recargar} />}
    </>
  )
}
function MarcarVencidas({ recargar }: { recargar: () => void }) {
  const { puede } = useAuth()
  const { ejecutar, ocupado } = useAccion()
  if (!puede('vendedor')) return null
  return <button className="btn" disabled={ocupado} onClick={async () => { if (await ejecutar(() => api.post('/ventas/cotizaciones/marcar-vencidas'), 'Cotizaciones vencidas actualizadas')) recargar() }}>Marcar vencidas</button>
}

function DetalleCotizacion({ id, onClose, onChanged }: { id: string; onClose: () => void; onChanged: () => void }) {
  const { data, loading, error, reload } = useFetch<Row>(`/ventas/cotizaciones/${id}`)
  const { puede } = useAuth()
  const { ejecutar, ocupado } = useAccion()
  const [confirmar, setConfirmar] = useState(false)
  return (
    <>
      <Modal title={data ? `Cotización ${data.folio}` : 'Cotización'} wide onClose={onClose}
        footer={data?.estado === 'abierta' && puede('vendedor') ? <button className="btn primary" onClick={() => setConfirmar(true)}>Convertir en orden de venta</button> : undefined}>
        {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
        {data && <>
          <Detalle items={[['Cliente', <Ref de="cliente" id={data.cliente_id} />], ['Fecha', fecha(data.fecha)], ['Vigencia', fecha(data.vigencia)], ['Estado', <Badge estado={data.estado} />]]} />
          <DataTable rows={data.lineas} columns={columnasLineas} /><div style={{ height: 14 }} /><Totales d={data} />
        </>}
      </Modal>
      {confirmar && <ConfirmDialog title="Convertir en orden" message="Se creará la orden de venta, se apartará el inventario y se validará el crédito del cliente." confirmText="Convertir"
        onCancel={() => setConfirmar(false)}
        onConfirm={async () => { const r = await ejecutar(() => api.post<Row>(`/ventas/cotizaciones/${id}/convertir`, {}), 'Orden de venta creada'); setConfirmar(false); if (r) { reload(); onChanged() } }} />}
      {ocupado && null}
    </>
  )
}

export function OrdenesVenta() {
  const [nueva, setNueva] = useState<(() => void) | null>(null)
  const [detalle, setDetalle] = useState<{ id: string; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Órdenes de venta" subtitle="Confirmada → facturada → enviada → entregada" path="/ventas/ordenes" searchPlaceholder="Buscar por folio" defaultSort="-fecha"
        writeRoles={['vendedor']} onCreate={(r) => setNueva(() => r)} createText="+ Nueva orden"
        filtros={[{ name: 'estado', label: 'Estado', options: ESTADOS_OV }]}
        onRowClick={(r, recargar) => setDetalle({ id: r.id, recargar })}
        columns={[
          { key: 'folio', header: 'Folio', sort: 'folio' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'cliente_id', header: 'Cliente', render: (r) => <Ref de="cliente" id={r.cliente_id} /> },
          { key: 'comision', header: 'Comisión', numeric: true, render: (r) => dinero(r.comision) }, { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> },
        ]} />
      {nueva && <NuevoDocumento tipo="orden" onClose={() => setNueva(null)} onDone={nueva} />}
      {detalle && <DetalleOrdenVenta id={detalle.id} onClose={() => setDetalle(null)} onChanged={detalle.recargar} />}
    </>
  )
}

function DetalleOrdenVenta({ id, onClose, onChanged }: { id: string; onClose: () => void; onChanged: () => void }) {
  const { data, loading, error, reload } = useFetch<Row>(`/ventas/ordenes/${id}`)
  const { puede } = useAuth()
  const { ejecutar, ocupado } = useAccion()
  const [dialogo, setDialogo] = useState<'cancelar' | 'facturar' | 'envio' | 'pago' | null>(null)
  const cambio = () => { reload(); onChanged() }
  const accion = async (ruta: string, ok: string) => { if (await ejecutar(() => api.post(ruta), ok)) cambio() }
  const e = data?.estado as string | undefined
  const envio = data?.envio as Row | null | undefined
  const factura = data?.factura as Row | null | undefined
  return (
    <>
      <Modal title={data ? `Orden ${data.folio}` : 'Orden de venta'} wide onClose={onClose}
        footer={data && <>
          {e === 'confirmada' && puede('vendedor', 'contador') && <button className="btn primary" disabled={ocupado} onClick={() => setDialogo('facturar')}>Facturar</button>}
          {e === 'confirmada' && puede('vendedor') && <button className="btn danger" onClick={() => setDialogo('cancelar')}>Cancelar orden</button>}
          {e === 'facturada' && !envio && puede('almacenista', 'vendedor') && <button className="btn primary" onClick={() => setDialogo('envio')}>Preparar envío</button>}
          {envio?.estado === 'preparado' && puede('almacenista') && <button className="btn primary" disabled={ocupado} onClick={() => accion(`/ventas/envios/${envio.id}/despachar`, 'Envío despachado (inventario descontado)')}>Despachar</button>}
          {envio?.estado === 'en_camino' && puede('almacenista', 'vendedor') && <button className="btn primary" disabled={ocupado} onClick={() => accion(`/ventas/envios/${envio.id}/entregar`, 'Entrega confirmada')}>Marcar entregado</button>}
          {factura && Number(factura.saldo) > 0 && puede('vendedor', 'contador') && <button className="btn" onClick={() => setDialogo('pago')}>Registrar pago</button>}
        </>}>
        {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
        {data && <>
          <Detalle items={[['Cliente', <Ref de="cliente" id={data.cliente_id} />], ['Fecha', fecha(data.fecha)], ['Estado', <Badge estado={data.estado} />], ['Comisión', dinero(data.comision)]]} />
          <DataTable rows={data.lineas} columns={columnasLineas} /><div style={{ height: 14 }} /><Totales d={data} />
          {factura && <div className="card card-pad" style={{ marginBottom: 12 }}><strong>Factura {factura.folio}</strong>
            <Detalle items={[['Total', dinero(factura.total)], ['Pagado', dinero(factura.pagado)], ['Saldo', dinero(factura.saldo)], ['Estado', <Badge tono={factura.pagada ? 'verde' : 'ambar'} texto={factura.pagada ? 'Pagada' : 'Pendiente'} />]]} /></div>}
          {envio && <div className="card card-pad"><strong>Envío {envio.remision}</strong>
            <Detalle items={[['Estado', <Badge estado={envio.estado} />], ['Guía', envio.guia], ['Ruta', envio.ruta_id ? <Ref de="ruta" id={envio.ruta_id} /> : '—']]} /></div>}
        </>}
      </Modal>
      {dialogo === 'cancelar' && <ConfirmDialog title="Cancelar orden" danger confirmText="Sí, cancelar" message="Se liberará el inventario apartado."
        onCancel={() => setDialogo(null)} onConfirm={async () => { await accion(`/ventas/ordenes/${id}/cancelar`, 'Orden cancelada'); setDialogo(null) }} />}
      {dialogo === 'facturar' && <ConfirmDialog title="Facturar orden" confirmText="Facturar" message="Se generará la factura con IVA y su póliza contable."
        onCancel={() => setDialogo(null)} onConfirm={async () => { await accion(`/ventas/ordenes/${id}/facturar`, 'Factura generada'); setDialogo(null) }} />}
      {dialogo === 'envio' && <FormModal title="Preparar envío" submitText="Crear envío" onClose={() => setDialogo(null)}
        fields={[{ name: 'ruta_id', label: 'Ruta (si se omite: la del cliente)', type: 'remote', ref: 'ruta' }, { name: 'guia', label: 'Guía de rastreo', type: 'text' }]}
        onSubmit={async (p) => { await api.post(`/ventas/ordenes/${id}/envio`, p); cambio() }} />}
      {dialogo === 'pago' && factura && <PagarFactura factura={factura} onClose={() => setDialogo(null)} onDone={cambio} />}
    </>
  )
}

function PagarFactura({ factura, onClose, onDone }: { factura: Row; onClose: () => void; onDone: () => void }) {
  return (
    <FormModal title={`Pago de la factura ${factura.folio}`} submitText="Registrar pago" onClose={onClose}
      fields={[{ ...CAMPOS_PAGO[0], help: `Saldo pendiente: ${dinero(factura.saldo)}` }, CAMPOS_PAGO[1]]}
      onSubmit={async (p) => {
        if (Number(p.monto) > Number(factura.saldo)) throw new Error(`El pago excede el saldo pendiente (${dinero(factura.saldo)}).`)
        await api.post(`/ventas/facturas/${factura.id}/pagos`, p); onDone()
      }} />
  )
}

export function Facturas() {
  const [pagando, setPagando] = useState<{ f: Row; recargar: () => void } | null>(null)
  const { puede } = useAuth()
  return (
    <>
      <ResourcePage title="Facturas y cobros" subtitle="Facturas emitidas y su saldo" path="/ventas/facturas" searchPlaceholder="Buscar por folio o cliente" defaultSort="-fecha"
        filtros={[{ name: 'pagada', label: 'Pago', options: [{ value: 'false', label: 'Pendientes' }, { value: 'true', label: 'Pagadas' }] }]}
        columns={[
          { key: 'folio', header: 'Factura', sort: 'folio' }, { key: 'orden_folio', header: 'Orden' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'cliente', header: 'Cliente' }, { key: 'total', header: 'Total', numeric: true, sort: 'total', render: (r) => dinero(r.total) },
          { key: 'pagado', header: 'Pagado', numeric: true, render: (r) => dinero(r.pagado) }, { key: 'saldo', header: 'Saldo', numeric: true, sort: 'saldo', render: (r) => dinero(r.saldo) },
          { key: 'pagada', header: 'Estado', render: (r) => <Badge tono={r.pagada ? 'verde' : 'ambar'} texto={r.pagada ? 'Pagada' : 'Pendiente'} /> },
        ]}
        rowActions={(r, recargar) => !r.pagada && puede('vendedor', 'contador') && <button className="btn sm" onClick={() => setPagando({ f: r, recargar })}>Registrar pago</button>} />
      {pagando && <PagarFactura factura={pagando.f} onClose={() => setPagando(null)} onDone={pagando.recargar} />}
    </>
  )
}

export function CuentasPorCobrar() {
  const { data, loading, error } = useFetch<Row>('/ventas/cuentas-por-cobrar')
  if (loading) return <Spinner />
  if (error || !data) return <Alert>{error ?? 'Sin datos'}</Alert>
  return (
    <>
      <PageHeader title="Cuentas por cobrar" subtitle="Facturas con saldo pendiente y su antigüedad" />
      <div className="kpis">
        <KpiCard label="Total por cobrar" value={dinero(data.total)} />
        {Object.entries(data.por_antiguedad as Row).map(([k, v]) => <KpiCard key={k} label={k} value={dinero(v)} tono={Number(v) > 0 && k !== '0-30' && k !== '0-30 días' ? 'ambar' : undefined} />)}
      </div>
      <div className="card"><DataTable rows={data.facturas} empty="No hay saldos pendientes." columns={[
        { key: 'folio', header: 'Factura' }, { key: 'cliente', header: 'Cliente' }, { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) },
        { key: 'dias', header: 'Días', numeric: true }, { key: 'antiguedad', header: 'Antigüedad' }, { key: 'saldo', header: 'Saldo', numeric: true, render: (r) => dinero(r.saldo) },
      ]} /></div>
    </>
  )
}
