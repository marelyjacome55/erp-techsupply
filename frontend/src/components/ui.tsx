/** Piezas visuales pequeñas y reutilizables: botón, insignia, modal, aviso, tarjeta de indicador, pestañas… */
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react'
import { etiqueta, tonoDe, type Tono } from '../lib/format'

export function Badge({ estado, tono, texto }: { estado?: string; tono?: Tono; texto?: string }) {
  const t = tono ?? tonoDe(estado ?? '')
  return <span className={`badge ${t}`}>{texto ?? etiqueta(estado ?? '')}</span>
}

export function PageHeader({ title, subtitle, children }: { title: string; subtitle?: string; children?: ReactNode }) {
  return (
    <div className="page-header">
      <div><h1>{title}</h1>{subtitle && <p>{subtitle}</p>}</div>
      {children && <div className="actions">{children}</div>}
    </div>
  )
}

export function Alert({ kind = 'error', children }: { kind?: 'error' | 'info' | 'ok' | 'warn'; children: ReactNode }) {
  return <div className={`alert ${kind}`} role={kind === 'error' ? 'alert' : 'status'}>{children}</div>
}

export function KpiCard({ label, value, hint, tono }: { label: string; value: ReactNode; hint?: ReactNode; tono?: Tono }) {
  return (
    <div className={`card kpi ${tono ?? ''}`}>
      <div className="label">{label}</div>
      <div className="value">{value}</div>
      {hint && <div className="hint">{hint}</div>}
    </div>
  )
}

export function Spinner({ text = 'Cargando…' }: { text?: string }) {
  return <div className="spinner" role="status">{text}</div>
}

export function Modal({ title, onClose, children, footer, wide }: {
  title: string; onClose: () => void; children: ReactNode; footer?: ReactNode; wide?: boolean
}) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  }, [onClose])
  return (
    <div className="overlay" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose() }}>
      <div className={`modal ${wide ? 'wide' : ''}`} role="dialog" aria-modal="true" aria-label={title}>
        <div className="modal-head"><h2>{title}</h2><button className="x" onClick={onClose} aria-label="Cerrar">×</button></div>
        <div className="modal-body">{children}</div>
        {footer && <div className="modal-foot">{footer}</div>}
      </div>
    </div>
  )
}

export function ConfirmDialog({ title, message, confirmText = 'Confirmar', danger, onConfirm, onCancel }: {
  title: string; message: ReactNode; confirmText?: string; danger?: boolean; onConfirm: () => void | Promise<void>; onCancel: () => void
}) {
  const [busy, setBusy] = useState(false)
  return (
    <Modal title={title} onClose={onCancel} footer={<>
      <button className="btn" onClick={onCancel}>Cancelar</button>
      <button className={`btn ${danger ? 'danger' : 'primary'}`} disabled={busy}
        onClick={async () => { setBusy(true); try { await onConfirm() } finally { setBusy(false) } }}>{confirmText}</button>
    </>}>
      <p style={{ margin: 0 }}>{message}</p>
    </Modal>
  )
}

export function Tabs<T extends string>({ tabs, value, onChange }: { tabs: { id: T; label: string }[]; value: T; onChange: (t: T) => void }) {
  return (
    <div className="tabs" role="tablist">
      {tabs.map((t) => (
        <button key={t.id} role="tab" aria-selected={t.id === value} className={`tab ${t.id === value ? 'active' : ''}`} onClick={() => onChange(t.id)}>{t.label}</button>
      ))}
    </div>
  )
}

export function Detalle({ items }: { items: [string, ReactNode][] }) {
  return <dl className="dl">{items.map(([k, v]) => <div key={k}><dt>{k}</dt><dd>{v ?? '—'}</dd></div>)}</dl>
}

// ---------- avisos (toasts) ----------
interface Aviso { id: number; texto: string; tipo: 'ok' | 'error' | 'info' }
const ToastCtx = createContext<{ avisar: (texto: string, tipo?: Aviso['tipo']) => void } | null>(null)

export function ToastProvider({ children }: { children: ReactNode }) {
  const [avisos, setAvisos] = useState<Aviso[]>([])
  const avisar = useCallback((texto: string, tipo: Aviso['tipo'] = 'info') => {
    const id = Date.now() + Math.random()
    setAvisos((a) => [...a, { id, texto, tipo }])
    setTimeout(() => setAvisos((a) => a.filter((x) => x.id !== id)), tipo === 'error' ? 7000 : 3500)
  }, [])
  return (
    <ToastCtx.Provider value={{ avisar }}>
      {children}
      <div className="toasts" aria-live="polite">{avisos.map((a) => <div key={a.id} className={`toast ${a.tipo}`}>{a.texto}</div>)}</div>
    </ToastCtx.Provider>
  )
}

export function useToast() {
  const c = useContext(ToastCtx)
  if (!c) throw new Error('useToast debe usarse dentro de ToastProvider')
  return c.avisar
}
