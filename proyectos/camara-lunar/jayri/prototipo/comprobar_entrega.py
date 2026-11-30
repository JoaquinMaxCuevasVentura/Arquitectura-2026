"""Comprueba la integridad de la revisión, el STEP de intercambio y los perfiles de corte."""
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq
import ezdxf
from pypdf import PdfReader

import parametros as p

raiz = Path(__file__).resolve().parent
revision = json.loads((raiz/'revision.json').read_text())
for grupo in ('fuentes','salidas'):
    for nombre,resumen in revision[grupo].items():
        assert hashlib.sha256((raiz/nombre).read_bytes()).hexdigest()==resumen, nombre
assert len(PdfReader(raiz/f'planos-{p.REVISION}.pdf').pages)==6
with TemporaryDirectory() as carpeta, ZipFile(raiz/'fabricacion.zip') as z:
    assert z.testzip() is None
    step = Path(z.extract(f'Jayri-{p.REVISION}.step',carpeta))
    assert hashlib.sha256(step.read_bytes()).hexdigest()==revision['step_sha256']
    assert len(cq.importers.importStep(str(step)).solids().vals())==11
    for nombre, anillos in [('frontal',p.JUNTA_FRONTAL),('trasera',p.JUNTA_TRASERA)]:
        plano = ezdxf.readfile(z.extract(f'junta-{nombre}.dxf',carpeta))
        assert plano.units==ezdxf.units.MM
        perfiles = list(plano.modelspace())
        assert len(perfiles)==2
        for perfil,(ancho,alto) in zip(perfiles,anillos):
            assert perfil.closed
            coords = perfil.get_points(format='xy')
            assert max(x for x,y in coords)-min(x for x,y in coords)==ancho
            assert max(y for x,y in coords)-min(y for x,y in coords)==alto
print('Revisión íntegra. Once sólidos en STEP, seis láminas y cuatro contornos cerrados de junta.')
