import { useState } from 'react'
import { DataTable } from '../components/DataTable'
import { FormModal } from '../components/FormModal'
import { Ref } from '../components/Ref'
import { ResourcePage } from '../components/ResourcePage'
import { Alert, Badge, ConfirmDialog, Detalle, KpiCard, Modal, PageHeader, Spinner } from '../components/ui'
import { api, descargar, type Page } from '../lib/api'
import { useAuth } from '../lib/auth'
import { dinero, fecha, hoyISO } from '../lib/format'
import type { Field, Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const ESCRIBE = ['contador']
const TIPOS = ['activo', 'pasivo', 'capital', 'ingreso', 'gasto'].map((t) => ({ value: t, label: t.charAt(0).toUpperCase() + t.slice(1) }))
const MEDIOS = [{ value: 'efectivo', label: 'Efectivo' }, { value: 'transferencia', label: 'Transferencia' }, { value: 'tarjeta', label: 'Tarjeta' }]

/** Lista de cuentas contables (el valor es el código, que es lo que usa la API). */
function CuentaSelect({ value, onChange, label = 'Selecciona una cuenta…' }: { value: string; onChange: (v: string) => void; label?: string }) {
  const { data } = useFetch<Page<Row>>('/contabilidad/cuentas', { limit: 100, sort: 'codigo' })
  return (
    <select className="select" value={value} aria-label="Cuenta" onChange={(e) => onChange(e.target.value)}>
      <option value="">{label}</option>
      {data?.items.map((c) => <option key={c.id} value={c.codigo}>{c.codigo} · {c.nombre}</option>)}
    </select>
  )
}

function Rango({ desde, hasta, setDesde, setHasta }: { desde: string; hasta: string; setDesde: (v: string) => void; setHasta: (v: string) => void }) {
  return (
    <div className="actions">
      <label className="actions">Desde <input className="input auto" type="date" value={desde} onChange={(e) => setDesde(e.target.value)} /></label>
      <label className="actions">Hasta <input className="input auto" type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} /></label>
    </div>
  )
}
const rangoParams = (desde: string, hasta: string) => ({ desde: desde || undefined, hasta: hasta || undefined })
const rangoInvalido = (desde: string, hasta: string) => (desde && hasta && desde > hasta ? 'La fecha inicial no puede ser posterior a la final.' : null)

// ---------- Asientos ----------
interface LineaAs { cuenta: string; debe: string; haber: string }

export function Asientos() {
  const [nuevo, setNuevo] = useState<(() => void) | null>(null)
  const [detalle, setDetalle] = useState<string | null>(null)
  return (
    <>
      <ResourcePage title="Asientos contables" subtitle="Pólizas generadas por el sistema y asientos manuales" path="/contabilidad/asientos" searchPlaceholder="Buscar por número, descripción o referencia" defaultSort="-fecha"
        writeRoles={ESCRIBE} onCreate={(r) => setNuevo(() => r)} createText="+ Asiento manual" onRowClick={(r) => setDetalle(r.id)}
        columns={[
          { key: 'numero', header: 'Número', sort: 'numero' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'descripcion', header: 'Descripción' }, { key: 'referencia', header: 'Referencia' },
        ]} />
      {nuevo && <NuevoAsiento onClose={() => setNuevo(null)} onDone={nuevo} />}
      {detalle && <DetalleAsiento id={detalle} onClose={() => setDetalle(null)} />}
    </>
  )
}

export function totalesAsiento(lineas: LineaAs[]) {
  const c = (v: string) => Math.round((Number(v) || 0) * 100)
  const debe = lineas.reduce((a, l) => a + c(l.debe), 0)
  const haber = lineas.reduce((a, l) => a + c(l.haber), 0)
  return { debe: debe / 100, haber: haber / 100, cuadra: debe === haber && debe > 0 }
}

