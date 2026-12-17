import { Alert, KpiCard, PageHeader, Spinner, Badge } from '../components/ui'
import { DataTable } from '../components/DataTable'
import { useAuth } from '../lib/auth'
import { dinero, entero, fecha } from '../lib/format'
import { useFetch } from '../hooks/data'
import type { Row } from '../lib/form'

export default function Dashboard() {
  const { usuario, puede } = useAuth()
  const veTablero = puede('gerente', 'contador')
  const { data, error, loading } = useFetch<Row>(veTablero ? '/reportes/tablero' : null)

  if (!veTablero) {
    return (
      <>
        <PageHeader title="Bienvenido" subtitle={usuario?.email} />
        <Alert kind="info">Usa el menú de la izquierda para entrar a los módulos que tu rol permite: {usuario?.roles.join(', ') || 'ninguno asignado'}.</Alert>
      </>
    )
  }
  if (loading) return <Spinner />
  if (error || !data) return <Alert>{error ?? 'No se pudo cargar el tablero.'}</Alert>
  const r = data.resultado_mes as Row
  const estados = (m: Row) => Object.entries(m).map(([k, n]) => <span key={k} style={{ marginRight: 8 }}><Badge estado={k} /> {String(n)}</span>)

  return (
    <>
      <PageHeader title="Tablero" subtitle={`Indicadores al ${fecha(data.fecha)}`} />
      <div className="kpis">
        <KpiCard label="Ventas del mes (sin IVA)" value={dinero(data.ventas_mes)} hint={`${entero(data.facturas_mes)} ${Number(data.facturas_mes) === 1 ? "factura" : "facturas"}`} />
        <KpiCard label="Utilidad del mes" value={dinero(r.utilidad)} tono={Number(r.utilidad) < 0 ? 'rojo' : 'verde'}
          hint={r.margen_operativo_pct != null ? `Margen ${r.margen_operativo_pct} %` : 'Sin ingresos aún'} />
        <KpiCard label="Por cobrar" value={dinero(data.por_cobrar)} />
        <KpiCard label="Por pagar" value={dinero(data.por_pagar)} tono={Number(data.por_pagar_vencido) > 0 ? 'ambar' : undefined}
          hint={Number(data.por_pagar_vencido) > 0 ? `${dinero(data.por_pagar_vencido)} vencido` : 'Nada vencido'} />
        <KpiCard label="Valor del inventario" value={dinero(data.valor_inventario)} />
        <KpiCard label="Productos bajo mínimo" value={entero(data.productos_bajo_minimo)} tono={Number(data.productos_bajo_minimo) > 0 ? 'rojo' : 'verde'}
          hint={`${entero(data.alertas_abiertas)} alertas abiertas`} />
      </div>
      <div className="grid-2">
        <div className="card card-pad stack">
          <h2 style={{ fontSize: 15 }}>Órdenes de venta</h2>
          <div>{Object.keys(data.ordenes_venta).length ? estados(data.ordenes_venta) : <span className="muted">Sin órdenes</span>}</div>
          <h2 style={{ fontSize: 15 }}>Órdenes de compra</h2>
          <div>{Object.keys(data.ordenes_compra).length ? estados(data.ordenes_compra) : <span className="muted">Sin órdenes</span>}</div>
        </div>
        <div className="card">
          <div className="section-title">Mejores productos del mes</div>
          <DataTable rows={data.mejores_productos} empty="Aún no hay ventas este mes." columns={[
            { key: 'sku', header: 'SKU' }, { key: 'nombre', header: 'Producto' },
            { key: 'utilidad', header: 'Utilidad', numeric: true, render: (x) => dinero(x.utilidad) },
            { key: 'margen_pct', header: 'Margen', numeric: true, render: (x) => (x.margen_pct != null ? `${x.margen_pct} %` : '—') },
          ]} />
        </div>
      </div>
    </>
  )
}
