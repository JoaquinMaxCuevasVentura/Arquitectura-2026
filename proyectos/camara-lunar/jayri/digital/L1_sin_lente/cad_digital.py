"""Jayri de litio · L1. Versión digital sin estenopo: Raspberry Pi HQ + máscara a 1–2 mm del sensor.

Piezas impresas:
  A  caja: núcleo negro con aletas (disipan la Pi Zero), ranura para la microSD
  B  frente claro con la montura: rosca M36 × 2 donde entra el cartucho
  F  cartucho de máscara: tubo roscado con bocina corta, reborde moleteado que hace de tope
  T  tapa del cartucho (como la tapa de montura de la referencia 2)
  E  respaldo estriado con lengüeta, paso del USB-C y dos pomos hexagonales Q
  K  soporte doblado, igual al de la versión de papel; lleva la tuerca del trípode
  P  pomo moleteado del disparador
Componentes (volúmenes de control, no se imprimen): cámara HQ, Pi Zero 2 W, celda 18650,
módulo de carga y elevador, pulsador.

Cotas de componentes: nominales de catálogo, A MEDIR en las piezas compradas antes de imprimir.
Ejes: X horizontal, Y arriba, Z desde el frente hacia atrás (mm). Uso: python cad_digital.py
"""
from math import radians, tan, sqrt, cos, sin
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import cadquery as cq

ROOT = Path(__file__).resolve().parent
REVISION = "L1"

# --- Cotas -------------------------------------------------------------------------
CAJA = dict(x=(-60, 60), y=(-32, 32), z=(0, 40), pared=2.5, radio=3.0)
EJE = (30.0, 0.0)                  # eje del sensor y de la montura
HQ = dict(placa=38.0, espesor=1.6, agujeros=30.0, z_placa=9.6,       # z de la cara frontal del PCB
          sensor=(8.5, 8.5, 1.6))                                     # bloque del sensor sobre el PCB (A MEDIR)
VIDRIO_Z = HQ['z_placa'] - HQ['sensor'][2]                            # cara del vidrio del sensor: 8,0
ROSCA = dict(diametro=36.0, paso=2.0, juego=0.2)                      # M36 × 2 impresa
CARTUCHO = dict(reborde=22.0, reborde_alto=4.0, fondo=1.2, mascara=0.3, ventana=(9.0, 8.0),
                distancia_minima=1.0, distancia_nominal=2.0, boca=20.0, garganta=6.0)
PI = dict(placa=(65.0, 30.0), espesor=1.6, agujeros=(58.0, 23.0), centro=(-24.5, 9.0), z_placa=6.0)
CELDA = dict(diametro=18.6, largo=69.0, centro=(-22.5, -19.6, 26.0))  # 18650 con protección, eje en X
MODULO = dict(caja=(25.0, 20.0, 7.0), centro=(32.5, -18.0, 32.0))      # cargador TP4056 + elevador 5 V (A MEDIR)
DISPARADOR = dict(x=-30.0, z=21.0)
SOPORTE = dict(ranura=3.0, espesor=6.0, quiebre_y=14.0, angulo=40.0, brazo_z=(6.0, 34.0), base_z=(-2.0, 43.0))


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def cil(x, y, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1-z0)


def cil_y(x, z, r, y0, y1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, y1-y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))])


def cil_x(y, z, r, x0, x1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, x1-x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))])


def cono(x, y, r_frente, r_fondo, z_frente, z_fondo):
    return cq.Workplane("XY").newObject([cq.Solid.makeCone(r_frente, r_fondo, z_fondo-z_frente,
                                         cq.Vector(x, y, z_frente), cq.Vector(0, 0, 1))])


def estriado(pieza, x, y, r, z0, z1, n=30, ancho=.8, hondo=.5):
    for i in range(n):
        s = (cq.Workplane("XY").newObject([cq.Solid.makeBox(2*hondo, ancho, z1-z0+2, cq.Vector(r-hondo, -ancho/2, z0-1))])
             .rotate((0, 0, 0), (0, 0, 1), i*360/n).translate((x, y, 0)))
        pieza = pieza.cut(s)
    return pieza


