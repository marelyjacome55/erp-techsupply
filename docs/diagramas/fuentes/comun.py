"""Configuración compartida por los generadores de diagramas."""
import os
import sys

# Raíz del repositorio: esta carpeta está en docs/diagramas/fuentes/
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..')) + os.sep

# Tipografía usada para medir el ancho de los textos. Liberation Sans y Arial
# tienen las mismas medidas, así que el resultado es igual con cualquiera.
_CANDIDATAS = [
    '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf',  # Linux
    'C:/Windows/Fonts/arial%s.ttf',                                # Windows
    '/System/Library/Fonts/Supplemental/Arial%s.ttf',              # macOS
]
_SUFIJOS = {
    '/usr/share/fonts/truetype/liberation/LiberationSans-%s.ttf': {'Regular': 'Regular', 'Bold': 'Bold'},
    'C:/Windows/Fonts/arial%s.ttf': {'Regular': '', 'Bold': 'bd'},
    '/System/Library/Fonts/Supplemental/Arial%s.ttf': {'Regular': '', 'Bold': ' Bold'},
}


class _Fuente(str):
    """Se usa como FUENTE % 'Bold' o FUENTE % 'Regular', igual que una ruta con %s."""
    def __mod__(self, estilo):
        return self.replace('%s', _SUFIJOS[str(self)][estilo])


def _buscar():
    for ruta in _CANDIDATAS:
        if all(os.path.exists(ruta.replace('%s', s)) for s in _SUFIJOS[ruta].values()):
            return _Fuente(ruta)
    sys.exit('No se encontró Liberation Sans ni Arial. Instala alguna de las dos.')


FUENTE = _buscar()

try:
    import cairosvg
except (ImportError, OSError):
    cairosvg = None


def png(bytestring, write_to, scale):
    """Convierte el SVG a PNG. Si falta cairosvg, se omite y solo queda el SVG."""
    if cairosvg is None:
        return
    cairosvg.svg2png(bytestring=bytestring, write_to=write_to, scale=scale)
