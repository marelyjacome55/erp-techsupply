import { describe, expect, it } from 'vitest'
import { buildQuery, mensajeDeError } from '../lib/api'
import { dinero, entero, etiqueta, fecha, hoyISO, mesActual, tonoDe } from '../lib/format'
import { canAccess, menuPara } from '../lib/permissions'
import { construirPayload, validar, valoresIniciales, type Field } from '../lib/form'
import { lineasAPayload } from '../components/LinesEditor'
import { totalesAsiento } from '../pages/Contabilidad'

describe('formato', () => {
  it('muestra importes en pesos y guiones cuando no hay dato', () => {
    expect(dinero('1234.5')).toBe('$1,234.50')
    expect(dinero(null)).toBe('—')
    expect(dinero('abc')).toBe('—')
    expect(entero(1500)).toBe('1,500')
  })
  it('formatea fechas sin correr el día por zona horaria', () => {
    expect(fecha('2026-12-17')).toBe('17/12/2026')
    expect(fecha(null)).toBe('—')
    expect(fecha('no-es-fecha')).toBe('no-es-fecha')
  })
  it('hoy y mes actual tienen el formato que espera la API', () => {
    expect(hoyISO()).toMatch(/^\d{4}-\d{2}-\d{2}$/)
    expect(mesActual()).toMatch(/^\d{4}-\d{2}$/)
  })
  it('asigna tonos y etiquetas a los estados', () => {
    expect(tonoDe('cancelada')).toBe('rojo')
    expect(tonoDe('entregada')).toBe('verde')
    expect(tonoDe('desconocido')).toBe('gris')
    expect(etiqueta('en_camino')).toBe('En camino')
  })
})

describe('permisos', () => {
  it('el administrador siempre pasa', () => expect(canAccess(['admin'], ['contador'])).toBe(true))
  it('exige alguno de los roles permitidos', () => {
    expect(canAccess(['vendedor'], ['contador', 'gerente'])).toBe(false)
    expect(canAccess(['gerente'], ['contador', 'gerente'])).toBe(true)
    expect(canAccess([], undefined)).toBe(true)
  })
  it('el menú oculta lo que el rol no puede ver', () => {
    const textos = (r: string[]) => menuPara(r).flatMap((g) => g.items.map((i) => i.label))
    expect(textos(['vendedor'])).not.toContain('Balanza')
    expect(textos(['vendedor'])).toContain('Órdenes de venta')
    expect(textos(['admin'])).toContain('Nómina')
    expect(textos(['contador'])).toContain('Balanza')
  })
})

describe('cliente de la API', () => {
  it('arma la query omitiendo vacíos', () => {
    expect(buildQuery({ q: 'hdmi', sort: '', limit: 10, x: undefined, a: false })).toBe('?q=hdmi&limit=10&a=false')
    expect(buildQuery()).toBe('')
  })
  it('traduce errores de validación de FastAPI', () => {
    const cuerpo = { detail: [{ loc: ['body', 'precio'], msg: 'x', type: 'greater_than_equal', ctx: { ge: 0 } }, { loc: ['body', 'nombre'], msg: 'Field required', type: 'missing' }] }
    expect(mensajeDeError(cuerpo, 422)).toBe('precio: debe ser al menos 0. nombre: es obligatorio')
  })
  it('usa el texto del servidor para errores de negocio', () => expect(mensajeDeError({ detail: 'Crédito insuficiente' }, 409)).toBe('Crédito insuficiente'))
  it('da mensajes por código si no hay detalle', () => {
    expect(mensajeDeError(null, 403)).toMatch(/permiso/)
    expect(mensajeDeError(null, 500)).toMatch(/servidor/)
  })
  it('quita el prefijo «Value error» de reglas propias', () => {
    expect(mensajeDeError({ detail: [{ loc: ['body'], msg: 'Value error, El asiento no cuadra', type: 'value_error' }] }, 422)).toBe('El asiento no cuadra')
  })
})

