import { useState } from 'react'
import { NavLink, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../lib/auth'
import { menuPara } from '../lib/permissions'
import { useEffect } from 'react'

export function Layout() {
  const { usuario, salir } = useAuth()
  const [abierto, setAbierto] = useState(false)
  const loc = useLocation()
  useEffect(() => setAbierto(false), [loc.pathname])
  const menu = menuPara(usuario?.roles ?? [])
  return (
    <div className="shell">
      <aside className={`sidebar ${abierto ? 'open' : ''}`} aria-label="Menú principal">
        <div className="brand">TechSupply ERP<small>Solutions</small></div>
        {menu.map((g) => (
          <div className="nav-group" key={g.titulo}>
            <div className="nav-title">{g.titulo}</div>
            {g.items.map((i) => <NavLink key={i.to} to={i.to} end={i.to === '/'} className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>{i.label}</NavLink>)}
          </div>
        ))}
      </aside>
      <div className="main">
        <header className="topbar">
          <button className="btn sm menu-btn" onClick={() => setAbierto((a) => !a)} aria-label="Abrir menú">☰ Menú</button>
          <span className="who">{usuario?.email} · {usuario?.roles.join(', ') || 'sin rol'}</span>
          <button className="btn sm" onClick={salir}>Cerrar sesión</button>
        </header>
        <main className="content"><Outlet /></main>
      </div>
    </div>
  )
}
