import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import { api, configurarSesion, iniciarSesion } from './api'
import { canAccess } from './permissions'

export interface Usuario { id: string; email: string; roles: string[] }

interface Contexto {
  usuario: Usuario | null
  cargando: boolean
  entrar: (email: string, password: string) => Promise<void>
  salir: () => void
  puede: (...roles: string[]) => boolean
}

const AuthCtx = createContext<Contexto | null>(null)
const CLAVE = 'erp.token'

function leerToken(): string | null {
  try { return sessionStorage.getItem(CLAVE) } catch { return null }
}
function guardarToken(t: string | null) {
  try { if (t) sessionStorage.setItem(CLAVE, t); else sessionStorage.removeItem(CLAVE) } catch { /* modo privado */ }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(leerToken)
  const [usuario, setUsuario] = useState<Usuario | null>(null)
  const [cargando, setCargando] = useState<boolean>(!!leerToken())

  const salir = useCallback(() => {
    guardarToken(null)
    setToken(null)
    setUsuario(null)
  }, [])

  // El cliente HTTP lee el token actual y cierra la sesión si el servidor responde 401
  configurarSesion(() => token, salir)

  useEffect(() => {
    if (!token) { setCargando(false); return }
    let vigente = true
    api.get<Usuario>('/me')
      .then((u) => { if (vigente) setUsuario(u) })
      .catch(() => { if (vigente) salir() })
      .finally(() => { if (vigente) setCargando(false) })
    return () => { vigente = false }
  }, [token, salir])

  const entrar = useCallback(async (email: string, password: string) => {
    const t = await iniciarSesion(email, password)
    guardarToken(t)
    setCargando(true)
    setToken(t)
  }, [])

  const valor = useMemo<Contexto>(() => ({
    usuario, cargando, entrar, salir,
    puede: (...roles: string[]) => canAccess(usuario?.roles ?? [], roles),
  }), [usuario, cargando, entrar, salir])

  return <AuthCtx.Provider value={valor}>{children}</AuthCtx.Provider>
}

export function useAuth(): Contexto {
  const c = useContext(AuthCtx)
  if (!c) throw new Error('useAuth debe usarse dentro de AuthProvider')
  return c
}
