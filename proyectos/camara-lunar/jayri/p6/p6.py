"""Jayri P6 · la cámara de plata, sin impresora ni electrónica (CadQuery 2.7, mm).

Sale de la P5-C de Codex (rama codex/jayri-p5-compacta) sin la base de la imprenta ni ningún
componente electrónico, con la óptica del P3 y los acabados que eligió Joaco:
  - frente hueso con cuatro Allen a ras y la bocina con su tapa concéntrica;
  - núcleo y puerta negros; la puerta se abre hacia abajo sobre una bisagra;
  - un solo pomo de aluminio arriba: sube el estenopo por un husillo M4 × 0,7 (0 a 10 mm);
  - la puerta se cierra con un pestillo de corredera embutido en su canto superior, que se traba bajo un
    alero fino del núcleo; el alero es además una ranura de sombra que tapa la luz sobre la puerta;
  - la altura del shift se lee desde atrás por una ventanilla en el costado, con su regla;
  - nivel y líneas de mira arriba; soporte gris doblado con la tuerca del trípode; punta al costado.

Ejes del proyecto: X horizontal, Y arriba, Z desde el estenopo (origen, posición baja) hacia el papel.
Los renders anteriores del proyecto mostraban el espejo del sólido. Para que la pieza impresa sea la
que Joaco aprobó en esas imágenes, todo se modela como en la P5-C y se ESPEJA en X al exportar.
Uso:  python p6.py SALIDA/
"""
import json
import sys
from math import radians, sqrt, tan
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import cadquery as cq

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "alternativas"))
from alternativas import caja, redondeada, cil, cil_y, poligono, moleteado, pomo_y, bocina  # noqa: E402

REVISION = "P6"
PAPEL_Z, AREA, CARRERA = 55.0, (60.0, 80.0), 10.0     # del P3
HOJA = (64.0, 84.0)                                  # papel con 2 mm de margen; ventana útil 60 × 80
NUCLEO = dict(x=(-42.0, 48.0), y=(-52.0, 52.0), z=(0.0, 58.0))
CAMARA = dict(x=(-34.5, 34.5), y=(-45.0, 45.0), z=(1.2, 56.0))
HUSILLO = dict(x=35.0, z=17.0, paso=0.7)             # M4 × 0,7: 14,3 vueltas de 0 a 10 mm
PESTILLO = dict(x=-17.0, carrera=10.0)                # corredera embutida en el canto de la puerta
BISAGRA = (-49.5, 63.0)                              # Y, Z del pasador de la puerta
ALLEN = ((-37, -47), (-37, 47), (43, -47), (43, 47))
NIVEL = (8.0, 40.0)
SOPORTE = dict(ranura=3.0, espesor=6.0, angulo=20.0, quiebre=0.68, brazo_z=(14.0, 44.0), base_y=(-60.0, -52.0),
               alto=56.0, ojal=(16.0, 4.5))   # ala más cerrada (P3: 40°) y con un ojal para colgar
TRIPODE = (0.0, 25.0)                                # X, Z de la tuerca 1/4-20, bajo el estenopo


def cil_x(y, z, r, x0, x1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, x1 - x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))])


def hex_y(x, z, caras, y0, y1):
    return cq.Workplane("XZ", origin=(x, y1, z)).polygon(6, caras * 2 / sqrt(3)).extrude(y1 - y0)


