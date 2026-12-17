import { useState } from 'react'
import { DataTable } from '../components/DataTable'
import { FormModal } from '../components/FormModal'
import { Ref } from '../components/Ref'
import { RemoteSelect } from '../components/RemoteSelect'
import { ResourcePage } from '../components/ResourcePage'
import { Alert, Badge, ConfirmDialog, Detalle, KpiCard, Modal, PageHeader, Spinner, Tabs } from '../components/ui'
import { api, descargar } from '../lib/api'
import { useAuth } from '../lib/auth'
import { dinero, fecha, mesActual } from '../lib/format'
import type { Field, Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const ESTADOS_ASIST = [{ value: 'presente', label: 'Presente' }, { value: 'falta', label: 'Falta' }, { value: 'retardo', label: 'Retardo' }]
const CAMPOS_ASIST: Field[] = [
  { name: 'empleado_id', label: 'Empleado', type: 'remote', ref: 'empleado', required: true },
  { name: 'fecha', label: 'Fecha', type: 'date', required: true, help: 'No puede ser futura' },
  { name: 'estado', label: 'Estado', type: 'select', options: ESTADOS_ASIST, required: true, defaultValue: 'presente' },
]

export function Asistencia() {
  const [tab, setTab] = useState<'registro' | 'resumen'>('registro')
  return (
    <>
      <Tabs tabs={[{ id: 'registro', label: 'Registro diario' }, { id: 'resumen', label: 'Resumen mensual' }]} value={tab} onChange={setTab} />
      {tab === 'registro' ? (
        <ResourcePage title="Asistencia" subtitle="Presentes, retardos y faltas (cada falta descuenta 1/30 del sueldo en nómina)" path="/rrhh/asistencia" noSearch defaultSort="-fecha"
          writeRoles={['rrhh']} fields={CAMPOS_ASIST} createText="+ Registrar asistencia" deleteText="Eliminar" filtros={[{ name: 'estado', label: 'Estado', options: ESTADOS_ASIST }]}
          columns={[{ key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) }, { key: 'empleado_id', header: 'Empleado', render: (r) => <Ref de="empleado" id={r.empleado_id} /> },
            { key: 'estado', header: 'Estado', render: (r) => <Badge estado={r.estado} /> }]} />
      ) : <ResumenAsistencia />}
    </>
  )
}

function ResumenAsistencia() {
  const [periodo, setPeriodo] = useState(mesActual())
  const { data, loading, error } = useFetch<Row[]>(periodo ? '/rrhh/asistencia-resumen' : null, { periodo })
  return (
    <>
      <PageHeader title="Resumen de asistencia" subtitle="Por empleado y mes"><input className="input auto" type="month" value={periodo} onChange={(e) => setPeriodo(e.target.value)} aria-label="Mes" /></PageHeader>
      {error && <Alert>{error}</Alert>}
      <div className="card"><DataTable loading={loading} rows={data ?? []} columns={[{ key: 'empleado', header: 'Empleado' }, { key: 'presentes', header: 'Presentes', numeric: true }, { key: 'retardos', header: 'Retardos', numeric: true }, { key: 'faltas', header: 'Faltas', numeric: true }]} /></div>
    </>
  )
}

