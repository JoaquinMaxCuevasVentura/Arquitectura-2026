"""Controles de Jayri P6 (CadQuery 2.7). Uso: python verificar_p6.py"""
from itertools import combinations

import cadquery as cq
import p6


def solape(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def rayo(a, b):
    v = cq.Vector(*b).sub(cq.Vector(*a))
    return cq.Solid.makeCylinder(.01, v.Length, cq.Vector(*a), v)


# 1. Piezas válidas y sin interferencias en tres estados: abajo y arriba con la tapa, y cargando.
estados = [dict(), dict(h=p6.CARRERA), dict(h=5.0, puerta_abierta=True, cerrado=False, tapa_puesta=False)]
for e in estados:
    partes = p6.piezas(**e)
    for n, (s, _) in partes.items():
        assert s.val().isValid() and len(s.solids().vals()) == 1, (e, n)
    for (n, (a, _)), (m, (b, _)) in combinations(partes.items(), 2):
        assert solape(a, b) < .002, (e, n, m)
print(f"{len(partes)} piezas válidas y sin interferencias: shift 0 y 10 con tapa, y puerta abierta para cargar.")

# 2. Plata: del estenopo a las esquinas, los bordes y el centro del papel, en las dos alturas.
w, a_ = (v / 2 - .1 for v in p6.AREA)
destinos = [(x, y, p6.PAPEL_Z - .05) for x in (-w, 0, w) for y in (-a_, 0, a_)]
for h in (0.0, p6.CARRERA):
    partes = p6.piezas(h=h)
    for d in destinos:
        r = rayo((0, h, .05), d)
        for n in ("nucleo", "husillo", "tuerca", "puerta", "nivel", "pestillo"):
            assert partes[n][0].val().intersect(r).Volume() < 1e-7, (h, d, n)
print("18 rayos del estenopo al papel libres en las dos alturas.")

# 3. Shift: el carro apoya en los topes del frente en 0 y en +10; el índice queda en la ventanilla.
frente = p6.frente().val()
for h in (0.0, p6.CARRERA):
    assert p6.carro(h).val().distance(frente) < .05, h
    ib = p6.carro(h).intersect(p6.caja(40.9, 48, -5, 15, 2.5, 9.5)).val().BoundingBox()
    assert -2.5 < ib.ymin and ib.ymax < 12.5, h
print(f"Shift de 0 a {p6.CARRERA:.0f} mm entre topes: {p6.CARRERA / p6.HUSILLO['paso']:.1f} vueltas del pomo; "
      "el índice se lee en la ventanilla del costado.")

# 4. Puerta: con el pasador arriba gira 90° sin tocar nada; con el pasador abajo, no se mueve.
fijas = {n: s for n, (s, _) in p6.piezas(cerrado=False).items() if n not in ("puerta", "pestillo")}
for ang in range(0, 91, 5):
    pu = p6.puerta(ang)
    for n, s in fijas.items():
        assert solape(pu, s) < .002, (ang, n)
nuc = p6.piezas()["nucleo"][0]
assert solape(p6.pestillo(False, 1), nuc) > .001          # cerrada: 1° de giro y el pestillo choca con el diente
for ang in range(0, 91, 5):
    assert solape(p6.pestillo(True, ang), nuc) < .002, ang
print("Puerta: con el pestillo corrido abre 90° sin tocar nada; con el pestillo cerrado, choca contra el diente del alero.")

# 5. Lo que se imprime coincide con lo aprobado en las imágenes: brazo del soporte a la derecha mirando
#    de frente (X < 0 en el sólido), pomo del shift a la derecha y cerrojo a la izquierda.
esp = p6.espejar(p6.piezas())
assert esp["soporte_brazo"][0].val().BoundingBox().xmax < 0
assert esp["pomo_shift"][0].val().BoundingBox().xmax < 0 < esp["pestillo"][0].val().BoundingBox().xmin
print("Espejo: brazo y pomo del shift quedan a la derecha mirando de frente; el pestillo, a la izquierda del canto.")

# 6. Piezas que entran en una cama de 250 × 210.
for n in ("nucleo", "frente", "puerta", "soporte_base", "soporte_brazo", "carro"):
    bb = esp[n][0].val().BoundingBox()
    lados = sorted((bb.xlen, bb.ylen, bb.zlen))
    assert lados[2] <= 250 and lados[1] <= 210, (n, lados)
bb = cq.Compound.makeCompound([s.val() for s, _ in esp.values() if True]).BoundingBox()
print(f"Jayri {p6.REVISION}: {bb.xlen:.0f} × {bb.ylen:.0f} × {bb.zlen:.0f} mm con soporte, pomo y tapa.")

# 7. El ojal del ala atraviesa la placa (dragonera y cordón de la tapa) y el ala queda a 20°.
from math import cos, sin, radians, tan
s = p6.SOPORTE
_, brazo = p6.soporte()
x_in = p6.NUCLEO["x"][1] + s["ranura"]
yq = s["quiebre_y"]
yo = s["alto"] - 6.5
xo = x_in + s["espesor"] / 2 + (yo - yq) * tan(radians(s["angulo"]))
n = (cos(radians(s["angulo"])), -sin(radians(s["angulo"])), 0)
for dz in (-6, 0, 6):
    zc = sum(s["brazo_z"]) / 2 + dz
    r = rayo((xo - 8 * n[0], yo - 8 * n[1], zc), (xo + 8 * n[0], yo + 8 * n[1], zc))
    assert brazo.val().intersect(r).Volume() < 1e-7, dz
print(f"Ala de {s['alto'] - s['quiebre_y']:.0f} mm a {s['angulo']:.0f}° sobre un brazo de {s['brazo_z'][1] - s['brazo_z'][0]:.0f} mm, "
      f"con un ojal pasante de {s['ojal'][0]:.0f} × {s['ojal'][1]} mm para colgar la cámara.")
