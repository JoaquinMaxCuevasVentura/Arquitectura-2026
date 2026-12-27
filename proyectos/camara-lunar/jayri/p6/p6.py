"""Jayri P6.1 · la cámara de plata (CadQuery 2.7, mm).

Un estenopo a 55 mm de una hoja de 63 × 84, con un frente que sube 10 mm (shift). Sin impresora y sin
electrónica.

Ejes: X horizontal, Y arriba, Z desde el frente hacia el papel. El origen está en el eje del estenopo en
su posición baja, sobre la cara delantera del núcleo.

Lado: se modela en la convención de la P5-C y se ESPEJA en X al exportar (`espejar`). Lo impreso queda con
el soporte y el pomo a la derecha mirando la cámara de frente. Los STL y el STEP ya están espejados.

Uso:  python p6.py CARPETA        STL por vista para el renderizador, y fabricacion_P6.zip junto a este archivo
"""
import json
import sys
from math import atan2, cos, degrees, radians, sin, sqrt, tan
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import cadquery as cq

AQUI = Path(__file__).resolve().parent
REVISION = "P6.1"

# --- Óptica ----------------------------------------------------------------------------------------
DISTANCIA = 55.0                                 # del estenopo a la emulsión
ESTENOPO = 0.30                                  # diámetro; Mielenz para 450 nm da 0,290 (ver SKILL de óptica)
AREA = (60.0, 80.0)                              # ventana de imagen
CARRERA = 10.0                                   # shift
HOJA = (63.0, 84.0)                              # rinde 4 por 5×7", 9 por 8×10", 6 por 18×24 cm y 2 por 9×13 cm
# Todas las cotas en Z salen de aquí. El carro apoya en el frente y la junta lo empuja desde atrás.
CARRO_Z = (-3.3, -0.3)                           # cara delantera (apoya en el frente) y trasera
LAMINA_Z = (-0.6, -0.5)                          # la lámina, pegada al fondo de su rebaje
ESTENOPO_Z = sum(LAMINA_Z)/2                     # -0,55
PAPEL_Z = ESTENOPO_Z + DISTANCIA                 # 54,45
BOCA = dict(r_ext=16.5, r=15.0, z=-14.0, r_garganta=2.3)
# Muescas que extienden la ventana y dejan marcas en el margen: dicen qué cámara y qué lado es arriba.
MUESCAS = [(22, 24, -41.2, -39.9), (17, 19, -41.2, -39.9), (29.9, 31.2, 30, 32)]

# --- Cuerpo ----------------------------------------------------------------------------------------
NUCLEO = dict(x=(-42.0, 48.0), y=(-52.0, 52.0), z=(0.0, 58.0))
CAMARA = dict(x=(-34.5, 34.5), y=(-45.0, 45.0), z0=3.0)
FRENTE_Z = -5.0
JUNTA_FRONTAL = dict(fuera=(14.0, -14.0, 24.0), dentro=(10.0, -10.0, 20.0), hondo=0.55)
JUNTA_TRASERA = dict(fuera=(38.6, 46.3), dentro=(35.6, 43.3), hondo=0.8)
PRESOR = dict(ancho=62.0, alto=82.0, espesor=1.2)
PUERTA = dict(x=(-40.5, 46.5), y=(-47.0, 49.0), z=(58.0, 62.0))
BISAGRA = (-49.5, 64.0)                          # Y, Z del pasador
PESTILLO = dict(x=-2.0, carrera=10.0, medio=5.0)  # casi centrado en la puerta: cierra parejo
HUSILLO = dict(x=35.0, z=17.0, paso=0.7)         # M4 × 0,7
ALLEN = ((-37.5, -47.5), (-37.5, 47.5), (43.5, -47.5), (43.5, 47.5))
INSERTO = 2.2                                    # radio del piloto para inserto M3 en caliente (Ø4,4)
NIVEL = (8.0, 40.0)
SOPORTE = dict(ranura=3.0, espesor=6.0, angulo=25.0, quiebre_y=36.0, brazo_z=(11.0, 53.0),
               base_y=(-60.0, -52.0), base_z=(0.5, 58.0), alto=56.0, ojal=(16.0, 4.5), refuerzo=2.5)