function NuevoAsiento({ onClose, onDone }: { onClose: () => void; onDone: () => void }) {
  const [descripcion, setDescripcion] = useState('')
  const [fechaA, setFechaA] = useState(hoyISO())
  const [referencia, setReferencia] = useState('')
  const [lineas, setLineas] = useState<LineaAs[]>([{ cuenta: '', debe: '', haber: '' }, { cuenta: '', debe: '', haber: '' }])
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  const t = totalesAsiento(lineas)
  const cambiar = (i: number, p: Partial<LineaAs>) => setLineas((ls) => ls.map((l, j) => (j === i ? { ...l, ...p } : l)))
  async function guardar() {
    if (descripcion.trim().length < 3) return setError('Escribe una descripción (mínimo 3 caracteres).')
    if (fechaA > hoyISO()) return setError('La fecha no puede ser futura.')
    const usadas = lineas.filter((l) => l.cuenta || l.debe || l.haber)
    if (usadas.length < 2) return setError('Un asiento necesita al menos 2 renglones.')
    for (const [i, l] of usadas.entries()) {
      if (!l.cuenta) return setError(`Renglón ${i + 1}: elige la cuenta.`)
      if ([l.debe, l.haber].some((v) => v && !/^\d+(\.\d{1,2})?$/.test(v))) return setError(`Renglón ${i + 1}: importe inválido.`)
      if (Number(l.debe || 0) > 0 && Number(l.haber || 0) > 0) return setError(`Renglón ${i + 1}: un renglón no puede tener debe y haber a la vez.`)
    }
    if (!totalesAsiento(usadas).cuadra) return setError('El asiento no cuadra: el debe debe ser igual al haber.')
    setError(null)
    const cuerpo = { descripcion: descripcion.trim(), fecha: fechaA, referencia: referencia.trim() || null, lineas: usadas.map((l) => ({ cuenta: l.cuenta, debe: l.debe || '0', haber: l.haber || '0' })) }
    if (await ejecutar(() => api.post('/contabilidad/asientos', cuerpo), 'Asiento registrado')) { onDone(); onClose() }
  }
  return (
    <Modal title="Asiento manual" wide onClose={onClose} footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado || !t.cuadra} onClick={guardar}>Registrar</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="form-grid" style={{ marginBottom: 14 }}>
        <div className="field full"><label>Descripción *</label><input className="input" value={descripcion} onChange={(e) => setDescripcion(e.target.value)} /></div>
        <div className="field"><label>Fecha</label><input className="input" type="date" value={fechaA} max={hoyISO()} onChange={(e) => setFechaA(e.target.value)} /></div>
        <div className="field"><label>Referencia</label><input className="input" value={referencia} onChange={(e) => setReferencia(e.target.value)} /></div>
      </div>
      <table className="lines">
        <thead><tr><th>Cuenta</th><th style={{ width: 130 }}>Debe</th><th style={{ width: 130 }}>Haber</th><th /></tr></thead>
        <tbody>{lineas.map((l, i) => (
          <tr key={i}>
            <td><CuentaSelect value={l.cuenta} onChange={(v) => cambiar(i, { cuenta: v })} /></td>
            <td><input className="input" aria-label="Debe" inputMode="decimal" value={l.debe} onChange={(e) => cambiar(i, { debe: e.target.value })} /></td>
            <td><input className="input" aria-label="Haber" inputMode="decimal" value={l.haber} onChange={(e) => cambiar(i, { haber: e.target.value })} /></td>
            <td><button className="btn sm" aria-label="Quitar" disabled={lineas.length <= 2} onClick={() => setLineas((ls) => ls.filter((_, j) => j !== i))}>✕</button></td>
          </tr>))}</tbody>
      </table>
      <div className="actions" style={{ marginTop: 10, justifyContent: 'space-between' }}>
        <button className="btn sm" onClick={() => setLineas((ls) => [...ls, { cuenta: '', debe: '', haber: '' }])}>+ Agregar renglón</button>
        <span>Debe {dinero(t.debe)} · Haber {dinero(t.haber)} · <Badge tono={t.cuadra ? 'verde' : 'rojo'} texto={t.cuadra ? 'Cuadra' : 'No cuadra'} /></span>
      </div>
    </Modal>
  )
}

