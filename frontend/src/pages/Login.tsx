import { useState, type FormEvent } from 'react'
import { Navigate } from 'react-router-dom'
import { Alert } from '../components/ui'
import { useAuth } from '../lib/auth'

export default function Login() {
  const { usuario, entrar } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [enviando, setEnviando] = useState(false)
  if (usuario) return <Navigate to="/" replace />

  async function enviar(e: FormEvent) {
    e.preventDefault()
    if (!email.trim() || !password) { setError('Escribe tu correo y tu contraseña.'); return }
    setEnviando(true)
    setError(null)
    try { await entrar(email.trim(), password) } catch (err) { setError((err as Error).message) } finally { setEnviando(false) }
  }

  return (
    <div className="login">
      <form className="card" onSubmit={enviar} noValidate>
        <h1 style={{ fontSize: 22 }}>TechSupply ERP</h1>
        <p className="muted" style={{ marginTop: 4 }}>Inicia sesión para continuar</p>
        {error && <Alert>{error}</Alert>}
        <div className="stack">
          <div className="field"><label htmlFor="email">Correo</label><input id="email" className="input" type="email" autoComplete="username" value={email} onChange={(e) => setEmail(e.target.value)} autoFocus /></div>
          <div className="field"><label htmlFor="pw">Contraseña</label><input id="pw" className="input" type="password" autoComplete="current-password" value={password} onChange={(e) => setPassword(e.target.value)} /></div>
          <button className="btn primary" type="submit" disabled={enviando}>{enviando ? 'Entrando…' : 'Entrar'}</button>
        </div>
      </form>
    </div>
  )
}