TRIPODE = (0.0, 25.0)


# --- Primitivas ------------------------------------------------------------------------------------
def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def redondeada(x0, x1, y0, y1, z0, z1, r):
    return caja(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(r)


def _solido(s):
    return cq.Workplane("XY").newObject([s])


def cil(x, y, r, z0, z1):
    return _solido(cq.Solid.makeCylinder(r, z1-z0, cq.Vector(x, y, z0), cq.Vector(0, 0, 1)))


def cil_x(y, z, r, x0, x1):
    return _solido(cq.Solid.makeCylinder(r, x1-x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0)))


def cil_y(x, z, r, y0, y1):
    return _solido(cq.Solid.makeCylinder(r, y1-y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0)))


def hex_y(x, z, caras, y0, y1):
    return cq.Workplane("XZ", origin=(x, y1, z)).polygon(6, caras*2/sqrt(3)).extrude(y1-y0)


def poligono(puntos, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polyline(puntos).close().extrude(z1-z0)


def surco(p0, p1, cara, ancho=0.8, hondo=0.5):
    """Línea de mira grabada entre dos puntos de la cara de arriba ('y') o del costado libre ('x')."""
    p0, p1 = cq.Vector(*p0), cq.Vector(*p1)
    largo = (p1-p0).Length
    if cara == "y":
        b = cq.Solid.makeBox(ancho, 2*hondo, largo, cq.Vector(-ancho/2, -hondo, 0))
        b = b.rotate(cq.Vector(0, 0, 0), cq.Vector(0, 1, 0), degrees(atan2(p1.x-p0.x, p1.z-p0.z)))
    else:
        b = cq.Solid.makeBox(2*hondo, ancho, largo, cq.Vector(-hondo, -ancho/2, 0))
        b = b.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), degrees(atan2(-(p1.y-p0.y), p1.z-p0.z)))
    return _solido(b.translate(p0))


# --- Núcleo y frente ---------------------------------------------------------------------------------
def lineas_de_mira():
    """[(cara, p0, p1)]: arriba el campo horizontal; en el costado libre el vertical.

    Cada una sigue el rayo que llega a un borde de la imagen y se mira desde atrás, a lo largo del surco.
    En el costado, la raya continua es el encuadre con shift 0 y la raya a trazos, con +10."""
    y, x, fondo = NUCLEO["y"][1], NUCLEO["x"][0], NUCLEO["z"][1]
    d = fondo - ESTENOPO_Z
    out = [("y", (0, y, ESTENOPO_Z), (s*d*AREA[0]/2/DISTANCIA, y, fondo)) for s in (-1, 1)]
    for h in (0.0, CARRERA):
        for borde in (AREA[1]/2, -AREA[1]/2):
            q0, q1 = (x, h, ESTENOPO_Z), (x, h + d*(borde - h)/DISTANCIA, fondo)
            if h == 0:
                out.append(("x", q0, q1))
                continue
            n = 9                                                                    # nueve trazos
            punto = lambda t: tuple(u+t*(v-u) for u, v in zip(q0, q1))
            out += [("x", punto((i+.05)/n), punto((i+.62)/n)) for i in range(n)]
    return out