# --- Núcleo y frente -------------------------------------------------------------------------------
def nucleo():
    (x0, x1), (y0, y1), (z0, z1) = NUCLEO.values()
    a = redondeada(x0, x1, y0, y1, z0, z1, 3).cut(caja(*CAMARA["x"], *CAMARA["y"], *CAMARA["z"]))
    a = a.cut(caja(-4, 4, -4, 14, -1, 2))                                       # paso del estenopo
    a = a.union(caja(15.6, 43, -11, 52, 0.0, 23))                               # blindaje del husillo
    a = a.cut(caja(-20.4, 20.4, -30.4, 40.4, -0.1, 0.30))                       # asiento de la corredera
    a = a.cut(caja(17.5, 41, -7.3, 16.3, -4, 21.5))                             # bolsillo del brazo del carro
    a = a.cut(cil_y(HUSILLO["x"], HUSILLO["z"], 2.35, -10, 53))                 # canal del husillo
    a = a.cut(caja(31, 48.1, 46.4, 49.2, 12.7, 21.3))                           # acceso al collar partido
    for x, y in ALLEN:
        a = a.cut(cil(x, y, 2.1, -0.1, 6.2))                                    # pilotos de insertos M3
    # Ventanilla de la regla en el costado: se ve el índice del carro desde atrás.
    a = a.cut(caja(41, 48.1, -2.5, 12.5, 2.5, 9.5))
    for h in range(11):
        a = a.cut(caja(47.5, 48.1, h - .15, h + .15, 9.8, 12.5 if h % 5 else 14.0))
    # Atrás: marco del papel a Z = 55, bolsillo de la hoja, junta y media luna para la yema.
    anillo = caja(-37, 37, -46, 46, 57.3, 58.1).cut(caja(-34, 34, -43, 43, 57, 59))
    a = a.cut(anillo)
    marco = caja(-34.5, 34.5, -45, 45, 52, 55).cut(caja(-AREA[0]/2, AREA[0]/2, -AREA[1]/2, AREA[1]/2, 51, 56))
    a = a.union(marco).cut(caja(-HOJA[0]/2 - .35, HOJA[0]/2 + .35, -HOJA[1]/2 - .35, HOJA[1]/2 + .35, 55, 60))
    a = a.cut(cil(-29, 0, 6, 55, 60))
    # Alero sobre el canto superior de la puerta, con el diente donde se traba el pestillo.
    a = a.union(caja(-39, 44, 50.4, 52, 57.9, 62.9).edges("|X").fillet(.6))
    x = PESTILLO["x"]
    a = a.union(caja(x - 5, x + 4.5, 49.9, 50.45, 61.1, 61.5))                  # diente bajo el alero
    a = a.cut(caja(-24.4, 0.4, 46.0, 50.4, 56.8, 58.1))                         # rebaje para el canto engrosado
    # Arriba: nivel de burbuja y líneas de mira del campo horizontal (±28,6°).
    a = a.cut(cil_y(*NIVEL, 6.2, 48, 53))
    for signo in (-1, 1):
        largo = 38 / cos_mira()
        surco = (caja(-.4, .4, 51.5, 53, 0, largo)
                 .rotate((0, 0, 0), (0, 1, 0), signo * 28.6))
        a = a.cut(surco)
    # Insertos para el soporte, desde abajo.
    for x in (-30.0, 30.0):
        a = a.cut(cil_y(x, 30, 2.1, y0 - .1, y0 + 6))
    return a


def cos_mira():
    from math import cos
    return cos(radians(28.6))


def frente():
    p = redondeada(-44, 50, -54, 54, -5, 0, 6)
    p = p.cut(cil(0, 0, 17.2, -6, 1)).cut(cil(0, CARRERA, 17.2, -6, 1)).cut(caja(-17.2, 17.2, 0, CARRERA, -6, 1))
    p = p.cut(caja(-20.4, 20.4, -30.4, 40.4, -3.35, 0.1))                       # corredera
    p = p.cut(caja(17.5, 41, -7.3, 16.3, -3.3, 0.1))                            # brazo del carro
    for x, y in ALLEN:
        p = p.cut(cil(x, y, 1.7, -6, 1)).cut(cil(x, y, 2.95, -6, -3))
    for y0, y1 in ((-31, -30), (40, 41)):                                       # topes del carro en 0 y +10
        p = p.union(caja(9, 15, y0, y1, -3, -0.4))
    return p


