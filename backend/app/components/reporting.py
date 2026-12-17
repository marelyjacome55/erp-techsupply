"""C-03 Reportería: convierte cualquier tabla de resultados en JSON, CSV o PDF.

Es independiente de los módulos: recibe columnas y filas. Se reutiliza en rotación de inventario,
rentabilidad, cuentas por cobrar, balanza de comprobación y nómina.
"""
import csv
import io
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from typing import Any, Literal

from fastapi.responses import JSONResponse, Response
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from app.core.fechas import hoy

Formato = Literal["json", "csv", "pdf"]
TIPOS = {"csv": "text/csv; charset=utf-8", "pdf": "application/pdf"}


@dataclass(frozen=True)
class Columna:
    clave: str
    titulo: str
    numerica: bool = False  # se alinea a la derecha en el PDF


def texto(valor: Any) -> str:
    if valor is None:
        return ""
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    if isinstance(valor, (date, datetime)):
        return valor.isoformat()
    return str(valor)


def serializable(valor: Any) -> Any:
    """Convierte a tipos JSON (los importes salen como texto, sin perder centavos)."""
    if isinstance(valor, dict):
        return {k: serializable(v) for k, v in valor.items()}
    if isinstance(valor, (list, tuple)):
        return [serializable(v) for v in valor]
    if isinstance(valor, Decimal):
        return str(valor)
    if isinstance(valor, (date, datetime)):
        return valor.isoformat()
    return valor if valor is None or isinstance(valor, (str, int, float, bool)) else str(valor)


def a_csv(columnas: list[Columna], filas: list[dict]) -> bytes:
    salida = io.StringIO()
    escritor = csv.writer(salida)
    escritor.writerow([c.titulo for c in columnas])
    for fila in filas:
        escritor.writerow([texto(fila.get(c.clave)) for c in columnas])
    return salida.getvalue().encode("utf-8-sig")  # con BOM para que Excel respete los acentos


def a_pdf(titulo: str, columnas: list[Columna], filas: list[dict], subtitulo: str | None = None) -> bytes:
    buffer = io.BytesIO()
    pagina = landscape(A4) if len(columnas) > 6 else A4
    doc = SimpleDocTemplate(buffer, pagesize=pagina, leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm, title=titulo)
    estilos = getSampleStyleSheet()
    historia = [Paragraph(titulo, estilos["Title"])]
    historia.append(Paragraph(subtitulo or "", estilos["Normal"]))
    historia.append(Paragraph(f"TechSupply Solutions · Generado el {hoy():%d/%m/%Y}", estilos["Italic"]))
    historia.append(Spacer(1, 0.5 * cm))
    datos = [[c.titulo for c in columnas]] + [[texto(f.get(c.clave)) for c in columnas] for f in filas]
    if not filas:
        datos.append(["Sin datos"] + [""] * (len(columnas) - 1))
    tabla = Table(datos, repeatRows=1)  # el encabezado se repite en cada página
    estilo = [
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3a5f")), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f5f9")]),
    ]
    estilo += [("ALIGN", (i, 0), (i, -1), "RIGHT") for i, c in enumerate(columnas) if c.numerica]
    tabla.setStyle(TableStyle(estilo))
    historia.append(tabla)
    doc.build(historia)
    return buffer.getvalue()


def responder(
    formato: Formato, nombre: str, titulo: str, columnas: list[Columna], filas: list[dict],
    *, subtitulo: str | None = None, datos_json: Any = None,
):
    """Entrega el reporte en el formato pedido. En JSON devuelve datos_json (o las filas)."""
    if formato == "json":
        return JSONResponse(serializable(filas if datos_json is None else datos_json))
    contenido = a_csv(columnas, filas) if formato == "csv" else a_pdf(titulo, columnas, filas, subtitulo)
    return Response(content=contenido, media_type=TIPOS[formato],
                    headers={"Content-Disposition": f'attachment; filename="{nombre}-{hoy()}.{formato}"'})
