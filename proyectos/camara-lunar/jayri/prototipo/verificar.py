"""Controles digitales P1. Ejecutar con CadQuery 2.7."""
from math import atan, cos, degrees, hypot
from itertools import combinations
import cadquery as cq
from parametros import PAPEL_Z, AREA, RECORRIDO, GIRO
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
r=hypot(AREA[0]/2,AREA[1]/2+RECORRIDO)
print('Esquina +10: ángulo',degrees(atan(r/PAPEL_Z)), 'cos⁴',cos(atan(r/PAPEL_Z))**4)
print('15 estados sin interferencia volumétrica, 27 rayos abiertos y 27 bloqueados.')
