"""Genera los 27 diagramas finales y los guarda en docs/diagramas/.

Uso, desde la raíz del repositorio:
    python docs/diagramas/fuentes/generar.py            # todos
    python docs/diagramas/fuentes/generar.py sec cu     # solo algunos scripts
"""
import os
import shutil
import subprocess
import sys
import tempfile

AQUI = os.path.dirname(os.path.abspath(__file__))
DESTINO = os.path.dirname(AQUI)

# script -> [(archivo que genera, carpeta y nombre final)]
DIAGRAMAS = {
    'pk': [('D-Capas', '0-arquitectura-general/01-capas'),
           ('D-Paquetes-General-Vertical', '1-vista-logica/02-paquetes'),
           ('D-Paquetes-Modulos-Vertical', '1-vista-logica/03-dependencias-modulos')],
    'clases': [('D-Clases-0-General-Vertical', '1-vista-logica/clases/04-clases-general')],
    'vert': [('D-Clases-1-Maestra-Vertical', '1-vista-logica/clases/05-clases-maestra'),
             ('D-Clases-2-Compras-Vertical', '1-vista-logica/clases/06-clases-compras'),
             ('D-Clases-3-Inventario-Vertical', '1-vista-logica/clases/07-clases-inventario'),
             ('D-Clases-4-Ventas-Vertical', '1-vista-logica/clases/08-clases-ventas'),
             ('D-Clases-5-Contabilidad-Vertical', '1-vista-logica/clases/09-clases-contabilidad'),
             ('D-Clases-6-RRHH-Vertical', '1-vista-logica/clases/10-clases-rrhh'),
             ('D-Clases-7-Seguridad-Vertical', '1-vista-logica/clases/11-clases-seguridad')],
    'sec': [('D-Secuencia-0-Autenticacion', '2-vista-procesos/12-secuencia-inicio-sesion'),
            ('D-Secuencia-1-Compra-Orden', '2-vista-procesos/13-secuencia-compra-orden'),
            ('D-Secuencia-2-Compra-Recepcion', '2-vista-procesos/14-secuencia-compra-recepcion'),
            ('D-Secuencia-3-Venta-Orden', '2-vista-procesos/15-secuencia-venta-orden'),
            ('D-Secuencia-4-Venta-Factura-Cobro', '2-vista-procesos/16-secuencia-venta-factura-cobro'),
            ('D-Secuencia-5-Venta-Envio', '2-vista-procesos/17-secuencia-venta-envio'),
            ('D-Secuencia-6-Nomina', '2-vista-procesos/18-secuencia-nomina')],
    'comp': [('D-Componentes-0-General', '3-vista-implementacion/19-componentes')],
    'desp': [('D-Despliegue-0-Local', '4-vista-despliegue/20-despliegue-local'),
             ('D-Despliegue-1-Propuesta', '4-vista-despliegue/21-despliegue-propuesto')],
    'cu': [('D-CasosUso-0-General', '5-vista-escenarios/22-casos-uso-general'),
           ('D-CasosUso-1-Seguridad-Maestra', '5-vista-escenarios/23-casos-uso-seguridad-maestra'),
           ('D-CasosUso-2-Compras-Inventario', '5-vista-escenarios/24-casos-uso-compras-inventario'),
           ('D-CasosUso-3-Ventas', '5-vista-escenarios/25-casos-uso-ventas'),
           ('D-CasosUso-4-Contabilidad', '5-vista-escenarios/26-casos-uso-contabilidad'),
           ('D-CasosUso-5-RRHH-Reporteria', '5-vista-escenarios/27-casos-uso-rrhh-reporteria')],
}


def main():
    elegidos = sys.argv[1:] or list(DIAGRAMAS)
    for script in elegidos:
        if script not in DIAGRAMAS:
            sys.exit(f'Script desconocido: {script}. Opciones: {", ".join(DIAGRAMAS)}')
        with tempfile.TemporaryDirectory() as tmp:
            # Cada script escribe en la carpeta actual; se ejecuta en una temporal.
            r = subprocess.run([sys.executable, '-X', 'utf8', os.path.join(AQUI, script + '.py')],
                               cwd=tmp, env={**os.environ, 'PYTHONPATH': AQUI},
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
            if r.returncode:
                sys.exit(f'Error en {script}.py:\n{r.stderr}')
            for origen, final in DIAGRAMAS[script]:
                os.makedirs(os.path.join(DESTINO, os.path.dirname(final)), exist_ok=True)
                for ext in ('svg', 'png'):
                    f = os.path.join(tmp, f'{origen}.{ext}')
                    if os.path.exists(f):
                        shutil.copy(f, os.path.join(DESTINO, f'{final}.{ext}'))
                print(f'  {final}.svg')
    print('Listo.')


if __name__ == '__main__':
    main()
