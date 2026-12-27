"""Controles de Jayri P5 (CadQuery 2.7). Uso: python verificar_unica.py"""
from itertools import combinations
from math import radians, tan

import cadquery as cq
import unica as u
import capas


def solape(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def rayo(inicio, fin):
    v = cq.Vector(*fin).sub(cq.Vector(*inicio))
    return cq.Solid.makeCylinder(.01, v.Length, cq.Vector(*inicio), v)


pomo, boton = u.pomos()
resp, herrajes = u.respaldo()
base, brazo = u.soporte()
estilete, grapas = u.punta()
comp = u.componentes()
fijas = {"nucleo": u.nucleo(), "frente": u.frente(), "modulo": u.modulo(), "respaldo": resp, "herrajes": herrajes,
         "base": base, "brazo": brazo, "pomos": pomo, "boton": boton, "punta": estilete, "grapas": grapas,
         "ojo": u.ojo_termico(), "dientes": u.dientes()}

# 1. Encajes: piezas y componentes sin interferencia, con la corredera en sus dos alturas.
for h in u.SHIFT:
    todo = dict(fijas, corredera=u.corredera(h), lamina=u.lamina(h), **comp)
    for (n1, a), (n2, b) in combinations(todo.items(), 2):
        v = solape(a, b)
        assert v < .01, (h, n1, n2, v)
print(f"Sin interferencias entre {len(fijas) + 2} piezas y {len(comp)} componentes, en las dos alturas del shift.")

# 2. Óptica de plata: del estenopo a las esquinas, bordes y centro del papel, sin tocar nada.
w, a = (v/2 - .1 for v in u.AREA)
destinos = [(x, y, u.PAPEL_Z - .05) for x in (-w, 0, w) for y in (-a, 0, a)]
rayos = 0
for h in u.SHIFT:
    for d in destinos:
        r = rayo((0, h, .05), d)
        for nombre in ("nucleo", "respaldo", "pomos", "modulo"):
            assert fijas[nombre].val().intersect(r).Volume() < 1e-7, (h, d, nombre)
        for nombre in ("gnss", "mlx90640"):
            assert comp[nombre].val().intersect(r).Volume() < 1e-7, (h, d, nombre)
        rayos += 1
print(f"{rayos} rayos del estenopo al papel libres en las dos alturas; GNSS y MLX90640 quedan fuera de la cámara oscura.")

# 3. El ojo térmico ve sus 35° × 55° sin tocar el frente, la bocina, los pomos ni el soporte.
x0, y0, z0 = u.OJO["x"], u.OJO["y"], -1.7
mh, mv = (radians(c/2) for c in u.OJO["campo"])
for h in u.SHIFT:
    obst = [fijas["frente"], u.corredera(h), fijas["pomos"], fijas["brazo"], fijas["punta"]]
    for sx in (-1, 0, 1):
        for sy in (-1, 0, 1):
            fin = (x0 + sx*100*tan(mh), y0 + sy*100*tan(mv), z0 - 100)
            r = rayo((x0, y0, z0), fin)
            for o in obst:
                assert o.val().intersect(r).Volume() < 1e-7, (h, sx, sy)
print("El MLX90640 girado ve 35° × 55° sin obstáculos, con la bocina abajo y arriba.")

# 4. La tira sale por la ranura sin rozar el módulo ni el borde de corte.
camino = u.caja(-40, 40, -93.9, -93.3, -1, 3)
assert solape(camino, fijas["modulo"]) < 1e-6 and solape(camino, fijas["dientes"]) < 1e-6
# El sobre nominal del mecanismo incluye su salida. El tramo libre exterior se prueba en P5-C.
print("Ranura de 82 × 1,6 mm: la tira de 80 mm pasa libre.")

# 5. Registro: los pernos de la bandeja están donde la tira imprime sus agujeros.
assert u.BANDEJA["registro_x"] == capas.TIRA["registro_x"]
assert 2*capas.TIRA["registro_x"] + 2*capas.TIRA["agujero"] < capas.TIRA["puntos"]/capas.TIRA["por_mm"]
print(f"Pernos de la bandeja a ±{u.BANDEJA['registro_x']:.0f} mm, igual que los agujeros de la tira "
      f"(ancho útil {capas.TIRA['puntos']/capas.TIRA['por_mm']:.0f} mm).")

todo = [(n, w_, "") for n, w_ in fijas.items()] + [("corredera", u.corredera(0), "")]
bb = u.caja_de(todo)
print(f"Jayri {u.REVISION}: {bb.xlen:.0f} × {bb.ylen:.0f} × {bb.zlen:.0f} mm con soporte y punta.")

from verificar_compacta import comprobar
comprobar()