def nucleo():
    (x0, x1), (y0, y1), (z0, z1) = NUCLEO.values()
    a, b = AREA[0]/2, AREA[1]/2
    cx, cy, cz = CAMARA["x"][1], CAMARA["y"][1], CAMARA["z0"]
    n = redondeada(x0, x1, y0, y1, z0, z1, 3).cut(caja(-cx, cx, -cy, cy, cz, z1+1))
    n = n.cut(caja(-4, 4, -4, 14, -1, cz+1))                                    # paso del estenopo
    n = n.union(caja(15.6, 43, -11, y1, 0, 23))                                 # caja que tapa el husillo
    n = n.cut(caja(17.5, 41, -7.3, 16.3, -1, 21.5))                             # hueco del brazo del carro
    n = n.cut(cil_y(HUSILLO["x"], HUSILLO["z"], 2.35, -10, y1+1))
    n = n.cut(caja(30.6, x1+.1, 46.4, 49.2, 12.7, 21.3))                        # para montar la contratuerca fina M4
    # Junta frontal: anillo de terciopelo en el que apoya el carro. Cierra el paso de luz por detrás.
    n = n.cut(_anillo_frontal(-1, JUNTA_FRONTAL["hondo"]))
    # Marco del papel con talud a 45°, que se imprime sin soportes.
    marco = caja(-cx, cx, -cy, cy, PAPEL_Z-8, PAPEL_Z)
    talud = (cq.Workplane("XY").workplane(offset=PAPEL_Z-8).rect(2*cx, 2*cy)
             .workplane(offset=5).rect(2*a, 2*b).loft(ruled=True))
    marco = marco.cut(talud).cut(caja(-a, a, -b, b, PAPEL_Z-3.01, PAPEL_Z+1))
    n = n.union(marco)
    for mx0, mx1, my0, my1 in MUESCAS:
        n = n.cut(caja(mx0, mx1, my0, my1, PAPEL_Z-3.5, PAPEL_Z+.1))
    px, py = HOJA[0]/2+.3, HOJA[1]/2+.35
    n = n.cut(caja(-px, px, -py, py, PAPEL_Z, z1+1))                            # bolsillo de la hoja
    n = n.cut(caja(-34.8, -30.7, -8, 8, PAPEL_Z-1.4, z1+1))                     # uña: entra bajo el borde de la hoja
    n = n.cut(_anillo_trasero(z1-JUNTA_TRASERA["hondo"], z1+1))
    # Alero sobre la puerta: ranura de sombra y diente donde traba el pestillo.
    n = n.union(caja(-39, 45, 50.7, y1, z1-.1, 64).edges("|X and >Z").fillet(.5))
    x, m = PESTILLO["x"], PESTILLO["medio"]
    n = n.union(caja(x-m-.5, x+m-.6, 49.5, 50.8, 62.1, 63.2))
    for ex0, ex1 in ((-28, -14.35), (14.35, 28)):                               # orejas de la bisagra
        y, z = BISAGRA
        n = n.union(caja(ex0, ex1, y-.4, y+2, z1-.1, z).union(cil_x(y, z, 3, ex0, ex1)))
        n = n.cut(cil_x(y, z, 1.35, ex0-1, ex1+1))
    for ax, ay in ALLEN:
        n = n.cut(cil(ax, ay, INSERTO, -.1, 6.2))
    for ax in (-30.0, 30.0):
        n = n.cut(cil_y(ax, 30, INSERTO, y0-.1, y0+6))
    n = n.cut(cil_y(*NIVEL, 6.2, 48, y1+1))
    for cara, p0, p1 in lineas_de_mira():
        n = n.cut(surco(p0, p1, cara))
    return n


def _anillo_frontal(z0, z1):
    (x, y0, y1), (u, v0, v1) = JUNTA_FRONTAL["fuera"], JUNTA_FRONTAL["dentro"]
    return caja(-x, x, y0, y1, z0, z1).cut(caja(-u, u, v0, v1, z0-1, z1+1))


def _anillo_trasero(z0, z1):
    (x, y), (u, v) = JUNTA_TRASERA["fuera"], JUNTA_TRASERA["dentro"]
    return caja(-x, x, -y, y, z0, z1).cut(caja(-u, u, -v, v, z0-1, z1+1))


