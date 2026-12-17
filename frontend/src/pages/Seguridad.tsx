import { useState } from 'react'
import { ResourcePage } from '../components/ResourcePage'
import { Alert, Badge, Detalle, Modal } from '../components/ui'
import { api } from '../lib/api'
import { fecha } from '../lib/format'
import type { Row } from '../lib/form'
import { useAccion, useFetch } from '../hooks/data'

const CORREO = /^[^@\s]+@[^@\s]+\.[^@\s]+$/

export function validarUsuario(v: { email: string; nombre: string; password: string; roles: string[] }, nuevo: boolean): string | null {
  if (nuevo && !CORREO.test(v.email.trim())) return 'Escribe un correo válido.'
  if (!v.nombre.trim()) return 'Escribe el nombre.'
  if (nuevo && v.password.length < 8) return 'La contraseña inicial debe tener al menos 8 caracteres.'
  if (v.roles.length === 0) return 'Elige al menos un rol.'
  return null
}

function UsuarioModal({ usuario, onClose, onDone }: { usuario: Row | null; onClose: () => void; onDone: () => void }) {
  const nuevo = !usuario
  const { data: roles } = useFetch<string[]>('/usuarios/roles')
  const [email, setEmail] = useState('')
  const [nombre, setNombre] = useState(usuario?.nombre ?? '')
  const [password, setPassword] = useState('')
  const [activo, setActivo] = useState<boolean>(usuario?.activo ?? true)
  const [sel, setSel] = useState<string[]>(usuario?.roles ?? [])
  const [error, setError] = useState<string | null>(null)
  const { ocupado, ejecutar } = useAccion()
  const alternar = (r: string) => setSel((s) => (s.includes(r) ? s.filter((x) => x !== r) : [...s, r]))

  async function guardar() {
    const e = validarUsuario({ email, nombre, password, roles: sel }, nuevo)
    if (e) return setError(e)
    setError(null)
    const ok = await ejecutar(() => (nuevo
      ? api.post('/usuarios', { email: email.trim(), nombre: nombre.trim(), password, roles: sel })
      : api.patch(`/usuarios/${usuario!.id}`, { nombre: nombre.trim(), activo, roles: sel })), nuevo ? 'Usuario creado' : 'Usuario actualizado')
    if (ok) { onDone(); onClose() }
  }

  return (
    <Modal title={nuevo ? 'Nuevo usuario' : `Editar ${usuario!.email}`} onClose={onClose}
      footer={<><button className="btn" onClick={onClose}>Cancelar</button><button className="btn primary" disabled={ocupado} onClick={guardar}>{nuevo ? 'Crear usuario' : 'Guardar'}</button></>}>
      {error && <Alert>{error}</Alert>}
      <div className="stack">
        {nuevo && <div className="field"><label htmlFor="u-email">Correo *</label><input id="u-email" className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} /></div>}
        <div className="field"><label htmlFor="u-nombre">Nombre *</label><input id="u-nombre" className="input" value={nombre} onChange={(e) => setNombre(e.target.value)} /></div>
        {nuevo && <div className="field"><label htmlFor="u-pw">Contraseña inicial *</label><input id="u-pw" className="input" type="password" autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} /><div className="help">Mínimo 8 caracteres. Compártela con la persona por un medio seguro.</div></div>}
        <div className="field"><label>Roles *</label>
          <div className="actions">{(roles ?? []).map((r) => <label key={r} className="actions"><input type="checkbox" checked={sel.includes(r)} onChange={() => alternar(r)} /> {r}</label>)}</div>
        </div>
        {!nuevo && <label className="actions"><input type="checkbox" checked={activo} onChange={(e) => setActivo(e.target.checked)} /> Cuenta activa (si se desmarca, ya no podrá entrar)</label>}
      </div>
    </Modal>
  )
}

export function Usuarios() {
  const [modal, setModal] = useState<{ usuario: Row | null; recargar: () => void } | null>(null)
  return (
    <>
      <ResourcePage title="Usuarios" subtitle="Altas, roles y acceso al sistema (solo administrador)" path="/usuarios" searchPlaceholder="Buscar por correo o nombre"
        writeRoles={['admin']} onCreate={(recargar) => setModal({ usuario: null, recargar })} createText="+ Nuevo usuario"
        columns={[
          { key: 'email', header: 'Correo' }, { key: 'nombre', header: 'Nombre' },
          { key: 'roles', header: 'Roles', render: (r) => <span className="actions">{(r.roles as string[]).map((x) => <Badge key={x} tono={x === 'admin' ? 'rojo' : 'azul'} texto={x} />)}</span> },
          { key: 'activo', header: 'Estado', render: (r) => <Badge tono={r.activo ? 'verde' : 'gris'} texto={r.activo ? 'Activo' : 'Desactivado'} /> },
        ]}
        rowActions={(r, recargar) => <button className="btn sm" onClick={() => setModal({ usuario: r, recargar })}>Editar</button>} />
      {modal && <UsuarioModal usuario={modal.usuario} onClose={() => setModal(null)} onDone={modal.recargar} />}
    </>
  )
}

const TABLAS = ['producto', 'proveedor', 'cliente', 'almacen', 'empleado', 'orden_compra', 'orden_venta', 'factura', 'pago', 'asiento', 'usuario', 'usuario_rol', 'nomina', 'stock', 'movimiento'].map((t) => ({ value: t, label: t }))

export function Auditoria() {
  const [ver, setVer] = useState<Row | null>(null)
  return (
    <>
      <ResourcePage title="Auditoría de cambios" subtitle="Quién cambió qué y cuándo (valores anteriores y nuevos)" path="/auditoria" noSearch defaultSort="-fecha"
        filtros={[{ name: 'tabla_origen', label: 'Tabla', options: TABLAS }, { name: 'accion', label: 'Acción', options: ['INSERT', 'UPDATE', 'DELETE'].map((a) => ({ value: a, label: a })) }]}
        onRowClick={(r) => setVer(r)}
        columns={[
          { key: 'fecha', header: 'Fecha', sort: 'fecha', render: (r) => fecha(r.fecha) }, { key: 'tabla_origen', header: 'Tabla' },
          { key: 'accion', header: 'Acción', render: (r) => <Badge tono={r.accion === 'DELETE' ? 'rojo' : r.accion === 'INSERT' ? 'verde' : 'ambar'} texto={r.accion} /> },
          { key: 'usuario_id', header: 'Usuario', render: (r) => (r.usuario_id ? String(r.usuario_id).slice(0, 8) : 'Sistema') },
          { key: 'registro_id', header: 'Registro', render: (r) => String(r.registro_id).slice(0, 8) },
        ]} />
      {ver && (
        <Modal title="Detalle del cambio" wide onClose={() => setVer(null)}>
          <Detalle items={[['Tabla', ver.tabla_origen], ['Acción', ver.accion], ['Fecha', fecha(ver.fecha)], ['Registro', ver.registro_id]]} />
          <div className="grid-2">
            <div><strong>Antes</strong><pre className="card card-pad" style={{ overflow: 'auto', fontSize: 12 }}>{ver.valores_anteriores ? JSON.stringify(ver.valores_anteriores, null, 2) : '—'}</pre></div>
            <div><strong>Después</strong><pre className="card card-pad" style={{ overflow: 'auto', fontSize: 12 }}>{ver.valores_nuevos ? JSON.stringify(ver.valores_nuevos, null, 2) : '—'}</pre></div>
          </div>
        </Modal>
      )}
    </>
  )
}
