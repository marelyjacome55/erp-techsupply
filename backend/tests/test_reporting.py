"""Componente C-03 de reportería: JSON, CSV y PDF a partir de columnas y filas."""
import json
from datetime import date
from decimal import Decimal as D

from app.components.reporting import Columna, a_csv, a_pdf, responder, serializable, texto

COLUMNAS = [Columna("nombre", "Producto"), Columna("monto", "Monto", True), Columna("fecha", "Fecha")]
FILAS = [
    {"nombre": "Cable Cat6 ñandú", "monto": D("1234.50"), "fecha": date(2026, 12, 17)},
    {"nombre": "Memoria", "monto": None, "fecha": None},
]


def test_texto_de_celdas():
    assert texto(None) == "" and texto(True) == "Sí" and texto(D("1.50")) == "1.50" and texto(date(2026, 1, 2)) == "2026-01-02"


def test_serializable_conserva_los_centavos():
    datos = serializable({"a": [D("10.10"), date(2026, 1, 2)], "b": None, "c": 3})
    assert datos == {"a": ["10.10", "2026-01-02"], "b": None, "c": 3}
    json.dumps(datos)  # no debe fallar


def test_csv_con_acentos_y_vacios():
    contenido = a_csv(COLUMNAS, FILAS)
    assert contenido.startswith(b"\xef\xbb\xbf")  # BOM para Excel
    lineas = contenido.decode("utf-8-sig").splitlines()
    assert lineas[0] == "Producto,Monto,Fecha"
    assert lineas[1] == "Cable Cat6 ñandú,1234.50,2026-12-17" and lineas[2] == "Memoria,,"


def test_pdf_valido_aun_sin_datos_y_con_muchas_filas():
    assert a_pdf("Prueba", COLUMNAS, FILAS, "Subtítulo").startswith(b"%PDF")
    assert a_pdf("Vacío", COLUMNAS, []).startswith(b"%PDF")
    muchas = [{"nombre": f"P{i}", "monto": D(i), "fecha": date(2026, 1, 1)} for i in range(300)]
    assert len(a_pdf("Largo", COLUMNAS, muchas)) > 3 * len(a_pdf("Corto", COLUMNAS, FILAS))  # se pagina sin fallar


def test_responder_segun_el_formato():
    j = responder("json", "r", "R", COLUMNAS, FILAS)
    assert j.media_type == "application/json" and json.loads(j.body)[0]["monto"] == "1234.50"
    c = responder("csv", "reporte", "R", COLUMNAS, FILAS)
    assert c.media_type.startswith("text/csv") and 'filename="reporte-' in c.headers["content-disposition"]
    assert c.headers["content-disposition"].endswith('.csv"')
    p = responder("pdf", "reporte", "R", COLUMNAS, FILAS)
    assert p.media_type == "application/pdf" and p.body.startswith(b"%PDF")


def test_responder_json_usa_datos_json_si_se_da():
    r = responder("json", "r", "R", COLUMNAS, FILAS, datos_json={"total": D("5")})
    assert json.loads(r.body) == {"total": "5"}