def frente():
    f = redondeada(-44, 50, -54, 54, FRENTE_Z, 0, 6)
    r = 17.2
    f = f.cut(cil(0, 0, r, -6, 1)).cut(cil(0, CARRERA, r, -6, 1)).cut(caja(-r, r, 0, CARRERA, -6, 1))
    f = f.cut(caja(-20.4, 20.4, -30.4, 40.4, CARRO_Z[0], 1))                    # guía del carro
    f = f.cut(caja(17.5, 41, -7.3, 16.3, CARRO_Z[0], 1))                        # brazo del carro
    for x, y in ALLEN:
        f = f.cut(cil(x, y, 1.7, -6, 1)).cut(cil(x, y, 2.95, -6, -2))
    for y0, y1 in ((-30.5, -30), (40, 40.5)):                                   # topes del carro en 0 y +10
        f = f.union(caja(9, 15, y0, y1, CARRO_Z[0]-.1, -.4))
    # Regla del shift: rayas de 1 mm junto a la bocina, largas en 0, 5 y 10.
    for h in range(int(CARRERA)+1):
        f = f.cut(caja(17.9, 22.4 if h % 5 == 0 else 20.2, h-.25, h+.25, FRENTE_Z-.1, FRENTE_Z+.5))
    return f


# --- Lo que se mueve -----------------------------------------------------------------------------------
def _crater(h):
    return _solido(cq.Solid.makeCone(BOCA["r"], BOCA["r_garganta"], LAMINA_Z[0]-BOCA["z"],
                                     cq.Vector(0, h, BOCA["z"]), cq.Vector(0, 0, 1)))


def carro(h):
    """Corredera con el asiento de la lámina y el brazo donde va la tuerca del husillo."""
    x, z = HUSILLO["x"], HUSILLO["z"]
    zf, zt = CARRO_Z
    c = caja(-20, 20, h-30, h+30, zf, zt).cut(caja(-7.2, 7.2, h-8.2, h+8.2, zf-1, zf+1.2))   # encastre de la bocina
    c = c.cut(_crater(h)).cut(cil(0, h, 4.2, LAMINA_Z[0], zt+1))                # cráter y asiento de la lámina
    c = c.union(caja(19, 40.5, h-7, h+6, zf+.05, 21)).cut(cil_y(x, z, 2.35, h-8, h+7))
    return c.cut(hex_y(x, z, 7.6, h-2, h+2)).cut(caja(x, x+7, h-2, h+2, z-3.8, z+3.8))


def bocina(h):
    """Cráter que sobresale. Encastra en el carro y se pega. Las rayas de los costados son el índice de la regla."""
    r, zf = BOCA["r_ext"], CARRO_Z[0]
    b = cil(0, h, r, BOCA["z"], zf).union(caja(-7, 7, h-8, h+8, zf-.1, zf+1)).cut(_crater(h))
    for s in (-1, 1):
        x0, x1 = sorted((s*(r-.45), s*(r+1)))
        b = b.cut(caja(x0, x1, h-.25, h+.25, BOCA["z"]-.1, FRENTE_Z-.1))
    return b


def lamina(h):
    return cil(0, h, 4, *LAMINA_Z).cut(cil(0, h, ESTENOPO/2, -1, 1))


def aro(h):
    """Aro de cartulina negra de 0,2 mm que aprieta la lámina contra su asiento."""
    return cil(0, h, 4, LAMINA_Z[1], CARRO_Z[1]).cut(cil(0, h, 2, -1, 1))


def tuerca(h):
    return hex_y(HUSILLO["x"], HUSILLO["z"], 7, h-1.6, h+1.6).cut(cil_y(HUSILLO["x"], HUSILLO["z"], 2, h-2, h+2))


def husillo():
    """Varilla M4 × 71 con una contratuerca fina bajo el techo y una arandela sobre él. El pomo la remata."""
    x, z = HUSILLO["x"], HUSILLO["z"]
    return cil_y(x, z, 2, -10, 61).union(cil_y(x, z, 4.5, 52.2, 53)).union(hex_y(x, z, 7, 46.6, 48.8))