# --- Lo que se mueve -------------------------------------------------------------------------------
def carro(h):
    """Corredera con la bocina, el estenopo, el brazo con la tuerca del husillo y el índice de la regla."""
    x, z = HUSILLO["x"], HUSILLO["z"]
    c = bocina(0, h, 16.5, 15, -14, -2.9)
    c = c.union(caja(-20, 20, h - 30, h + 30, -3, 0).cut(cil(0, h, 2, -4, 1))).cut(cil(0, h, 3.2, -.3, 1))
    c = c.union(caja(19, 40.5, h - 7, h + 6, -2.95, 21)).cut(cil_y(x, z, 2.35, h - 8, h + 7))
    c = c.cut(hex_y(x, z, 7.6, h - 2.0, h + 2.0)).cut(caja(x, x + 7, h - 2, h + 2, z - 3.8, z + 3.8))
    return c.union(caja(40.5, 46.5, h - .35, h + .35, 4.0, 8.0))                 # índice que asoma en la ventanilla


def lamina(h):
    """Estenopo de 0,33 mm en lámina de plata (o latón) de 0,05–0,1 mm."""
    return cil(0, h, 3, -.3, 0).cut(cil(0, h, .165, -1, 1))


def tuerca(h):
    return hex_y(HUSILLO["x"], HUSILLO["z"], 7, h - 1.6, h + 1.6).cut(cil_y(HUSILLO["x"], HUSILLO["z"], 2, h - 2, h + 2))


def husillo():
    x, z = HUSILLO["x"], HUSILLO["z"]
    return (cil_y(x, z, 2, -10, 53.5).union(cil_y(x, z, 3.3, 52.3, 53)).union(cil_y(x, z, 3.3, 46.8, 48.9)))


def pomo_shift():
    return pomo_y(HUSILLO["x"], HUSILLO["z"], 8, 53.5, 62.5, n=12).cut(cil_y(HUSILLO["x"], HUSILLO["z"], 2, 53, 55))


def pestillo(abierto=False, angulo=0.0):
    """Corredera de 10 × 4 mm embutida en el canto superior de la puerta, al ras de su cara. Cerrada, su
    borde superior queda delante del diente del alero y la puerta no gira; corrida 10 mm, la puerta se abre."""
    x = PESTILLO["x"] + (PESTILLO["carrera"] if abierto else 0)
    p = caja(x - 5, x + 5, 46.4, 50.3, 59.6, 61.0).union(caja(x - 4, x + 4, 47.4, 49.0, 58.8, 59.61))
    for k in (-3, 0, 3):                                                       # estrías para el pulgar
        p = p.cut(caja(x + k - .4, x + k + .4, 46.3, 49.6, 60.7, 61.1))
    y, z = BISAGRA
    return p.rotate((0, y, z), (1, y, z), angulo)


def puerta(angulo=0.0):
    y, z = BISAGRA
    e = redondeada(-39, 44, -47, 50, 58, 61, 3)
    for x in range(-29, 35, 8):
        e = e.union(caja(x, x + 1.4, -39, 38, 60.9, 62))                         # estrías para encontrarla a tientas
    e = e.union(caja(-14, 14, y, -44, 59.5, 62.5)).union(cil_x(y, z, 3, -14, 14))
    e = e.cut(cil_x(y, z, 1.35, -15, 15))
    e = e.union(caja(-30.6, 30.6, -40.6, 40.6, 56.4, 58.1))                      # presor; la espuma va aparte
    # Canto superior engrosado y rebajado donde vive el pestillo, con su guía en T.
    x, c = PESTILLO["x"], PESTILLO["carrera"]
    e = e.union(caja(-24, 0, 46.4, 49.8, 57.0, 58.05))
    e = e.cut(caja(-24, 0, 49.8, 50.1, 57.0, 61.1))                              # el canto baja 0,2 mm: pasa bajo el diente
    e = e.cut(caja(x - 5.3, x + c + 5.3, 46.1, 49.9, 59.5, 61.1))
    e = e.cut(caja(x - 4.3, x + c + 4.3, 47.1, 49.3, 58.7, 59.6))
    return e.rotate((0, y, z), (1, y, z), angulo)


