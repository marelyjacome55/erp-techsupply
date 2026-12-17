import { useEffect, useState } from 'react'

/** Caja de búsqueda con espera de 300 ms para no consultar al servidor en cada tecla. */
export function SearchInput({ onSearch, placeholder = 'Buscar…' }: { onSearch: (texto: string) => void; placeholder?: string }) {
  const [texto, setTexto] = useState('')
  useEffect(() => {
    const t = setTimeout(() => onSearch(texto.trim()), 300)
    return () => clearTimeout(t)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [texto])
  return <input className="input grow" type="search" value={texto} placeholder={placeholder} aria-label="Buscar" onChange={(e) => setTexto(e.target.value)} />
}