def pomo():
    x, z, r = HUSILLO["x"], HUSILLO["z"], 8.0
    p = cil_y(x, z, r, 53.5, 62.5)
    for i in range(12):
        a = radians(i*30)
        p = p.cut(cil_y(x+r*cos(a), z+r*sin(a), .7, 52, 64))
    return p.cut(cil_y(x, z, 2.05, 53, 61.2))


def tapa(h, en_la_mesa=False):
    """Tapa concéntrica con faldón, ranura para terciopelo y oreja para el cordón."""
    t = cil(0, h, 19.3, -17, -9.5).cut(cil(0, h, 16.85, -14.45, -9))
    t = t.cut(cil(0, h, 17.5, -14.2, -10.2))                                     # terciopelo de 4 mm de ancho
    for i in range(24):
        s = (caja(18.7, 20, -.5, .5, -18, -14.6).rotate((0, 0, 0), (0, 0, 1), i*15).translate((0, h, 0)))
        t = t.cut(s)
    t = t.union(caja(18.6, 24.5, h-2.5, h+2.5, -17, -15).cut(cil(22.2, h, .9, -18, -14)))
    if en_la_mesa:
        t = t.rotate((0, h, 0), (1, h, 0), 90)
        bb = t.val().BoundingBox()
        t = t.translate((-66-(bb.xmin+bb.xmax)/2, SOPORTE["base_y"][0]-bb.ymin, -30-(bb.zmin+bb.zmax)/2))
    return t


# --- Puerta y cierre -------------------------------------------------------------------------------------
def _gira(p, angulo):
    y, z = BISAGRA
    return p.rotate((0, y, z), (1, y, z), angulo) if angulo else p


def _guia(x0, x1, j=0.0):
    """Perfil en T del pestillo entre x0 y x1: pie ancho abajo, cuello y placa. `j` es el juego por lado."""
    return (caja(x0, x1, 44.2-j, 48.0+j, 59.1-1.5*j, 60.0+j)
            .union(caja(x0, x1, 45.4-j, 46.8+j, 59.9, 61.2))
            .union(caja(x0, x1, 43.6-j, 49.0+j, 61.1-j/2, 62.0+j)))


def pestillo(abierto=False, angulo=0.0):
    """Corredera con pie en T: no puede salir de la puerta. Cerrada, su borde queda detrás del diente."""
    x, m = PESTILLO["x"] + (PESTILLO["carrera"] if abierto else 0), PESTILLO["medio"]
    p = _guia(x-m, x+m).union(caja(x-m, x+m, 48.9, 50.3, 61.1, 62.0))
    for k in (-3, -1, 1, 3):                                                      # estrías para el pulgar
        p = p.cut(caja(x+k-.35, x+k+.35, 43.5, 49.0, 61.6, 62.1))
    return _gira(p, angulo)


def _entrada():
    x0 = PESTILLO["x"] + PESTILLO["carrera"] + PESTILLO["medio"] + .3
    return x0, x0 + 2*PESTILLO["medio"] + .8


def tope(angulo=0.0):
    """Cierra la boca por donde se metió el pestillo (va pegado) y sirve de uñero para tirar de la puerta."""
    x0, x1 = _entrada()
    t = caja(x0+.05, x1-.1, 44.1, 48.1, 58.9, 61.2).union(caja(x0+.05, x1-.1, 43.5, 49.0, 61.05, 62.0))
    t = t.cut(caja(x0+1.2, x1-1.2, 45.6, 47.4, 59.6, 63)).cut(caja(x0+1.2, x1-1.2, 44.8, 45.7, 59.6, 61.1))
    return _gira(t, angulo)


