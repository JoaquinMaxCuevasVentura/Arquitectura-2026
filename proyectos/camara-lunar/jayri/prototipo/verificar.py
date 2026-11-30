"""Controles digitales del prototipo (revisión en parametros.REVISION). CadQuery 2.7."""
from math import atan, cos, degrees, hypot
from itertools import combinations
import cadquery as cq
from parametros import (PAPEL_Z, AREA, RECORRIDO, GIRO, REVISION, MUESCAS, NIVEL, BOCA_Z,
                        PLANCHA, SOPORTE)
from cad import piezas_impresas, movil, ANCLAJES_FONDO, caja

p = piezas_impresas()
for id, pieza in p.items():
    assert pieza.val().isValid() and len(pieza.solids().vals()) == 1, id
    print(id, round(pieza.val().Volume()/1000, 2), 'cm³ macizos')


def solape(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


pomos_q = [p['Q'].translate((x, y, 61)) for x, y in ANCLAJES_FONDO if y > 0]
fijas = [p['A'], p['B'], p['E'], p['K'], *pomos_q]

# Estados: tres alturas de la corredera y la plancha cerrada, a medio giro y abierta.
estados = 0
for h in (0, RECORRIDO/2, RECORRIDO):
    for giro in (0, GIRO/2, GIRO):
        c, d = movil(p, h, giro)
        partes = fijas + [c, d]
        if h in (0, RECORRIDO):   # a media carrera el pasador está afuera
            partes.append(p['P'].rotate((0,0,0), (1,0,0), 180).translate((-15, 27+h, -5)))
        for a, b in combinations(partes, 2):
            v = solape(a, b)
            assert v < .001, (h, giro, v)
        estados += 1

# Rayos desde delante de la plancha hasta el papel: pasan con la plancha abierta y chocan cerrada.
abiertos = cerrados = 0
for h in (0, RECORRIDO):
    c, d = movil(p, h, GIRO)
    cerrada = movil(p, h, 0)[1].val()
    borde_x, borde_y = (v/2-.01 for v in AREA)
    destinos = [(x, y) for x in (-borde_x, 0, borde_x) for y in (-borde_y, 0, borde_y)]
    destinos += [((x0+x1)/2, (y0+y1)/2) for x0, x1, y0, y1 in MUESCAS]
    for x, y in destinos:
        inicio = (-20*x/PAPEL_Z, h-20*(y-h)/PAPEL_Z, -20)
        fin = (x, y, PAPEL_Z-.001)
        vector = cq.Vector(*fin).sub(cq.Vector(*inicio))
        rayo = cq.Solid.makeCylinder(.008, vector.Length, cq.Vector(*inicio), vector)
        for parte in (p['A'], p['B'], c, d, p['K']):
            assert parte.val().intersect(rayo).Volume() < 1e-7, (h, x, y)
        abiertos += 1
        assert cerrada.intersect(rayo).Volume() > .0001, (h, 'fuga directa')
        cerrados += 1
print(f'{len(MUESCAS)} muescas de borde iluminadas en ambas alturas.')

# Plancha: juego con la boca en las dos alturas y cubo apoyado en el poste.
juegos = []
for h in (0, RECORRIDO):
    c, d = movil(p, h, 0)
    juegos.append(d.val().distance(c.val()))
assert all(PLANCHA['juego'] - .1 < j < PLANCHA['juego'] + .1 for j in juegos), juegos
apoyo = movil(p, 0, 0)[1].val().distance(p['B'].val())
assert apoyo < .1, apoyo
print(f'Plancha cerrada: {juegos[0]:.2f} y {juegos[1]:.2f} mm sobre la boca (las dos alturas), '
      f'para un terciopelo de 1 mm; el cubo apoya en el poste ({apoyo:.2f} mm).')

# Soporte K: ranura de sombra entre el brazo y el núcleo.
brazo = p['K'].intersect(caja(40, 90, -50, 60, -10, 70))
ranura = brazo.val().distance(p['A'].val())
assert abs(ranura - SOPORTE['ranura']) < .05, ranura
print(f'Ranura de sombra entre el soporte y el núcleo: {ranura:.2f} mm.')

# El núcleo no asoma fuera de su caja y el nivel no perfora la cámara oscura.
assert p['A'].val().BoundingBox().ymax <= 52.0001
interior = cq.Workplane("XY").box(69,90,50.35).translate((0,0,3.15+50.35/2))
alojamiento = cq.Workplane("XZ").workplane(offset=-52).center(NIVEL[2],NIVEL[3]).circle(NIVEL[0]/2).extrude(NIVEL[1])
assert alojamiento.val().distance(interior.val()) > 2.5

r = hypot(AREA[0]/2, AREA[1]/2+RECORRIDO)
print('Esquina +10: ángulo', degrees(atan(r/PAPEL_Z)), 'cos⁴', cos(atan(r/PAPEL_Z))**4)
print(f'{REVISION}: {estados} estados sin interferencia volumétrica, {abiertos} rayos abiertos y {cerrados} bloqueados.')