export function Vacaciones() {
  const { puede } = useAuth()
  const { ejecutar } = useAccion()
  const [nueva, setNueva] = useState<(() => void) | null>(null)
  const [saldo, setSaldo] = useState(false)
  const [cancelar, setCancelar] = useState<{ v: Row; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Vacaciones" subtitle="Solicitudes con validación de saldo (LFT) y de traslapes" path="/rrhh/vacaciones" noSearch defaultSort="-inicio"
        writeRoles={['rrhh']} onCreate={(r) => setNueva(() => r)} createText="+ Solicitar vacaciones"
        filtros={[{ name: 'aprobada', label: 'Estado', options: [{ value: 'false', label: 'Pendientes' }, { value: 'true', label: 'Aprobadas' }] }]}
        toolbar={() => <button className="btn" onClick={() => setSaldo(true)}>Consultar saldo</button>}
        columns={[{ key: 'empleado_id', header: 'Empleado', render: (r) => <Ref de="empleado" id={r.empleado_id} /> }, { key: 'inicio', header: 'Del', sort: 'inicio', render: (r) => fecha(r.inicio) }, { key: 'fin', header: 'Al', render: (r) => fecha(r.fin) },
          { key: 'dias', header: 'Días hábiles', numeric: true }, { key: 'aprobada', header: 'Estado', render: (r) => <Badge tono={r.aprobada ? 'verde' : 'ambar'} texto={r.aprobada ? 'Aprobada' : 'Pendiente'} /> }]}
        rowActions={(r, recargar) => !r.aprobada && <>
          {puede('rrhh', 'gerente') && <button className="btn sm" onClick={async () => { if (await ejecutar(() => api.post(`/rrhh/vacaciones/${r.id}/aprobar`), 'Vacaciones aprobadas')) recargar() }}>Aprobar</button>}
          {puede('rrhh') && <button className="btn sm danger" onClick={() => setCancelar({ v: r, recargar })}>Cancelar</button>}
        </>} />
      {nueva && <FormModal title="Solicitar vacaciones" submitText="Solicitar" onClose={() => setNueva(null)}
        fields={[{ name: 'empleado_id', label: 'Empleado', type: 'remote', ref: 'empleado', required: true }, { name: 'inicio', label: 'Primer día', type: 'date', required: true }, { name: 'fin', label: 'Último día', type: 'date', required: true, help: 'No puede cruzar de un año a otro' }]}
        onSubmit={async (p) => {
          if (String(p.fin) < String(p.inicio)) throw new Error('La fecha final no puede ser anterior a la inicial.')
          await api.post('/rrhh/vacaciones', p); nueva()
        }} />}
      {cancelar && <ConfirmDialog title="Cancelar solicitud" danger confirmText="Cancelar solicitud" message="Se eliminará la solicitud pendiente." onCancel={() => setCancelar(null)}
        onConfirm={async () => { if (await ejecutar(() => api.del(`/rrhh/vacaciones/${cancelar.v.id}`), 'Solicitud cancelada')) cancelar.recargar(); setCancelar(null) }} />}
      {saldo && <SaldoVacaciones onClose={() => setSaldo(false)} />}
    </>
  )
}

function SaldoVacaciones({ onClose }: { onClose: () => void }) {
  const [empleado, setEmpleado] = useState('')
  const [anio, setAnio] = useState(String(new Date().getFullYear()))
  const anioOk = /^\d{4}$/.test(anio) && Number(anio) >= 2000 && Number(anio) <= 2100
  const { data, loading, error } = useFetch<Row>(empleado && anioOk ? `/rrhh/empleados/${empleado}/vacaciones` : null, { anio })
  return (
    <Modal title="Saldo de vacaciones" onClose={onClose}>
      <div className="form-grid">
        <div className="field"><label>Empleado</label><RemoteSelect de="empleado" value={empleado} onChange={setEmpleado} /></div>
        <div className="field"><label>Año</label><input className="input" value={anio} onChange={(e) => setAnio(e.target.value)} inputMode="numeric" /></div>
      </div>
      <div style={{ marginTop: 16 }}>
        {loading && !data && <Spinner />}{error && <Alert>{error}</Alert>}
        {data && <Detalle items={[['Antigüedad (años)', data.anios_antiguedad], ['Días de derecho', data.dias_derecho], ['Aprobados', data.dias_aprobados], ['Pendientes', data.dias_pendientes], ['Disponibles', <strong>{data.dias_disponibles}</strong>]]} />}
      </div>
    </Modal>
  )
}

