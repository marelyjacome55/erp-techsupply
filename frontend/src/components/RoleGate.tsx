import type { ReactNode } from 'react'
import { useAuth } from '../lib/auth'
import { Alert } from './ui'

/** Muestra su contenido solo a los roles indicados (el administrador siempre pasa). */
export function RoleGate({ roles, children, aviso = true }: { roles: string[]; children: ReactNode; aviso?: boolean }) {
  const { puede } = useAuth()
  if (puede(...roles)) return <>{children}</>
  return aviso ? <Alert kind="warn">Tu rol no tiene acceso a esta sección.</Alert> : null
}