function DetalleAsiento({ id, onClose }: { id: string; onClose: () => void }) {
  const { data, loading, error } = useFetch<Row>(`/contabilidad/asientos/${id}`)
  return (
    <Modal title={data ? `Asiento ${data.numero}` : 'Asiento'} wide onClose={onClose}>
      {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
      {data && <>
        <Detalle items={[['Fecha', fecha(data.fecha)], ['Descripción', data.descripcion], ['Referencia', data.referencia], ['Importe', dinero(data.total)]]} />
        <DataTable rows={data.lineas} columns={[
          { key: 'cuenta', header: 'Cuenta' }, { key: 'nombre', header: 'Nombre' },
          { key: 'debe', header: 'Debe', numeric: true, render: (r) => (Number(r.debe) ? dinero(r.debe) : '') }, { key: 'haber', header: 'Haber', numeric: true, render: (r) => (Number(r.haber) ? dinero(r.haber) : '') },
        ]} />
      </>}
    </Modal>
  )
}

// ---------- Libro mayor ----------
export function Mayor() {
  const [cuenta, setCuenta] = useState('')
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const invalido = rangoInvalido(desde, hasta)
  const { data, loading, error } = useFetch<Row>(cuenta && !invalido ? '/contabilidad/mayor' : null, { cuenta, ...rangoParams(desde, hasta) })
  return (
    <>
      <PageHeader title="Libro mayor" subtitle="Movimientos y saldo corrido de una cuenta" />
      <div className="card"><div className="toolbar">
        <div style={{ minWidth: 280 }}><CuentaSelect value={cuenta} onChange={setCuenta} /></div>
        <Rango desde={desde} hasta={hasta} setDesde={setDesde} setHasta={setHasta} />
      </div>
      {invalido && <div style={{ padding: 14 }}><Alert kind="warn">{invalido}</Alert></div>}
      {error && <div style={{ padding: 14 }}><Alert>{error}</Alert></div>}
      {!cuenta ? <div className="empty">Elige una cuenta para ver su mayor.</div> : (
        <DataTable loading={loading} rows={data?.movimientos ?? []} empty="Sin movimientos en el periodo." columns={[
          { key: 'fecha', header: 'Fecha', render: (r) => fecha(r.fecha) }, { key: 'numero', header: 'Asiento' }, { key: 'descripcion', header: 'Descripción' },
          { key: 'debe', header: 'Debe', numeric: true, render: (r) => (Number(r.debe) ? dinero(r.debe) : '') }, { key: 'haber', header: 'Haber', numeric: true, render: (r) => (Number(r.haber) ? dinero(r.haber) : '') },
          { key: 'saldo', header: 'Saldo', numeric: true, render: (r) => dinero(r.saldo) },
        ]} footer={data && <tr><td colSpan={5}>Saldo final ({data.naturaleza})</td><td className="num">{dinero(data.saldo_final)}</td></tr>} />
      )}</div>
    </>
  )
}

// ---------- Balanza ----------
export function Balanza() {
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const invalido = rangoInvalido(desde, hasta)
  const { data, loading, error } = useFetch<Row>(invalido ? null : '/contabilidad/balanza', rangoParams(desde, hasta))
  return (
    <>
      <PageHeader title="Balanza de comprobación" subtitle="Suma de debe y haber por cuenta"><Rango desde={desde} hasta={hasta} setDesde={setDesde} setHasta={setHasta} />
        <button className="btn" onClick={() => descargar('/reportes/balanza', { formato: 'pdf', ...rangoParams(desde, hasta) }, 'balanza.pdf').catch(() => undefined)}>Descargar PDF</button></PageHeader>
      {invalido && <Alert kind="warn">{invalido}</Alert>}{error && <Alert>{error}</Alert>}
      {data && <Alert kind={data.cuadra ? 'ok' : 'error'}>{data.cuadra ? 'La balanza cuadra: el debe es igual al haber.' : 'La balanza NO cuadra. Revisa los asientos.'}</Alert>}
      <div className="card"><DataTable loading={loading} rows={data?.filas ?? []} columns={[
        { key: 'codigo', header: 'Cuenta' }, { key: 'nombre', header: 'Nombre' }, { key: 'tipo', header: 'Tipo' },
        { key: 'debe', header: 'Debe', numeric: true, render: (r) => dinero(r.debe) }, { key: 'haber', header: 'Haber', numeric: true, render: (r) => dinero(r.haber) }, { key: 'saldo', header: 'Saldo', numeric: true, render: (r) => dinero(r.saldo) },
      ]} footer={data && <tr><td colSpan={3}>Totales</td><td className="num">{dinero(data.total_debe)}</td><td className="num">{dinero(data.total_haber)}</td><td /></tr>} /></div>
    </>
  )
}

// ---------- Estados financieros ----------
function Seccion({ titulo, filas, total }: { titulo: string; filas: Row[]; total: unknown }) {
  return (
    <div className="card">
      <div className="section-title">{titulo}</div>
      <DataTable rows={filas} empty="Sin cuentas con saldo." columns={[{ key: 'codigo', header: 'Cuenta' }, { key: 'nombre', header: 'Nombre' }, { key: 'saldo', header: 'Importe', numeric: true, render: (r) => dinero(r.saldo) }]}
        footer={<tr><td colSpan={2}>Total</td><td className="num">{dinero(total)}</td></tr>} />
    </div>
  )
}
export function EstadosFinancieros() {
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const invalido = rangoInvalido(desde, hasta)
  const { data, loading, error } = useFetch<Row>(invalido ? null : '/contabilidad/estados-financieros', rangoParams(desde, hasta))
  const er = data?.estado_resultados as Row | undefined
  const bg = data?.balance_general as Row | undefined
  return (
    <>
      <PageHeader title="Estados financieros" subtitle="Estado de resultados (del periodo) y balance general (acumulado)"><Rango desde={desde} hasta={hasta} setDesde={setDesde} setHasta={setHasta} /></PageHeader>
      {invalido && <Alert kind="warn">{invalido}</Alert>}{error && <Alert>{error}</Alert>}{loading && !data && <Spinner />}
      {er && bg && <div className="stack">
        <div className="kpis">
          <KpiCard label="Ingresos" value={dinero(er.total_ingresos)} /><KpiCard label="Gastos" value={dinero(er.total_gastos)} />
          <KpiCard label="Utilidad del periodo" value={dinero(er.utilidad)} tono={Number(er.utilidad) < 0 ? 'rojo' : 'verde'} />
          <KpiCard label="Balance" value={bg.cuadra ? 'Cuadra' : 'No cuadra'} tono={bg.cuadra ? 'verde' : 'rojo'} hint={`Activo ${dinero(bg.total_activo)}`} />
        </div>
        <div className="grid-2"><Seccion titulo="Ingresos" filas={er.ingresos} total={er.total_ingresos} /><Seccion titulo="Gastos" filas={er.gastos} total={er.total_gastos} /></div>
        <div className="grid-2"><Seccion titulo="Activos" filas={bg.activos} total={bg.total_activo} /><Seccion titulo="Pasivos" filas={bg.pasivos} total={bg.total_pasivo} /></div>
        <div className="grid-2"><Seccion titulo="Capital" filas={bg.capital} total={bg.total_capital} />
          <div className="card card-pad"><Detalle items={[['Utilidad acumulada', dinero(bg.utilidad_acumulada)], ['Total pasivo + capital', dinero(bg.total_pasivo_capital)]]} /></div></div>
      </div>}
    </>
  )
}

// ---------- Cuentas por pagar ----------
export function CuentasPorPagar() {
  const [pagando, setPagando] = useState<{ c: Row; recargar: () => void } | null>(null)
  const { puede } = useAuth()
  return (
    <>
      <ResourcePage title="Cuentas por pagar" subtitle="Se generan al recibir mercancía; vencen según las condiciones del proveedor" path="/contabilidad/cuentas-por-pagar" searchPlaceholder="Buscar por folio o proveedor" defaultSort="vencimiento"
        filtros={[{ name: 'vencida', label: 'Vencimiento', options: [{ value: 'true', label: 'Vencidas' }, { value: 'false', label: 'Vigentes' }] }]}
        columns={[
          { key: 'folio', header: 'Recepción' }, { key: 'proveedor', header: 'Proveedor' }, { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) },
          { key: 'vencimiento', header: 'Vence', sort: 'vencimiento', render: (r) => fecha(r.vencimiento) }, { key: 'monto', header: 'Monto', numeric: true, render: (r) => dinero(r.monto) },
          { key: 'pagado', header: 'Pagado', numeric: true, render: (r) => dinero(r.pagado) }, { key: 'saldo', header: 'Saldo', numeric: true, sort: 'saldo', render: (r) => dinero(r.saldo) },
          { key: 'vencida', header: 'Estado', render: (r) => (Number(r.saldo) <= 0 ? <Badge tono="verde" texto="Pagada" /> : <Badge tono={r.vencida ? 'rojo' : 'azul'} texto={r.vencida ? 'Vencida' : 'Vigente'} />) },
        ]}
        rowActions={(r, recargar) => Number(r.saldo) > 0 && puede('contador') && <button className="btn sm" onClick={() => setPagando({ c: r, recargar })}>Pagar</button>} />
      {pagando && <FormModal title={`Pago al proveedor ${pagando.c.proveedor}`} submitText="Registrar pago" onClose={() => setPagando(null)}
        fields={[{ name: 'monto', label: 'Monto', type: 'money', required: true, min: 0.01, help: `Saldo pendiente: ${dinero(pagando.c.saldo)}` }, { name: 'medio', label: 'Medio de pago', type: 'select', options: MEDIOS, required: true, defaultValue: 'transferencia' }]}
        onSubmit={async (p) => {
          if (Number(p.monto) > Number(pagando.c.saldo)) throw new Error(`El pago excede el saldo pendiente (${dinero(pagando.c.saldo)}).`)
          await api.post(`/contabilidad/cuentas-por-pagar/${pagando.c.id}/pagos`, p); pagando.recargar()
        }} />}
    </>
  )
}

