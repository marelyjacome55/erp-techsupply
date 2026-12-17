import { Navigate, Route, Routes } from 'react-router-dom'
import { Layout } from './components/Layout'
import { RoleGate } from './components/RoleGate'
import { Alert, Spinner } from './components/ui'
import { useAuth } from './lib/auth'
import Dashboard from './pages/Dashboard'
import Login from './pages/Login'
import Catalogos from './pages/Catalogos'
import { Alertas, Analisis, Conteos, Existencias, Movimientos } from './pages/Inventario'
import { OrdenesCompra, Recepciones, Requisiciones } from './pages/Compras'
import { Cotizaciones, CuentasPorCobrar, Facturas, OrdenesVenta } from './pages/Ventas'
import { Asientos, Balanza, CuentasPorPagar, EstadosFinancieros, Mayor, Periodos, PlanCuentas, Presupuestos } from './pages/Contabilidad'
import { Asistencia, Nomina, Vacaciones } from './pages/RRHH'
import Reportes from './pages/Reportes'
import { Auditoria, Usuarios } from './pages/Seguridad'

const CONTA = ['contador', 'gerente']

function Privada() {
  const { usuario, cargando } = useAuth()
  if (cargando) return <Spinner text="Verificando sesión…" />
  if (!usuario) return <Navigate to="/login" replace />
  return <Layout />
}

const g = (roles: string[], el: JSX.Element) => <RoleGate roles={roles}>{el}</RoleGate>

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route element={<Privada />}>
        <Route index element={<Dashboard />} />
        <Route path="catalogos/empleados" element={g(['rrhh', 'gerente', 'contador'], <Catalogos tipo="empleados" />)} />
        <Route path="catalogos/:tipo" element={<Catalogos />} />
        <Route path="inventario/existencias" element={<Existencias />} />
        <Route path="inventario/movimientos" element={<Movimientos />} />
        <Route path="inventario/alertas" element={<Alertas />} />
        <Route path="inventario/conteos" element={<Conteos />} />
        <Route path="inventario/analisis" element={<Analisis />} />
        <Route path="compras/requisiciones" element={<Requisiciones />} />
        <Route path="compras/ordenes" element={<OrdenesCompra />} />
        <Route path="compras/recepciones" element={<Recepciones />} />
        <Route path="ventas/cotizaciones" element={<Cotizaciones />} />
        <Route path="ventas/ordenes" element={<OrdenesVenta />} />
        <Route path="ventas/facturas" element={<Facturas />} />
        <Route path="ventas/cuentas-por-cobrar" element={g(['vendedor', ...CONTA], <CuentasPorCobrar />)} />
        <Route path="contabilidad/asientos" element={g(CONTA, <Asientos />)} />
        <Route path="contabilidad/mayor" element={g(CONTA, <Mayor />)} />
        <Route path="contabilidad/balanza" element={g(CONTA, <Balanza />)} />
        <Route path="contabilidad/estados" element={g(CONTA, <EstadosFinancieros />)} />
        <Route path="contabilidad/cuentas-por-pagar" element={g(CONTA, <CuentasPorPagar />)} />
        <Route path="contabilidad/cuentas" element={g(CONTA, <PlanCuentas />)} />
        <Route path="contabilidad/periodos" element={g(CONTA, <Periodos />)} />
        <Route path="contabilidad/presupuestos" element={g(CONTA, <Presupuestos />)} />
        <Route path="rrhh/asistencia" element={g(['rrhh', 'gerente'], <Asistencia />)} />
        <Route path="rrhh/vacaciones" element={g(['rrhh', 'gerente'], <Vacaciones />)} />
        <Route path="rrhh/nomina" element={g(['rrhh', ...CONTA], <Nomina />)} />
        <Route path="seguridad/usuarios" element={g(['admin'], <Usuarios />)} />
        <Route path="seguridad/auditoria" element={g(CONTA, <Auditoria />)} />
        <Route path="reportes" element={g(['rrhh', 'almacenista', ...CONTA], <Reportes />)} />
        <Route path="*" element={<Alert kind="warn">La página no existe.</Alert>} />
      </Route>
    </Routes>
  )
}