def bisagra():
    y, z = BISAGRA
    orejas = None
    for x0, x1 in ((-28, -14.35), (14.35, 28)):
        ala = caja(x0, x1, y - 0.4, y + 2, 58, 63).union(cil_x(y, z, 3, x0, x1)).cut(cil_x(y, z, 1.35, x0 - 1, x1 + 1))
        orejas = ala if orejas is None else orejas.union(ala)
    return orejas


def tapa(h, en_la_mesa=False):
    """Tapa concéntrica moleteada con faldón forrado de terciopelo y oreja para el cordón."""
    t = cil(0, h, 19.3, -17, -9.5).cut(cil(0, h, 16.85, -14.45, -9))
    t = moleteado(t, 0, h, 19.3, -17, -14.6, n=24)
    t = t.union(caja(18.8, 24.5, h - 2.5, h + 2.5, -17, -15).cut(cil(22.2, h, .9, -18, -14)))
    if en_la_mesa:
        t = t.rotate((0, h, 0), (1, h, 0), 90)
        bb = t.val().BoundingBox()
        t = t.translate((-62 - (bb.xmin + bb.xmax)/2, SOPORTE["base_y"][0] - bb.ymin, -60 - (bb.zmin + bb.zmax)/2))
    return t


def soporte():
    """K: base bajo la cámara con la tuerca del trípode y brazo doblado a 3 mm, como en el P3."""
    s = SOPORTE
    yb0, yb1 = s["base_y"]
    x_in = NUCLEO["x"][1] + s["ranura"]
    x_out = x_in + s["espesor"]
    base = redondeada(-42, x_out, yb0, yb1, 0.5, 58, 2)      # detrás del frente, que baja hasta Y = -54
    x, z = TRIPODE
    base = base.cut(hex_y(x, z, 11.7, yb0 + 1.6, yb1 + .1)).cut(cil_y(x, z, 3.5, yb0 - 1, yb1 + 1))
    for xs in (-30.0, 30.0):
        base = base.cut(cil_y(xs, 30, 1.7, yb0 - 1, yb1 + 1)).cut(cil_y(xs, 30, 2.95, yb0 - 1, yb0 + 3))
    y1 = s["alto"]
    yq = yb1 + (NUCLEO["y"][1] - yb1) * s["quiebre"]
    t = tan(radians(s["angulo"]))
    dx = (y1 - yq) * t
    perfil = [(x_in, yb1), (x_out, yb1), (x_out, yq), (x_out + dx, y1), (x_in + dx, y1), (x_in, yq)]
    brazo = poligono(perfil, *s["brazo_z"])
    # Ojal en el ala: pasa una dragonera para colgar la cámara y el cordón de la tapa.
    largo, ancho = s["ojal"]
    yo = y1 - 6.5
    xo = x_in + s["espesor"] / 2 + (yo - yq) * t
    zc = sum(s["brazo_z"]) / 2
    ojal = (cq.Workplane("XY").box(12, ancho, largo).edges("|X").fillet(ancho / 2 - .05)
            .rotate((0, 0, 0), (0, 0, 1), -s["angulo"]).translate((xo, yo, zc)))
    return base, brazo.cut(ojal)


def nivel():
    return cil_y(*NIVEL, 6.0, 48.2, 52.6)


