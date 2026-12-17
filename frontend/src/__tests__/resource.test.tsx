import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ToastProvider } from '../components/ui'
import { AuthProvider } from '../lib/auth'
import Catalogos from '../pages/Catalogos'
import { Layout } from '../components/Layout'

const PROVEEDORES = [{ id: 'p1', nombre: 'Proveedor Uno', contacto: 'Luis', condiciones_pago: '30 días', evaluacion: 4, activo: true }]
let roles: string[]
let llamadas: { url: string; method: string; body?: string }[]

function respuesta(data: unknown, status = 200) { return Promise.resolve({ ok: status < 400, status, json: async () => data }) }

beforeEach(() => {
  sessionStorage.setItem('erp.token', 't')
  roles = ['comprador']
  llamadas = []
  vi.stubGlobal('fetch', vi.fn((url: string, init?: RequestInit) => {
    llamadas.push({ url, method: init?.method ?? 'GET', body: init?.body as string | undefined })
    if (url.includes('/me')) return respuesta({ id: '1', email: 'c@erp.test', roles })
    if (init?.method === 'DELETE') return respuesta(null, 204)
    if (url.includes('/proveedores')) return respuesta({ items: PROVEEDORES, total: 1, limit: 15, offset: 0 })
    return respuesta({ items: [], total: 0, limit: 15, offset: 0 })
  }))
})
afterEach(() => { vi.restoreAllMocks(); sessionStorage.clear() })

const montar = (ruta = '/catalogos/proveedores') => render(
  <MemoryRouter initialEntries={[ruta]}><ToastProvider><AuthProvider>
    <Routes><Route element={<Layout />}><Route path="catalogos/:tipo" element={<Catalogos />} /></Route></Routes>
  </AuthProvider></ToastProvider></MemoryRouter>,
)

describe('ResourcePage (catálogo de proveedores)', () => {
  it('lista los registros y ofrece alta/edición a quien tiene permiso de escritura', async () => {
    montar()
    expect(await screen.findByText('Proveedor Uno')).toBeInTheDocument()
    expect(screen.getByText('4 / 5')).toBeInTheDocument()
    expect(screen.getByText('+ Nuevo proveedor')).toBeInTheDocument()
    expect(screen.getByText('Editar')).toBeInTheDocument()
  })
  it('oculta los botones de escritura a un rol sin permiso', async () => {
    roles = ['vendedor']
    montar()
    expect(await screen.findByText('Proveedor Uno')).toBeInTheDocument()
    expect(screen.queryByText('+ Nuevo proveedor')).not.toBeInTheDocument()
    expect(screen.queryByText('Editar')).not.toBeInTheDocument()
  })
  it('crea un registro con POST y recarga la lista', async () => {
    montar()
    fireEvent.click(await screen.findByText('+ Nuevo proveedor'))
    fireEvent.change(screen.getByLabelText(/Nombre/), { target: { value: 'Nuevo SA' } })
    fireEvent.click(screen.getByText('Guardar'))
    await waitFor(() => expect(llamadas.some((l) => l.method === 'POST' && l.url.endsWith('/api/v1/proveedores'))).toBe(true))
    const post = llamadas.find((l) => l.method === 'POST')!
    expect(JSON.parse(post.body!)).toMatchObject({ nombre: 'Nuevo SA', activo: true })
  })
  it('da de baja pidiendo confirmación', async () => {
    montar()
    fireEvent.click(await screen.findByText('Dar de baja'))
    expect(screen.getByText(/Si el registro ya tiene movimientos/)).toBeInTheDocument()
    expect(llamadas.some((l) => l.method === 'DELETE')).toBe(false)
    fireEvent.click(screen.getAllByText('Dar de baja')[1])
    await waitFor(() => expect(llamadas.some((l) => l.method === 'DELETE' && l.url.endsWith('/proveedores/p1'))).toBe(true))
  })
  it('busca con espera y manda el texto al servidor', async () => {
    montar()
    await screen.findByText('Proveedor Uno')
    fireEvent.change(screen.getByLabelText('Buscar'), { target: { value: 'hdmi' } })
    await waitFor(() => expect(llamadas.some((l) => l.url.includes('q=hdmi'))).toBe(true), { timeout: 2000 })
  })
  it('muestra el error del servidor si falla la carga', async () => {
    ;(fetch as unknown as ReturnType<typeof vi.fn>).mockImplementation((url: string) => (url.includes('/me') ? respuesta({ id: '1', email: 'c@erp.test', roles }) : respuesta({}, 500)))
    montar()
    expect(await screen.findByText('Error del servidor. Intenta de nuevo en un momento.')).toBeInTheDocument()
  })
})

describe('Catálogos', () => {
  it('avisa si el catálogo no existe', async () => {
    montar('/catalogos/inexistente')
    expect(await screen.findByText('Catálogo no encontrado.')).toBeInTheDocument()
  })
})

describe('Menú lateral', () => {
  it('solo muestra los módulos del rol', async () => {
    montar()
    await screen.findByText('Proveedor Uno')
    expect(screen.getAllByText('Órdenes de compra').length).toBeGreaterThan(0)
    expect(screen.queryByText('Balanza')).not.toBeInTheDocument()
  })
})
