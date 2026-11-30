"""Regenera el paquete de taller, prueba la mecánica y publica las vistas de ese mismo STEP."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq
import cad


def huella(datos):
    return hashlib.sha256(datos).hexdigest()


def main():
    raiz = cad.ROOT
    paquete = raiz / 'fabricacion.zip'
    subprocess.run([sys.executable, str(raiz/'verificar.py')],check=True)
    cad.exportar()
    with TemporaryDirectory() as temporal, ZipFile(paquete) as z:
        destino = Path(temporal)
        step = z.extract(f'Jayri-{cad.REVISION}.step', destino)
        conjunto = cq.Assembly.load(step)
        nombres = []
        for nombre, nodo in conjunto.traverse():
            if nodo.obj is None:
                continue
            pieza = nodo.toCompound()
            assert pieza.isValid() and len(pieza.Solids()) == 1, nombre
            cq.exporters.export(pieza,str(destino/(nombre+'.stl')),tolerance=.04,angularTolerance=.12)
            nombres.append(nombre)
        assert set(nombres) == {'A','B','C','D','E','K','G-estenopo','H-papel','P-pomo','Q-pomo-1','Q-pomo-2'}, nombres
        subprocess.run(['blender','--background','--threads','4','--python-exit-code','1','--python',
                        str(raiz/'render.py'),'--',temporal,str(raiz),cad.REVISION],check=True)
        indice = {'revision':cad.REVISION,'unidades':'mm','elevacion_y':cad.RECORRIDO,'obturador_grados':cad.GIRO,
                  'solidos_step':nombres,'step_sha256':huella(Path(step).read_bytes())}
    subprocess.run([sys.executable,str(raiz/'planos.py')],check=True)
    fuentes = ('parametros.py','cad.py','planos.py','verificar.py','render.py','reconstruir.py')
    r = cad.REVISION
    salidas = ('fabricacion.zip',f'planos-{r}.pdf','volumen.jpg',f'{r}.jpg',f'{r}-atras.jpg',f'{r}.blend')
    for clave, archivos in [('fuentes',fuentes),('salidas',salidas)]:
        indice[clave] = {archivo:huella((raiz/archivo).read_bytes()) for archivo in archivos}
    (raiz/'revision.json').write_text(json.dumps(indice,indent=2,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    main()