def agujeros_pi():
    (cx, cy), (dx, dy) = PI['centro'], PI['agujeros']
    return [(cx+sx*dx/2, cy+sy*dy/2) for sx in (-1, 1) for sy in (-1, 1)]


def agujeros_hq():
    m = HQ['agujeros']/2
    return [(EJE[0]+sx*m, EJE[1]+sy*m) for sx in (-1, 1) for sy in (-1, 1)]


ANCLAJES_FRENTE = [(13.0, -27.0), (13.0, 27.0), (54.0, -27.0), (54.0, 27.0)]  # B sobre A, libres de la Pi
ANCLAJES_FONDO = [(-52.0, 27.0), (52.0, 27.0)]                                # E sobre A, con pomos Q
TORNILLOS_SOPORTE = [(-40.0, 8.0), (40.0, 8.0)]                               # A sobre K, (x, z), delante de la celda
MONTURA_INTERIOR = (42.0, 6.0)          # lado del zócalo cuadrado detrás de B y su fondo en Z


def cuerpo():
    (x0, x1), (y0, y1), (z0, z1) = CAJA['x'], CAJA['y'], CAJA['z']
    t = CAJA['pared']
    pieza = caja(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(CAJA['radio'])
    pieza = pieza.cut(caja(x0+t, x1-t, y0+t, y1-t, z0+t, z1+1))
    # Aletas: zona izquierda del frente. Disipan la Pi Zero, pegada por dentro con almohadilla térmica.
    x = -55.0
    while x <= -6.0:
        pieza = pieza.union(caja(x-1.2, x+1.2, -25, 25, -5, .01).edges("|Z").fillet(1.15))
        x += 6.1
    # Abertura de la montura en la zona derecha, que cierra el frente B.
    lado = MONTURA_INTERIOR[0] + .6
    pieza = pieza.cut(caja(EJE[0]-lado/2, EJE[0]+lado/2, EJE[1]-lado/2, EJE[1]+lado/2, -1, t+1))
    # Postes de la Pi Zero (M2,5) desde la cara interior del frente.
    for x_, y_ in agujeros_pi():
        pieza = pieza.union(cil(x_, y_, 2.5, t-.01, PI['z_placa'])).cut(cil(x_, y_, 1.1, t-1, PI['z_placa']+1))
    # Macizos e insertos M3 para B (adelante) y para E (atrás).
    for x_, y_ in ANCLAJES_FRENTE:
        pieza = pieza.union(cil(x_, y_, 4.0, t-.01, 7)).cut(cil(x_, y_, 2.2, -1, 6.5))
    for x_, y_ in ANCLAJES_FONDO:
        pieza = pieza.union(cil(x_, y_, 4.5, z1-8, z1)).cut(cil(x_, y_, 2.2, z1-7, z1+1))
    # Insertos para K, desde abajo.
    for x_, z_ in TORNILLOS_SOPORTE:
        pieza = pieza.union(cil_y(x_, z_, 4.0, y0+t-.01, y0+t+5)).cut(cil_y(x_, z_, 2.2, y0-1, y0+t+5))
    # Ranura de la microSD en el costado izquierdo, frente al borde de la Pi.
    cx, cy = PI['centro']
    pieza = pieza.cut(caja(x0-1, x0+t+1, cy-7, cy+7, PI['z_placa']-2, PI['z_placa']+3.5))
    # Paso del pulsador y luz de estado arriba.
    pieza = pieza.cut(cil_y(DISPARADOR['x'], DISPARADOR['z'], 2.6, y1-t-1, y1+1))
    pieza = pieza.cut(cil_y(-12.0, DISPARADOR['z'], 1.6, y1-t-1, y1+1))
    # Interruptor de encendido deslizante, arriba a la derecha.
    pieza = pieza.cut(caja(40, 50, y1-t-1, y1+1, 18, 23))
    return pieza


def frente():
    """B: placa clara con la montura. La rosca M36 × 2 se modela como un agujero liso (ver README)."""
    (x0, x1), (y0, y1), _ = CAJA['x'], CAJA['y'], CAJA['z']
    ex, ey = EJE
    pieza = caja(1, x1, y0, y1, -4, 0).edges("|Z").fillet(6).faces("<Z").chamfer(.8)
    pieza = pieza.union(cil(ex, ey, 24.0, -9, 0))                                  # resalto de la montura
    lado = MONTURA_INTERIOR[0]
    pieza = pieza.union(caja(ex-lado/2, ex+lado/2, ey-lado/2, ey+lado/2, -.01, MONTURA_INTERIOR[1]))
    pieza = pieza.cut(cil(ex, ey, ROSCA['diametro']/2, -10, MONTURA_INTERIOR[1]+1))
    # Postes de la HQ (M2,5) hasta la cara frontal del PCB.
    for x_, y_ in agujeros_hq():
        pieza = pieza.union(cil(x_, y_, 2.5, MONTURA_INTERIOR[1]-.01, HQ['z_placa'])).cut(
            cil(x_, y_, 1.1, MONTURA_INTERIOR[1]-1, HQ['z_placa']+1))
    for x_, y_ in ANCLAJES_FRENTE:
        pieza = pieza.cut(cil(x_, y_, 1.7, -5, 1)).cut(cil(x_, y_, 2.95, -5, -1))
    return pieza


def cartucho(distancia=None):
    """F: tubo roscado con la máscara en el fondo. Atornillado a tope, la máscara queda a 1,0 mm
    del vidrio del sensor; cada vuelta hacia afuera suma un paso (2 mm)."""
    c = CARTUCHO
    distancia = c['distancia_minima'] if distancia is None else distancia
    ex, ey = EJE
    z_mascara = VIDRIO_Z - distancia                 # cara trasera de la máscara
    z_fondo = z_mascara - c['mascara']               # cara trasera del fondo del tubo
    z_tope = -9.0 - (distancia - c['distancia_minima'])  # el reborde apoya en la montura a la distancia mínima
    largo = z_fondo - z_tope
    r_tubo = ROSCA['diametro']/2 - ROSCA['juego']
    pieza = cil(ex, ey, r_tubo, z_tope, z_fondo)
    pieza = pieza.union(cil(ex, ey, c['reborde'], z_tope-c['reborde_alto'], z_tope))
    pieza = estriado(pieza, ex, ey, c['reborde'], z_tope-c['reborde_alto'], z_tope)
    # Bocina corta: de la boca del reborde a la ventana del fondo.
    pieza = pieza.cut(cono(ex, ey, c['boca'], c['garganta'], z_tope-c['reborde_alto']-.01, z_fondo-c['fondo']))
    vx, vy = c['ventana']
    pieza = pieza.cut(caja(ex-vx/2, ex+vx/2, ey-vy/2, ey+vy/2, z_fondo-c['fondo']-1, z_fondo+1))
    # Asiento de la placa de máscara (12 × 12) en el dorso del fondo.
    return pieza, z_mascara


def mascara(distancia=None):
    _, z = cartucho(distancia)
    ex, ey = EJE
    return caja(ex-6, ex+6, ey-6, ey+6, z-CARTUCHO['mascara'], z)


def tapa_cartucho():
    """T: tapa concéntrica del cartucho, moleteada, como la tapa de montura de la referencia 2."""
    ex, ey = EJE
    ri = CARTUCHO['reborde'] + .3
    pieza = cil(ex, ey, ri+2.2, -17.0, -10.2).cut(cil(ex, ey, ri, -15.0, -10))
    return estriado(pieza, ex, ey, ri+2.2, -17, -10.2, n=36)


def respaldo():
    (x0, x1), (y0, y1), (_, z1) = CAJA['x'], CAJA['y'], CAJA['z']
    pieza = caja(x0, x1, y0, y1, z1, z1+3).edges("|Z").fillet(CAJA['radio'])
    resalto = caja(x0+2.7, x1-2.7, y0+2.7, y1-2.7, z1-1.5, z1+.01)                    # resalto que centra
    for x_, y_ in ANCLAJES_FONDO:                                                      # libre de los insertos
        resalto = resalto.cut(cil(x_, y_, 5.0, z1-3, z1+1))
    pieza = pieza.union(resalto)
    pieza = pieza.union(caja(-20, 20, y0-3, y0+.01, z1+.6, z1+2.4))                     # lengüeta
    x = x0 + 8
    while x <= x1 - 8:
        if not (20 < x < 46):            # deja libre el paso del USB-C
            pieza = pieza.union(caja(x-1, x+1, y0+8, y1-12, z1+2.99, z1+4.2))
        x += 5
    mx, my, _ = MODULO['centro']
    pieza = pieza.cut(caja(mx-5, mx+5, my-2, my+2, z1-2, z1+4))                         # USB-C
    for x_, y_ in ANCLAJES_FONDO:
        pieza = pieza.cut(cil(x_, y_, 1.7, z1-2, z1+4))
    return pieza


def soporte():
    s = SOPORTE
    (x0, x1), (y0, y1), _ = CAJA['x'], CAJA['y'], CAJA['z']
    x_in, x_out = x1 + s['ranura'], x1 + s['ranura'] + s['espesor']
    dx = (y1 - s['quiebre_y'])*tan(radians(s['angulo']))
    base = caja(x0, x_out, y0-8, y0, *s['base_z'])
    perfil = [(x_in, y0-8), (x_out, y0-8), (x_out, s['quiebre_y']), (x_out+dx, y1), (x_in+dx, y1), (x_in, s['quiebre_y'])]
    brazo = cq.Workplane("XY").workplane(offset=s['brazo_z'][0]).polyline(perfil).close().extrude(s['brazo_z'][1]-s['brazo_z'][0])
    pieza = base.union(brazo).edges("|Z").fillet(1.0)
    # Tuerca 1/4-20 bajo el eje de la montura, que entra de costado por adelante.
    ex = EJE[0]
    tuerca = (cq.Workplane("XZ").center(ex, 20).polygon(6, 11.45*2/sqrt(3)).extrude(6).translate((0, y0-.6, 0)))
    pieza = pieza.cut(tuerca).cut(caja(ex-5.725, ex+5.725, y0-6.6, y0-.6, -3, 20))
    pieza = pieza.cut(cil_y(ex, 20, 3.5, y0-9, y0))
    # Ranura de la lengüeta del respaldo.
    z1 = CAJA['z'][1]
    pieza = pieza.cut(caja(-20.3, 20.3, y0-3.3, y0+.1, z1+.3, z1+2.7))
    for x_, z_ in TORNILLOS_SOPORTE:
        pieza = pieza.cut(cil_y(x_, z_, 1.7, y0-9, y0+1)).cut(cil_y(x_, z_, 2.95, y0-9, y0-5))
    return pieza


def pomo_disparador():
    """P: pomo moleteado que baja un vástago sobre el pulsador."""
    y1 = CAJA['y'][1]
    x, z = DISPARADOR['x'], DISPARADOR['z']
    pomo = cil_y(x, z, 7.0, y1+.6, y1+9.6)
    for i in range(20):
        a = radians(i*18)
        pomo = pomo.cut(cil_y(x+7*cos(a), z+7*sin(a), .7, y1, y1+11))
    return pomo.union(cil_y(x, z, 2.2, y1-CAJA['pared']-3.0, y1+.7))


def pomo_hexagonal(x, y):
    z1 = CAJA['z'][1]
    return (cq.Workplane("XY").workplane(offset=z1+3).center(x, y).polygon(6, 11/(sqrt(3)/2)).extrude(8)
            .edges(">Z").chamfer(.6).cut(cil(x, y, 2.85, z1+2, z1+6.2)))


def componentes(distancia=None):
    """Volúmenes de control de lo que se compra. Cotas nominales: A MEDIR."""
    ex, ey = EJE
    p, s = HQ['placa'], HQ['sensor']
    hq = caja(ex-p/2, ex+p/2, ey-p/2, ey+p/2, HQ['z_placa'], HQ['z_placa']+HQ['espesor'])
    hq = hq.union(caja(ex-s[0]/2, ex+s[0]/2, ey-s[1]/2, ey+s[1]/2, VIDRIO_Z, HQ['z_placa']))
    hq = hq.union(caja(ex-16, ex+16, ey-16, ey+16, HQ['z_placa']+HQ['espesor'], HQ['z_placa']+HQ['espesor']+3))  # componentes atrás
    (cx, cy), (w, h) = PI['centro'], PI['placa']
    zp = PI['z_placa']
    pi = caja(cx-w/2, cx+w/2, cy-h/2, cy+h/2, zp, zp+PI['espesor'])
    pi = pi.union(caja(cx-6, cx+6, cy-6, cy+6, zp-1.2, zp))                     # RP3A0 hacia las aletas
    pi = pi.union(caja(cx-20, cx+12, cy-h/2, cy-h/2+6, zp-3.0, zp))             # conectores mini HDMI y micro USB
    pi = pi.union(caja(cx-w/2-2, cx-w/2+12, cy-6, cy+6, zp+PI['espesor'], zp+PI['espesor']+1.4))  # microSD
    d, l = CELDA['diametro'], CELDA['largo']
    bx, by, bz = CELDA['centro']
    celda = cil_x(by, bz, d/2, bx-l/2, bx+l/2)
    mx, my, mz = MODULO['centro']
    mw, mh, md = MODULO['caja']
    modulo = caja(mx-mw/2, mx+mw/2, my-mh/2, my+mh/2, mz-md/2, mz+md/2)
    y1 = CAJA['y'][1] - CAJA['pared']
    pulsador = caja(DISPARADOR['x']-6, DISPARADOR['x']+6, y1-7.3, y1-3.5, DISPARADOR['z']-6, DISPARADOR['z']+6)
    termica = caja(cx-7, cx+7, cy-7, cy+7, CAJA['pared'], zp-1.2)              # almohadilla térmica
    return dict(hq=hq, pi=pi, celda=celda, modulo=modulo, pulsador=pulsador, almohadilla=termica,
                mascara=mascara(distancia))


def piezas_impresas(distancia=None):
    f, _ = cartucho(distancia)
    q = {f"Q{i+1}": pomo_hexagonal(x, y) for i, (x, y) in enumerate(ANCLAJES_FONDO)}
    return dict(A=cuerpo(), B=frente(), F=f, T=tapa_cartucho(), E=respaldo(), K=soporte(), P=pomo_disparador(), **q)


def exportar():
    piezas = piezas_impresas(CARTUCHO['distancia_nominal'])
    with TemporaryDirectory() as t, ZipFile(ROOT/'fabricacion_L1.zip', 'w', ZIP_DEFLATED) as z:
        conjunto = cq.Assembly(name=f"Jayri_{REVISION}")
        for nombre, pieza in piezas.items():
            assert pieza.val().isValid() and len(pieza.solids().vals()) == 1, nombre
            conjunto.add(pieza, name=nombre)
            if not nombre.startswith("Q"):
                cq.exporters.export(pieza, f"{t}/{nombre}.stl", tolerance=.04, angularTolerance=.12)
                z.write(f"{t}/{nombre}.stl", f"{nombre}.stl")
        cq.exporters.export(piezas['Q1'], f"{t}/Q.stl", tolerance=.04, angularTolerance=.12)
        z.write(f"{t}/Q.stl", "Q.stl")
        for nombre, comp in componentes(CARTUCHO['distancia_nominal']).items():
            conjunto.add(comp, name=f"componente-{nombre}")
        conjunto.export(f"{t}/Jayri-{REVISION}.step")
        z.write(f"{t}/Jayri-{REVISION}.step", f"Jayri-{REVISION}.step")
    return piezas


if __name__ == "__main__":
    exportar()
    print("fabricacion_L1.zip escrito")