def punta():
    """Punta para raspar y perforar, en dos grapas sobre el costado izquierdo."""
    x, z = NUCLEO["x"][0] - 4.5, 30.0
    cuerpo = cil_y(x, z, 2.4, -40, 22).union(
        cq.Workplane("XY").newObject([cq.Solid.makeCone(2.4, .2, 14, cq.Vector(x, 22, z), cq.Vector(0, 1, 0))]))
    for i in range(10):
        cuerpo = cuerpo.cut(cil_y(x, z, 2.6, -36 + i*2.2, -35.2 + i*2.2).cut(cil_y(x, z, 2.1, -40, 40)))
    grapas = caja(x - 3, NUCLEO["x"][0], -30, -24, z - 3.5, z + 3.5).union(caja(x - 3, NUCLEO["x"][0], 6, 12, z - 3.5, z + 3.5))
    return cuerpo, grapas.cut(cil_y(x, z, 2.45, -40, 40))


# --- Conjunto --------------------------------------------------------------------------------------
def piezas(h=0.0, puerta_abierta=False, tapa_puesta=True, cerrado=True):
    if not 0 <= h <= CARRERA:
        raise ValueError("shift fuera de los topes")
    base, brazo = soporte()
    estilete, grapas = punta()
    p = {
        "nucleo": (nucleo().union(bisagra()).union(grapas), "negro"),   # orejas y grapas se imprimen con él
        "frente": (frente(), "blanco"), "carro": (carro(h), "negro"),
        "lamina": (lamina(h), "laton"), "tuerca": (tuerca(h), "laton"), "husillo": (husillo(), "aluminio"),
        "pomo_shift": (pomo_shift(), "aluminio"),
        "puerta": (puerta(90 if puerta_abierta else 0), "negro"),
        "pestillo": (pestillo(not cerrado, 90 if puerta_abierta else 0), "aluminio"),
        "pasador": (cil_x(*BISAGRA, 1, -29, 29), "aluminio"), "nivel": (nivel(), "cera"),
        "soporte_base": (base, "gris"), "soporte_brazo": (brazo, "gris"),
        "punta": (estilete, "aluminio"),
    }
    p["tapa"] = (tapa(h, en_la_mesa=not tapa_puesta), "negro")
    return p


def espejar(p):
    """De la convención de la P5-C a la pieza que se imprime: espejo en X."""
    return {n: (s.mirror("YZ"), m) for n, (s, m) in p.items()}


VISTAS = [
    ("P6", dict(tapa_puesta=False), (0.42, -0.80, 0.42)),
    ("P6-puerta", dict(h=CARRERA, puerta_abierta=True, cerrado=False), (-0.56, 0.72, 0.48)),
    ("P6-arriba", dict(h=5.0), (0.30, -0.42, 0.86)),
    ("P6-atras", dict(), (-0.48, 0.74, 0.48)),
]


def exportar(salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    indice = []
    for nombre, estado, direccion in VISTAS:
        lista = []
        for n, (s, m) in espejar(piezas(**estado)).items():
            archivo = f"{nombre}_{n}.stl"
            cq.exporters.export(s, str(salida / archivo), tolerance=.05, angularTolerance=.15)
            lista.append({"archivo": archivo, "material": m})
        indice.append({"letra": nombre, "nombre": nombre, "direccion": direccion, "piezas": lista})
    (salida / "indice.json").write_text(json.dumps(indice, indent=1))
    # Fabricación: STEP del conjunto (cerrado, shift 0) y STL de cada pieza, ya espejados.
    conjunto = espejar(piezas())
    with TemporaryDirectory() as t, ZipFile(AQUI / "fabricacion_P6.zip", "w", ZIP_DEFLATED) as z:
        ens = cq.Assembly(name=f"Jayri_{REVISION}")
        for n, (s, _) in conjunto.items():
            ens.add(s, name=n)
            if n not in ("nivel", "lamina", "pasador", "husillo", "tuerca"):    # se compran o se tornean
                cq.exporters.export(s, f"{t}/{n}.stl", tolerance=.04, angularTolerance=.12)
                z.write(f"{t}/{n}.stl", f"{n}.stl")
        ens.export(f"{t}/Jayri-{REVISION}.step")
        z.write(f"{t}/Jayri-{REVISION}.step", f"Jayri-{REVISION}.step")


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else "_stl")