// ---------- Plan de cuentas, periodos, presupuestos ----------
const CAMPOS_CUENTA: Field[] = [
  { name: 'codigo', label: 'Código', type: 'text', required: true, help: 'Solo dígitos (3 a 10), p. ej. 105' }, { name: 'nombre', label: 'Nombre', type: 'text', required: true },
  { name: 'tipo', label: 'Tipo', type: 'select', options: TIPOS, required: true },
  { name: 'naturaleza', label: 'Naturaleza', type: 'select', options: [{ value: 'deudora', label: 'Deudora' }, { value: 'acreedora', label: 'Acreedora' }], required: true, help: 'Activo y gasto son deudoras; pasivo, capital e ingreso acreedoras' },
  { name: 'nivel', label: 'Nivel', type: 'number', min: 1, max: 6, required: true, defaultValue: '1' },
]
export function PlanCuentas() {
  return (
    <ResourcePage title="Plan de cuentas" subtitle="Catálogo contable" path="/contabilidad/cuentas" searchPlaceholder="Buscar por código o nombre" defaultSort="codigo" writeRoles={ESCRIBE} fields={CAMPOS_CUENTA} createText="+ Nueva cuenta"
      filtros={[{ name: 'tipo', label: 'Tipo', options: TIPOS }]}
      columns={[{ key: 'codigo', header: 'Código', sort: 'codigo' }, { key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'tipo', header: 'Tipo', render: (r) => <Badge estado={r.tipo} tono="azul" /> }, { key: 'naturaleza', header: 'Naturaleza' }, { key: 'nivel', header: 'Nivel', numeric: true }]} />
  )
}

