"""Controles digitales del prototipo (revisión en parametros.REVISION). CadQuery 2.7."""
from math import atan, cos, degrees, hypot
from itertools import combinations
import cadquery as cq
from parametros import PAPEL_Z, AREA, RECORRIDO, GIRO, REVISION, REBORDE, BOCA_Z, MUESCAS, NIVEL
from cad import cuerpo, bisel, corredera, obturador, tapa, movil, portamascara

p = dict(A=cuerpo(), B=bisel(), C=corredera(), D=obturador(), E=tapa(), F=portamascara())
for id, pieza in p.items():
    assert pieza.val().isValid() and len(pieza.solids().vals()) == 1, id
    print(id, round(pieza.val().Volume()/1000, 2), 'cm³ macizos')

def solape(a,b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())

for h in (0,RECORRIDO/2,RECORRIDO):
    for ang in (0,GIRO/4,GIRO/2,3*GIRO/4,GIRO):
        c,d = movil(p,h,ang)
        for a,b in combinations((p['A'],p['B'],c,d,p['E']), 2):
            v=solape(a,b)
            assert v < .001, (h, ang, v)
    # Intersectar cada rayo con los sólidos opacos desde afuera hasta la emulsión.
    c,d = movil(p,h,GIRO)
    borde_x, borde_y = (v/2-.01 for v in AREA)
    for x in (-borde_x,0,borde_x):
        for y in (-borde_y,0,borde_y):
            inicio = (-12*x/PAPEL_Z,h-12*(y-h)/PAPEL_Z,-12)
            fin=(x,y,PAPEL_Z-.001)
            vector=cq.Vector(*fin).sub(cq.Vector(*inicio))
            rayo=cq.Solid.makeCylinder(.008,vector.Length,cq.Vector(*inicio),vector)
            for parte in (p['A'],p['B'],c,d):
                assert parte.val().intersect(rayo).Volume() < 1e-7, (h,x,y)
            cerrado = movil(p,h,0)[1].val()
            assert cerrado.intersect(rayo).Volume() > .0001, (h,'fuga directa')
# P2: el cuerpo no asoma fuera de su caja (en P1 los macizos de los insertos sobresalían 2,05 mm).
bb = p['A'].val().BoundingBox()
assert bb.ymax <= 52.0001, ('A sobresale por arriba', bb.ymax)
# P2: holguras del laberinto de la hoja D cerrada.
c,d = movil(p,0,0)
r0, r1, alto = REBORDE
anillo = cq.Workplane("XY").workplane(offset=BOCA_Z-alto).circle(r1).circle(r0).extrude(alto)
cara = cq.Workplane("XY").workplane(offset=BOCA_Z-.001).circle(19.25).circle(r1+.01).extrude(.001)
paso_reborde = d.val().distance(anillo.val())
paso_corona = d.val().distance(cara.val())
assert .15 < paso_reborde < .3 and .5 < paso_corona < .7, (paso_reborde, paso_corona)
print(f'Hoja D cerrada: {paso_corona:.2f} mm sobre la corona y {paso_reborde:.2f} mm sobre el reborde.')
# P2: la luz llega a las muescas de borde en las dos alturas.
for h in (0, RECORRIDO):
    c,d = movil(p,h,GIRO)
    for x0,x1,y0,y1 in MUESCAS:
        fin = ((x0+x1)/2, (y0+y1)/2, PAPEL_Z-.001)
        inicio = (-12*fin[0]/PAPEL_Z, h-12*(fin[1]-h)/PAPEL_Z, -12)
        v = cq.Vector(*fin).sub(cq.Vector(*inicio))
        rayo = cq.Solid.makeCylinder(.008, v.Length, cq.Vector(*inicio), v)
        for parte in (p['A'],p['B'],c,d):
            assert parte.val().intersect(rayo).Volume() < 1e-7, ('muesca tapada', h, fin)
print(f'{len(MUESCAS)} muescas de borde iluminadas en ambas alturas.')
# P2: el nivel no perfora la cámara oscura.
interior = cq.Workplane("XY").box(69,90,50.35).translate((0,0,3.15+50.35/2))
alojamiento = cq.Workplane("XZ").workplane(offset=-52).center(NIVEL[2],NIVEL[3]).circle(NIVEL[0]/2).extrude(NIVEL[1])
assert alojamiento.val().distance(interior.val()) > 2.5
r=hypot(AREA[0]/2,AREA[1]/2+RECORRIDO)
print('Esquina +10: ángulo',degrees(atan(r/PAPEL_Z)), 'cos⁴',cos(atan(r/PAPEL_Z))**4)
print(f'{REVISION}: 15 estados sin interferencia volumétrica, 27 rayos abiertos y 27 bloqueados.')
