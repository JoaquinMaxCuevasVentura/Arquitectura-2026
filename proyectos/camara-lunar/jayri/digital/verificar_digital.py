"""Controles digitales de Jayri L1 (CadQuery 2.7). Uso: python verificar_digital.py"""
from itertools import combinations
from math import radians, tan, cos, sin

import cadquery as cq
import cad_digital as c


def solape(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


# 1. Encajes: piezas y componentes sin interferencia, con la máscara a 1, 2 y 4 mm.
for d in (c.CARTUCHO['distancia_minima'], c.CARTUCHO['distancia_nominal'], 4.0):
    piezas = c.piezas_impresas(d)
    if d != c.CARTUCHO['distancia_nominal']:
        piezas.pop('T')                                  # la tapa solo se verifica a la distancia nominal
    todo = list(piezas.values()) + list(c.componentes(d).values())
    for a, b in combinations(todo, 2):
        v = solape(a, b)
        assert v < .001, (d, v)
print('Sin interferencias a 1, 2 y 4 mm de máscara, con la tapa puesta a 2 mm.')

# 2. Distancia de la máscara al vidrio del sensor.
for d in (c.CARTUCHO['distancia_minima'], c.CARTUCHO['distancia_nominal']):
    m = c.mascara(d).val().BoundingBox()
    medida = c.VIDRIO_Z - m.zmax
    assert abs(medida - d) < 1e-6, (d, medida)
tope = c.piezas_impresas(c.CARTUCHO['distancia_minima'])
contacto = tope['F'].val().distance(tope['B'].val())
assert contacto < .25, contacto
print(f"Máscara a {c.CARTUCHO['distancia_minima']:.1f} mm del vidrio con el cartucho a tope "
      f"(el reborde apoya en la montura) y a {c.CARTUCHO['distancia_nominal']:.1f} mm con media vuelta afuera.")

# 3. Campo sin lente: un cono de ±35° desde el centro de la máscara sale libre por la bocina corta.
piezas = c.piezas_impresas(c.CARTUCHO['distancia_nominal'])
piezas.pop('T')
z0 = c.mascara(c.CARTUCHO['distancia_nominal']).val().BoundingBox().zmin - .5
ex, ey = c.EJE
for grados in (30, 35):
    for k in range(8):
        a = radians(45*k)
        largo = 40.0
        dz = -largo
        r = largo*tan(radians(grados))
        fin = cq.Vector(ex + r*cos(a), ey + r*sin(a), z0 + dz)
        inicio = cq.Vector(ex, ey, z0)
        v = fin.sub(inicio)
        rayo = cq.Solid.makeCylinder(.01, v.Length, inicio, v)
        for nombre in ('A', 'B', 'F', 'K'):
            assert piezas[nombre].val().intersect(rayo).Volume() < 1e-7, (grados, k, nombre)
print('Campo libre de ±35° desde el centro de la máscara.')

# 4. Calor: la almohadilla térmica toca el procesador de la Pi y la pared de las aletas.
comp = c.componentes()
alm, pi, caja_a = comp['almohadilla'].val(), comp['pi'].val(), piezas['A'].val()
assert alm.distance(pi) < 1e-6 and alm.distance(caja_a) < 1e-6
espesor = alm.BoundingBox().zlen
print(f'Almohadilla térmica de {espesor:.1f} mm entre el RP3A0 y la cara interior de las aletas.')

# 5. Accesos: microSD por el costado, USB-C por el respaldo, recorrido del disparador.
(cx, cy), (w, _) = c.PI['centro'], c.PI['placa']
zp = c.PI['z_placa'] + c.PI['espesor']
tarjeta = c.caja(c.CAJA['x'][0]-6, cx-w/2+2, cy-5.5, cy+5.5, zp+.2, zp+1.2)
assert solape(tarjeta, piezas['A']) < 1e-6
mx, my, mz = c.MODULO['centro']
cable = c.caja(mx-4.5, mx+4.5, my-1.6, my+1.6, mz+c.MODULO['caja'][2]/2, c.CAJA['z'][1]+10)
assert solape(cable, piezas['E']) < 1e-6 and solape(cable, piezas['A']) < 1e-6
carrera = piezas['P'].val().distance(comp['pulsador'].val())
assert .2 < carrera < 1.0, carrera
print(f'La microSD entra por el costado; el USB-C pasa por el respaldo; el pomo baja {carrera:.1f} mm hasta el pulsador.')
print('L1 verificada.')
