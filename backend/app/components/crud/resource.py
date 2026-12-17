"""C-07 CRUD genérico: descripción declarativa de un recurso (tabla) del ERP."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Resource:
    table: str
    searchable: tuple[str, ...] = ()  # columnas donde busca el parámetro ?q=
    filterable: tuple[str, ...] = ()  # columnas filtrables con ?columna=valor
    sortable: tuple[str, ...] = ("id",)  # columnas permitidas en ?sort=
    default_sort: str = "id"
    soft_delete: bool = False  # True: DELETE solo marca activo = false
    read_roles: tuple[str, ...] = ()  # vacío = cualquier usuario autenticado
    write_roles: tuple[str, ...] = ()  # además del admin
    read_only: bool = False  # True: solo genera los endpoints de consulta
    detail: bool = True  # False: no genera GET /{id} (se escribe a mano)

    def __post_init__(self) -> None:
        if self.default_sort.lstrip("-") not in self.sortable:
            raise ValueError("default_sort debe estar incluido en sortable")