def puerta(angulo=0.0):
    (x0, x1), (y0, y1), (z0, z1) = PUERTA.values()
    y, z = BISAGRA
    p = redondeada(x0, x1, y0, y1, z0, z1, 3)
    for x in range(-29, 36, 8):
        p = p.union(caja(x, x+1.4, -39, 38, z1-.1, z1+1))                          # estrías: la puerta se encuentra a tientas
    p = p.union(caja(-14, 14, y, -44, z0, z).union(cil_x(y, z, 3, -14, 14))).cut(cil_x(y, z, 1.35, -15, 15))
    e0, e1 = _entrada()
    p = p.cut(_guia(PESTILLO["x"]-PESTILLO["medio"]-.3, e0+.1, .2))
    p = p.cut(caja(e0, e1, 44.0, 48.2, 58.8, z1+1)).cut(caja(e0, e1, 43.4, y1+1, 61.0, z1+1))
    return _gira(p, angulo)


def presor(angulo=0.0):
    a, b, z = PRESOR["ancho"]/2, PRESOR["alto"]/2, PUERTA["z"][0]
    return _gira(redondeada(-a, a, -b, b, z-PRESOR["espesor"], z, 2), angulo)


# --- Soporte ---------------------------------------------------------------------------------------------
def soporte():
    """Una sola pieza en L: base con la tuerca del trípode, brazo a 3 mm del núcleo y ala con ojal."""
    s = SOPORTE
    yb0, yb1 = s["base_y"]
    xi = NUCLEO["x"][1] + s["ranura"]
    xe = xi + s["espesor"]
    k = redondeada(-42, xe, yb0, yb1, *s["base_z"], 2)
    y1, yq, t = s["alto"], s["quiebre_y"], tan(radians(s["angulo"]))
    dx = (y1-yq)*t
    r = s["refuerzo"]
    k = k.union(poligono([(xi, yb1-3), (xe, yb1-3), (xe, yq), (xe+dx, y1), (xi+dx, y1), (xi, yq)], *s["brazo_z"]))
    k = k.union(poligono([(xi+.1, yb1-.1), (xi-r, yb1-.1), (xi-r, yb1), (xi, yb1+r), (xi+.1, yb1+r)], *s["brazo_z"]))
    x, z = TRIPODE
    k = k.cut(hex_y(x, z, 11.7, yb0+1.6, yb1+.1)).cut(cil_y(x, z, 3.5, yb0-1, yb1+1))
    for xs in (-30.0, 30.0):
        k = k.cut(cil_y(xs, 30, 1.7, yb0-1, yb1+1)).cut(cil_y(xs, 30, 2.95, yb0-1, yb0+3))
    (xo, yo, zo), (largo, ancho) = centro_ojal(), s["ojal"]
    ojal = (cq.Workplane("XY").box(12, ancho, largo).edges("|X").fillet(ancho/2-.05)
            .rotate((0, 0, 0), (0, 0, 1), -s["angulo"]).translate((xo, yo, zo)))
    return k.cut(ojal)


def centro_ojal():
    s = SOPORTE
    yo = s["alto"] - 6.5
    xo = NUCLEO["x"][1] + s["ranura"] + s["espesor"]/2 + (yo-s["quiebre_y"])*tan(radians(s["angulo"]))
    return xo, yo, sum(s["brazo_z"])/2


# --- Conjunto --------------------------------------------------------------------------------------------
SE_IMPRIMEN = ("nucleo", "frente", "carro", "bocina", "puerta", "presor", "pestillo", "tope", "soporte", "tapa", "pomo")


