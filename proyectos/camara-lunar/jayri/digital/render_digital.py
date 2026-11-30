"""Exporta las vistas de Jayri L1 para render_alternativas.py.

    python render_digital.py CARPETA_STL
    blender --background --python ../alternativas/render_alternativas.py -- CARPETA_STL CARPETA_SALIDA
"""
import json
import sys
from pathlib import Path

import cadquery as cq
import cad_digital as c

salida = Path(sys.argv[1] if len(sys.argv) > 1 else "_stl")
salida.mkdir(parents=True, exist_ok=True)
d = c.CARTUCHO['distancia_nominal']
p = c.piezas_impresas(d)
tapa = p.pop('T').rotate((0, 0, 0), (1, 0, 0), 90)
bb = tapa.val().BoundingBox()
tapa = tapa.translate((-25 - (bb.xmin+bb.xmax)/2, c.CAJA['y'][0]-8-bb.ymin, -45 - (bb.zmin+bb.zmax)/2))
material = dict(A='negro', B='claro', F='negro', E='negro', K='gris', P='negro', Q1='negro', Q2='negro')
comp = c.componentes(d)
material_comp = dict(hq='pcb', pi='pcb', celda='celda', modulo='modulo', pulsador='negro', almohadilla='gris', mascara='claro')

vistas = [("L1", (.42, -.78, .46), {**p, 'T': tapa}, {}),
          ("L1-atras", (-.55, .72, .42), p, {}),
          ("L1-interior", (.42, -.78, .55), {k: v for k, v in p.items() if k not in ('A', 'E', 'Q1', 'Q2')}, comp)]
indice = []
for nombre, direccion, piezas, componentes in vistas:
    lista = []
    for k, w in list(piezas.items()) + list(componentes.items()):
        archivo = f"{nombre}_{k}.stl"
        cq.exporters.export(w, str(salida/archivo), tolerance=.05, angularTolerance=.15)
        lista.append({"archivo": archivo, "material": material.get(k, material_comp.get(k, 'oscuro'))})
    indice.append({"letra": nombre, "nombre": nombre, "direccion": direccion, "piezas": lista})
(salida/"indice.json").write_text(json.dumps(indice, indent=1))
print("vistas:", [v[0] for v in vistas])
