import { useState } from 'react'
import { Alert, PageHeader } from '../components/ui'
import { descargar } from '../lib/api'
import { useAuth } from '../lib/auth'
import { mesActual } from '../lib/format'
import { useAccion } from '../hooks/data'

interface Def { id: string; titulo: string; descripcion: string; path: string; roles: string[]; param?: 'rango' | 'dias' | 'mes' }

const REPORTES: Def[] = [
  { id: 'rotacion', titulo: 'Rotación de inventario y ABC', descripcion: 'Salidas, valor de consumo, rotación y clasificación A/B/C.', path: '/reportes/rotacion', roles: ['gerente', 'contador', 'almacenista'], param: 'dias' },
  { id: 'rentabilidad', titulo: 'Rentabilidad por producto', descripcion: 'Ingresos, costo, utilidad y margen de cada producto vendido.', path: '/reportes/rentabilidad', roles: ['gerente', 'contador'], param: 'rango' },
  { id: 'cxc', titulo: 'Cuentas por cobrar', descripcion: 'Facturas pendientes con antigüedad de saldos.', path: '/reportes/cuentas-por-cobrar', roles: ['gerente', 'contador'] },
  { id: 'balanza', titulo: 'Balanza de comprobación', descripcion: 'Debe, haber y saldo por cuenta.', path: '/reportes/balanza', roles: ['gerente', 'contador'], param: 'rango' },
  { id: 'nomina', titulo: 'Nómina del mes', descripcion: 'Sueldos, comisiones, descuentos y neto por empleado.', path: '/reportes/nomina', roles: ['rrhh', 'gerente', 'contador'], param: 'mes' },
]

function Tarjeta({ r }: { r: Def }) {
  const [desde, setDesde] = useState('')
  const [hasta, setHasta] = useState('')
  const [dias, setDias] = useState('90')
  const [mes, setMes] = useState(mesActual())
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  async function bajar(formato: 'pdf' | 'csv') {
    setError(null)
    const params: Record<string, string> = { formato }
    if (r.param === 'rango') {
      if (desde && hasta && desde > hasta) return setError('La fecha inicial no puede ser posterior a la final.')
      if (desde) params.desde = desde
      if (hasta) params.hasta = hasta
    }
    if (r.param === 'dias') {
      const n = Number(dias)
      if (!Number.isInteger(n) || n < 1 || n > 730) return setError('Los días deben estar entre 1 y 730.')
      params.dias = String(n)
    }
    if (r.param === 'mes') { if (!mes) return setError('Elige el mes.'); params.periodo = mes }
    await ejecutar(() => descargar(r.path, params, `${r.id}${r.param === 'mes' ? `-${mes}` : ''}.${formato}`), 'Descarga lista')
  }
  return (
    <div className="card card-pad stack">
      <div><h2 style={{ fontSize: 16 }}>{r.titulo}</h2><p className="muted" style={{ margin: '4px 0 0' }}>{r.descripcion}</p></div>
      {r.param === 'rango' && <div className="form-grid"><div className="field"><label>Desde</label><input className="input" type="date" value={desde} onChange={(e) => setDesde(e.target.value)} /></div><div className="field"><label>Hasta</label><input className="input" type="date" value={hasta} onChange={(e) => setHasta(e.target.value)} /></div></div>}
      {r.param === 'dias' && <div className="field"><label>Periodo (días)</label><input className="input" value={dias} onChange={(e) => setDias(e.target.value)} inputMode="numeric" /></div>}
      {r.param === 'mes' && <div className="field"><label>Mes</label><input className="input" type="month" value={mes} onChange={(e) => setMes(e.target.value)} /></div>}
      {error && <Alert kind="warn">{error}</Alert>}
      <div className="actions"><button className="btn primary" disabled={ocupado} onClick={() => bajar('pdf')}>Descargar PDF</button><button className="btn" disabled={ocupado} onClick={() => bajar('csv')}>Descargar CSV (Excel)</button></div>
    </div>
  )
}

export default function Reportes() {
  const { puede } = useAuth()
  const visibles = REPORTES.filter((r) => puede(...r.roles))
  return (
    <>
      <PageHeader title="Centro de reportes" subtitle="Descarga en PDF o en CSV para abrir en Excel" />
      {visibles.length === 0 ? <Alert kind="warn">Tu rol no tiene reportes disponibles.</Alert> : <div className="grid-2">{visibles.map((r) => <Tarjeta key={r.id} r={r} />)}</div>}
    </>
  )
}