describe('formularios', () => {
  const campos: Field[] = [
    { name: 'nombre', label: 'Nombre', type: 'text', required: true },
    { name: 'precio', label: 'Precio', type: 'money', required: true, min: 0 },
    { name: 'stock', label: 'Stock', type: 'number', min: 0, max: 100 },
    { name: 'nota', label: 'Nota', type: 'text' },
    { name: 'activo', label: 'Activo', type: 'checkbox', defaultValue: true },
  ]
  it('valida obligatorios, números, decimales y rangos', () => {
    const v = valoresIniciales(campos)
    expect(validar(campos, v, false).nombre).toBeDefined()
    expect(validar(campos, { ...v, nombre: 'a', precio: '10.123' }, false).precio).toMatch(/2 decimales/)
    expect(validar(campos, { ...v, nombre: 'a', precio: '10', stock: '1.5' }, false).stock).toMatch(/entero/)
    expect(validar(campos, { ...v, nombre: 'a', precio: '10', stock: '101' }, false).stock).toMatch(/pasar/)
    expect(validar(campos, { ...v, nombre: 'a', precio: '10', stock: '5' }, false)).toEqual({})
  })
  it('construye el cuerpo: dinero como texto, vacíos opcionales como null', () => {
    const p = construirPayload(campos, { nombre: ' Cable ', precio: '35.50', stock: '', nota: '', activo: true }, false)
    expect(p).toEqual({ nombre: 'Cable', precio: '35.50', stock: null, nota: null, activo: true })
  })
  it('al editar carga los valores del registro', () => {
    expect(valoresIniciales(campos, { nombre: 'X', precio: '9.00', activo: false })).toMatchObject({ nombre: 'X', precio: '9.00', activo: false })
  })
})

describe('renglones de documentos', () => {
  const l = (p: string, c: string, pr = '') => ({ producto_id: p, cantidad: c, precio: pr, descuento: '' })
  it('exige al menos un producto', () => expect(lineasAPayload([l('', '')]).error).toMatch(/al menos un producto/))
  it('rechaza productos repetidos y cantidades inválidas', () => {
    expect(lineasAPayload([l('a', '1'), l('a', '2')]).error).toMatch(/más de una vez/)
    expect(lineasAPayload([l('a', '0')]).error).toMatch(/mayor que 0/)
    expect(lineasAPayload([l('a', '1.5')]).error).toMatch(/entero/)
    expect(lineasAPayload([l('', '3')]).error).toMatch(/elige un producto/)
  })
  it('arma el cuerpo con precio opcional', () => {
    expect(lineasAPayload([l('a', '2', '10.50'), l('b', '1')], { precio: true }).lineas).toEqual([{ producto_id: 'a', cantidad: 2, precio_unitario: '10.50' }, { producto_id: 'b', cantidad: 1 }])
    expect(lineasAPayload([l('a', '2', '10.555')], { precio: true }).error).toMatch(/precio inválido/)
  })
  it('en conteos acepta 0 como cantidad contada', () => {
    expect(lineasAPayload([l('a', '0')], { cantidadClave: 'stock_fisico' }).lineas).toEqual([{ producto_id: 'a', stock_fisico: 0 }])
  })
})

describe('asiento manual', () => {
  it('solo cuadra si debe = haber y hay importe', () => {
    expect(totalesAsiento([{ cuenta: '1', debe: '100.10', haber: '' }, { cuenta: '2', debe: '', haber: '100.10' }]).cuadra).toBe(true)
    expect(totalesAsiento([{ cuenta: '1', debe: '100', haber: '' }, { cuenta: '2', debe: '', haber: '99.99' }]).cuadra).toBe(false)
    expect(totalesAsiento([{ cuenta: '1', debe: '', haber: '' }, { cuenta: '2', debe: '', haber: '' }]).cuadra).toBe(false)
  })
  it('no pierde centavos por decimales binarios', () => {
    expect(totalesAsiento([{ cuenta: '1', debe: '0.1', haber: '' }, { cuenta: '1', debe: '0.2', haber: '' }, { cuenta: '2', debe: '', haber: '0.3' }]).cuadra).toBe(true)
  })
})

import { validarUsuario } from '../pages/Seguridad'
describe('alta de usuarios', () => {
  const ok = { email: 'a@b.com', nombre: 'Ana', password: '12345678', roles: ['vendedor'] }
  it('acepta datos completos', () => expect(validarUsuario(ok, true)).toBeNull())
  it('valida correo, nombre, contraseña y roles', () => {
    expect(validarUsuario({ ...ok, email: 'sin-arroba' }, true)).toMatch(/correo/)
    expect(validarUsuario({ ...ok, nombre: ' ' }, true)).toMatch(/nombre/)
    expect(validarUsuario({ ...ok, password: 'corta' }, true)).toMatch(/8 caracteres/)
    expect(validarUsuario({ ...ok, roles: [] }, true)).toMatch(/rol/)
  })
  it('al editar no exige correo ni contraseña', () => expect(validarUsuario({ ...ok, email: '', password: '' }, false)).toBeNull())
})
