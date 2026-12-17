import { fireEvent, render, screen, waitFor } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { DataTable } from '../components/DataTable'
import { Pagination } from '../components/Pagination'
import { FormModal } from '../components/FormModal'
import { RoleGate } from '../components/RoleGate'
import { ConfirmDialog, ToastProvider } from '../components/ui'
import { AuthProvider } from '../lib/auth'
import Login from '../pages/Login'

describe('DataTable', () => {
  const columnas = [{ key: 'nombre', header: 'Nombre', sort: 'nombre' }, { key: 'precio', header: 'Precio', numeric: true }]
  it('muestra filas y mensaje de vacío', () => {
    const { rerender } = render(<DataTable columns={columnas} rows={[{ id: '1', nombre: 'Cable', precio: 5 }]} />)
    expect(screen.getByText('Cable')).toBeInTheDocument()
    rerender(<DataTable columns={columnas} rows={[]} empty="Nada por aquí" />)
    expect(screen.getByText('Nada por aquí')).toBeInTheDocument()
  })
  it('ordena al hacer clic en una columna ordenable', () => {
    const onSort = vi.fn()
    render(<DataTable columns={columnas} rows={[{ id: '1', nombre: 'A', precio: 1 }]} onSort={onSort} sort="nombre" />)
    fireEvent.click(screen.getByText(/Nombre/))
    expect(onSort).toHaveBeenCalledWith('nombre')
    expect(screen.getByText(/Nombre ▲/)).toBeInTheDocument()
  })
})

describe('Pagination', () => {
  it('navega y desactiva los extremos', () => {
    const onChange = vi.fn()
    render(<Pagination total={40} limit={15} offset={0} onChange={onChange} />)
    expect(screen.getByText('Mostrando 1–15 de 40')).toBeInTheDocument()
    expect(screen.getByText('← Anterior')).toBeDisabled()
    fireEvent.click(screen.getByText('Siguiente →'))
    expect(onChange).toHaveBeenCalledWith(15)
  })
})

describe('FormModal', () => {
  it('no envía si faltan campos obligatorios y muestra el error del campo', async () => {
    const onSubmit = vi.fn().mockResolvedValue(undefined)
    render(<FormModal title="Nuevo" fields={[{ name: 'nombre', label: 'Nombre', type: 'text', required: true }]} onSubmit={onSubmit} onClose={() => undefined} />)
    fireEvent.click(screen.getByText('Guardar'))
    expect(await screen.findByText('Este campo es obligatorio')).toBeInTheDocument()
    expect(onSubmit).not.toHaveBeenCalled()
  })
  it('envía el cuerpo limpio y muestra el error del servidor sin cerrarse', async () => {
    const onSubmit = vi.fn().mockRejectedValue(new Error('Ya existe un registro con ese valor'))
    render(<FormModal title="Nuevo" fields={[{ name: 'nombre', label: 'Nombre', type: 'text', required: true }]} onSubmit={onSubmit} onClose={() => undefined} />)
    fireEvent.change(screen.getByLabelText(/Nombre/), { target: { value: '  Ana  ' } })
    fireEvent.click(screen.getByText('Guardar'))
    expect(await screen.findByText('Ya existe un registro con ese valor')).toBeInTheDocument()
    expect(onSubmit).toHaveBeenCalledWith({ nombre: 'Ana' })
  })
})

describe('ConfirmDialog', () => {
  it('confirma o cancela', async () => {
    const ok = vi.fn(), no = vi.fn()
    render(<ConfirmDialog title="Seguro" message="¿Continuar?" onConfirm={ok} onCancel={no} />)
    fireEvent.click(screen.getByText('Cancelar')); expect(no).toHaveBeenCalled()
    fireEvent.click(screen.getByText('Confirmar')); await waitFor(() => expect(ok).toHaveBeenCalled())
  })
})

describe('sesión', () => {
  beforeEach(() => { sessionStorage.clear() })
  afterEach(() => { vi.restoreAllMocks() })
  const envoltura = (ui: React.ReactNode) => <MemoryRouter><ToastProvider><AuthProvider>{ui}</AuthProvider></ToastProvider></MemoryRouter>

  it('el login muestra el error del servidor con credenciales malas', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: false, status: 401, json: async () => ({ detail: 'x' }) }))
    render(envoltura(<Login />))
    fireEvent.change(screen.getByLabelText('Correo'), { target: { value: 'a@b.com' } })
    fireEvent.change(screen.getByLabelText('Contraseña'), { target: { value: 'mala' } })
    fireEvent.click(screen.getByText('Entrar'))
    expect(await screen.findByText('Correo o contraseña incorrectos.')).toBeInTheDocument()
  })
  it('el login pide los dos datos antes de llamar al servidor', async () => {
    const f = vi.fn(); vi.stubGlobal('fetch', f)
    render(envoltura(<Login />))
    fireEvent.click(screen.getByText('Entrar'))
    expect(await screen.findByText('Escribe tu correo y tu contraseña.')).toBeInTheDocument()
    expect(f).not.toHaveBeenCalled()
  })
  it('RoleGate esconde el contenido a quien no tiene el rol', async () => {
    sessionStorage.setItem('erp.token', 't')
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue({ ok: true, status: 200, json: async () => ({ id: '1', email: 'v@x.com', roles: ['vendedor'] }) }))
    render(envoltura(<><RoleGate roles={['vendedor']}><p>Para vendedores</p></RoleGate><RoleGate roles={['contador']}><p>Para contadores</p></RoleGate></>))
    expect(await screen.findByText('Para vendedores')).toBeInTheDocument()
    expect(screen.queryByText('Para contadores')).not.toBeInTheDocument()
    expect(screen.getByText('Tu rol no tiene acceso a esta sección.')).toBeInTheDocument()
  })
})
