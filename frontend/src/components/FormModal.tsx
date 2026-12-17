import { useState, type FormEvent } from 'react'
import { Alert, Modal } from './ui'
import { RemoteSelect } from './RemoteSelect'
import { construirPayload, validar, valoresIniciales, type Field, type Row } from '../lib/form'

/** Formulario genérico (crear/editar) construido a partir de una lista de campos. */
export function FormModal({ title, fields, row, onSubmit, onClose, submitText = 'Guardar' }: {
  title: string; fields: Field[]; row?: Row | null; onSubmit: (payload: Row) => Promise<void>; onClose: () => void; submitText?: string
}) {
  const editando = !!row
  const [values, setValues] = useState(() => valoresIniciales(fields, row))
  const [errores, setErrores] = useState<Record<string, string>>({})
  const [error, setError] = useState<string | null>(null)
  const [guardando, setGuardando] = useState(false)
  const visibles = fields.filter((f) => !(editando && f.onlyCreate))
  const poner = (name: string, v: string | boolean) => setValues((x) => ({ ...x, [name]: v }))

  async function enviar(e: FormEvent) {
    e.preventDefault()
    const errs = validar(fields, values, editando)
    setErrores(errs)
    if (Object.keys(errs).length) return
    setGuardando(true)
    setError(null)
    try {
      await onSubmit(construirPayload(fields, values, editando))
      onClose()
    } catch (err) {
      setError((err as Error).message)
    } finally {
      setGuardando(false)
    }
  }

  return (
    <Modal title={title} onClose={onClose}>
      <form onSubmit={enviar} noValidate>
        {error && <Alert>{error}</Alert>}
        <div className="form-grid">
          {visibles.map((f) => {
            const id = `f-${f.name}`
            const v = values[f.name]
            const completo = f.full || f.type === 'textarea'
            if (f.type === 'checkbox') {
              return <div key={f.name} className="field check"><input id={id} type="checkbox" checked={Boolean(v)} onChange={(e) => poner(f.name, e.target.checked)} /><label htmlFor={id} style={{ margin: 0 }}>{f.label}</label></div>
            }
            return (
              <div key={f.name} className={`field ${completo ? 'full' : ''}`}>
                <label htmlFor={id}>{f.label}{f.required && ' *'}</label>
                {f.type === 'textarea' ? <textarea id={id} className="textarea" rows={3} value={String(v)} onChange={(e) => poner(f.name, e.target.value)} />
                  : f.type === 'select' ? (
                    <select id={id} className="select" value={String(v)} onChange={(e) => poner(f.name, e.target.value)}>
                      <option value="">Selecciona…</option>
                      {f.options?.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
                    </select>
                  ) : f.type === 'remote' ? <RemoteSelect id={id} de={f.ref!} value={String(v)} onChange={(x) => poner(f.name, x)} />
                    : <input id={id} className="input" value={String(v)} placeholder={f.placeholder}
                      type={f.type === 'date' ? 'date' : f.type === 'month' ? 'month' : 'text'}
                      inputMode={f.type === 'number' ? 'numeric' : f.type === 'money' ? 'decimal' : undefined}
                      onChange={(e) => poner(f.name, e.target.value)} />}
                {f.help && !errores[f.name] && <div className="help">{f.help}</div>}
                {errores[f.name] && <div className="err">{errores[f.name]}</div>}
              </div>
            )
          })}
        </div>
        <div className="modal-foot" style={{ margin: '18px -18px -18px' }}>
          <button type="button" className="btn" onClick={onClose}>Cancelar</button>
          <button type="submit" className="btn primary" disabled={guardando}>{guardando ? 'Guardando…' : submitText}</button>
        </div>
      </form>
    </Modal>
  )
}