export function Nomina() {
  const [tab, setTab] = useState<'calculo' | 'historial'>('calculo')
  return (
    <>
      <Tabs tabs={[{ id: 'calculo', label: 'Calcular y generar' }, { id: 'historial', label: 'Historial' }]} value={tab} onChange={setTab} />
      {tab === 'calculo' ? <CalculoNomina /> : (
        <ResourcePage title="Historial de nómina" subtitle="Nóminas generadas" path="/rrhh/nomina" searchPlaceholder="Buscar por empleado" defaultSort="-periodo"
          columns={[{ key: 'periodo', header: 'Periodo', sort: 'periodo' }, { key: 'empleado', header: 'Empleado', sort: 'empleado' }, { key: 'puesto', header: 'Puesto' },
            { key: 'sueldo', header: 'Sueldo', numeric: true, render: (r) => dinero(r.sueldo) }, { key: 'comisiones', header: 'Comisiones', numeric: true, render: (r) => dinero(r.comisiones) },
            { key: 'descuento_faltas', header: 'Desc. faltas', numeric: true, render: (r) => dinero(r.descuento_faltas) }, { key: 'retenciones', header: 'Retenciones', numeric: true, render: (r) => dinero(r.retenciones) },
            { key: 'neto', header: 'Neto', numeric: true, sort: 'neto', render: (r) => dinero(r.neto) }]} />
      )}
    </>
  )
}

function CalculoNomina() {
  const [periodo, setPeriodo] = useState(mesActual())
  const [confirmar, setConfirmar] = useState(false)
  const { puede } = useAuth()
  const { ejecutar, ocupado } = useAccion()
  const { data, loading, error, reload } = useFetch<Row>(periodo ? '/rrhh/nomina-calculo' : null, { periodo })
  return (
    <>
      <PageHeader title="Nómina" subtitle="Vista previa del mes (sueldo + comisiones − faltas − retenciones). Al generarla se crea su póliza contable.">
        <input className="input auto" type="month" value={periodo} onChange={(e) => setPeriodo(e.target.value)} aria-label="Mes" />
        <button className="btn" disabled={!periodo} onClick={() => descargar('/reportes/nomina', { periodo, formato: 'pdf' }, `nomina-${periodo}.pdf`).catch(() => undefined)}>PDF</button>
        {puede('rrhh') && <button className="btn primary" disabled={!periodo || ocupado || !data?.filas.length} onClick={() => setConfirmar(true)}>Generar nómina</button>}
      </PageHeader>
      {error && <Alert>{error}</Alert>}
      {data && <div className="kpis"><KpiCard label="Total bruto" value={dinero(data.total_bruto)} /><KpiCard label="Retenciones" value={dinero(data.total_retenciones)} /><KpiCard label="Total neto a pagar" value={dinero(data.total_neto)} tono="verde" /></div>}
      <div className="card"><DataTable loading={loading} rows={data?.filas ?? []} empty="No hay empleados activos." columns={[
        { key: 'empleado', header: 'Empleado' }, { key: 'faltas', header: 'Faltas', numeric: true },
        { key: 'sueldo', header: 'Sueldo', numeric: true, render: (r) => dinero(r.sueldo) }, { key: 'comisiones', header: 'Comisiones', numeric: true, render: (r) => dinero(r.comisiones) },
        { key: 'descuento_faltas', header: 'Desc. faltas', numeric: true, render: (r) => dinero(r.descuento_faltas) }, { key: 'retenciones', header: 'Retenciones', numeric: true, render: (r) => dinero(r.retenciones) },
        { key: 'neto', header: 'Neto', numeric: true, render: (r) => dinero(r.neto) },
      ]} /></div>
      {confirmar && <ConfirmDialog title="Generar nómina" confirmText="Generar" message={`Se guardará la nómina de ${periodo} y se registrará su póliza contable. Solo se puede generar una vez por mes.`}
        onCancel={() => setConfirmar(false)} onConfirm={async () => { if (await ejecutar(() => api.post('/rrhh/nomina', { periodo }), 'Nómina generada')) reload(); setConfirmar(false) }} />}
    </>
  )
}