def piezas(h=0.0, puerta_abierta=False, tapa_puesta=True, cerrado=True, juntas=True, hoja=False):
    """{nombre: (sólido, material)} en la convención de modelo (sin espejar)."""
    if not 0 <= h <= CARRERA:
        raise ValueError("shift fuera de los topes")
    g = 90 if puerta_abierta else 0
    p = {
        "nucleo": (nucleo(), "negro"), "frente": (frente(), "blanco"), "carro": (carro(h), "negro"),
        "bocina": (bocina(h), "negro"),
        "lamina": (lamina(h), "plata"), "aro": (aro(h), "oscuro"), "tuerca": (tuerca(h), "laton"),
        "husillo": (husillo(), "aluminio"), "pomo": (pomo(), "aluminio"),
        "puerta": (puerta(g), "negro"), "presor": (presor(g), "negro"),
        "pestillo": (pestillo(not cerrado, g), "aluminio"), "tope": (tope(g), "negro"),
        "pasador": (cil_x(*BISAGRA, 1, -28, 28), "aluminio"), "nivel": (cil_y(*NIVEL, 6, 48, 51.9), "cera"),
        "soporte": (soporte(), "gris"), "tapa": (tapa(h, en_la_mesa=not tapa_puesta), "negro"),
    }
    if juntas:
        p["junta_frontal"] = (_anillo_frontal(CARRO_Z[1], JUNTA_FRONTAL["hondo"]), "terciopelo")
        z = NUCLEO["z"][1]
        p["junta_trasera"] = (_anillo_trasero(z-JUNTA_TRASERA["hondo"], z), "terciopelo")
    if hoja:
        p["hoja"] = (caja(-HOJA[0]/2, HOJA[0]/2, -HOJA[1]/2, HOJA[1]/2, PAPEL_Z, PAPEL_Z+.25), "papel")
    return p


def espejar(p):
    return {n: (s.mirror("YZ"), m) for n, (s, m) in p.items()}


# Cómo se apoya cada pieza en la cama: (eje, grados) sucesivos desde la posición de montaje.
CAMA = {n: [] for n in SE_IMPRIMEN} | {"bocina": [("x", 180)], "pestillo": [("x", 180)], "pomo": [("x", 90)]}


def en_la_cama(nombre, s):
    for eje, g in CAMA[nombre]:
        s = s.rotate((0, 0, 0), (1, 0, 0) if eje == "x" else (0, 1, 0), g)
    bb = s.val().BoundingBox()
    return s.translate((-(bb.xmin+bb.xmax)/2, -(bb.ymin+bb.ymax)/2, -bb.zmin))


VISTAS = [("frente", dict(tapa_puesta=False)), ("tapada", dict(h=5.0)),
          ("abierta", dict(h=CARRERA, puerta_abierta=True, cerrado=False, tapa_puesta=False, hoja=True))]


def exportar(salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    indice = []
    for nombre, estado in VISTAS:
        lista = []
        for n, (s, m) in espejar(piezas(**estado)).items():
            cq.exporters.export(s, str(salida/f"{nombre}_{n}.stl"), tolerance=.03, angularTolerance=.1)
            lista.append({"archivo": f"{nombre}_{n}.stl", "material": m, "pieza": n})
        indice.append({"vista": nombre, "piezas": lista})
    (salida/"indice.json").write_text(json.dumps(indice, indent=1))
    conjunto = espejar(piezas())
    with TemporaryDirectory() as t, ZipFile(AQUI/"fabricacion_P6.zip", "w", ZIP_DEFLATED) as z:
        ens = cq.Assembly(name=f"Jayri_{REVISION}")
        for n, (s, _) in conjunto.items():
            ens.add(s, name=n)
        for n in SE_IMPRIMEN:
            cq.exporters.export(en_la_cama(n, conjunto[n][0]), f"{t}/{n}.stl", tolerance=.03, angularTolerance=.1)
            z.write(f"{t}/{n}.stl", f"stl/{n}.stl")
        ens.export(f"{t}/c.step")
        z.write(f"{t}/c.step", f"Jayri-{REVISION}.step")
        z.writestr("LEEME.txt", f"Jayri {REVISION}. STL en mm, ya apoyados en la cama. No mezclar con piezas de la P6 anterior.\n")


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else "_stl")