export function Periodos() {
  const { ejecutar } = useAccion()
  const [cerrar, setCerrar] = useState<{ p: Row; recargar: () => void } | null>(null)
  const { puede } = useAuth()
  return (
    <>
      <ResourcePage title="Periodos contables" subtitle="Un periodo cerrado ya no admite asientos" path="/contabilidad/periodos" noSearch defaultSort="-inicio"
        filtros={[{ name: 'cerrado', label: 'Estado', options: [{ value: 'false', label: 'Abiertos' }, { value: 'true', label: 'Cerrados' }] }]}
        columns={[{ key: 'nombre', header: 'Periodo' }, { key: 'inicio', header: 'Inicio', sort: 'inicio', render: (r) => fecha(r.inicio) }, { key: 'fin', header: 'Fin', render: (r) => fecha(r.fin) },
          { key: 'cerrado', header: 'Estado', render: (r) => <Badge tono={r.cerrado ? 'gris' : 'verde'} texto={r.cerrado ? 'Cerrado' : 'Abierto'} /> }]}
        rowActions={(r, recargar) => !r.cerrado && puede('contador') && <button className="btn sm" onClick={() => setCerrar({ p: r, recargar })}>Cerrar periodo</button>} />
      {cerrar && <ConfirmDialog title="Cerrar periodo" danger confirmText="Cerrar periodo" message={`Al cerrar ${cerrar.p.nombre} ya no se podrán registrar asientos en él. ¿Continuar?`}
        onCancel={() => setCerrar(null)} onConfirm={async () => { if (await ejecutar(() => api.post(`/contabilidad/periodos/${cerrar.p.id}/cerrar`), 'Periodo cerrado')) cerrar.recargar(); setCerrar(null) }} />}
    </>
  )
}

const CAMPOS_PRESUPUESTO: Field[] = [
  { name: 'departamento_id', label: 'Departamento', type: 'remote', ref: 'departamento', required: true },
  { name: 'ejercicio', label: 'Ejercicio (año)', type: 'number', required: true, min: 2000, max: 2100, defaultValue: String(new Date().getFullYear()) },
  { name: 'monto', label: 'Monto', type: 'money', required: true, min: 0 },
]
export function Presupuestos() {
  return (
    <ResourcePage title="Presupuestos" subtitle="Presupuesto anual por departamento" path="/contabilidad/presupuestos" noSearch defaultSort="-ejercicio" writeRoles={['contador', 'gerente']} fields={CAMPOS_PRESUPUESTO} createText="+ Nuevo presupuesto" deleteText="Eliminar"
      columns={[{ key: 'departamento_id', header: 'Departamento', render: (r) => <Ref de="departamento" id={r.departamento_id} /> }, { key: 'ejercicio', header: 'Ejercicio', sort: 'ejercicio' }, { key: 'monto', header: 'Monto', numeric: true, sort: 'monto', render: (r) => dinero(r.monto) }]} />
  )
}
