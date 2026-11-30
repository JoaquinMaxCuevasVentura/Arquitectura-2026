"""Jayri P5 · la cámara única de plata y litio (estudio de volumen con componentes, CadQuery 2.7).

Un solo cuerpo hace las dos capas en la misma toma:
  - arriba, el núcleo óptico del P3: estenopo a 55 mm de un papel de 60 × 80, shift de 0 a +10,
    bocina cónica y tapa concéntrica. Es lo hallado en plata;
  - junto al estenopo, el ojo pobre: un MLX90640 girado 90° (24 × 32 en 35° × 55°) detrás de una ventana;
  - abajo, la imprenta: un mecanismo térmico de 80 mm, su rollo y la Pi Zero 2 W. Por la ranura sale la
    tira con la propuesta de la máquina a escala 1:1 y dos agujeros de registro;
  - la base del soporte doblado guarda el litio: dos celdas 18650, el cargador y el INA219;
  - la punta para raspar y perforar vive en el costado izquierdo, y la bandeja recibe la placa.

Ejes del proyecto: X horizontal, Y arriba, Z desde el estenopo (en posición baja, origen) hacia el papel.
Uso:  python unica.py SALIDA/   (STL por pieza y un índice para render_alternativas.py)
"""
import json
import sys
from math import radians, tan, sin, cos
from pathlib import Path

import cadquery as cq

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "alternativas"))
sys.path.insert(0, str(AQUI.parent / "digital" / "software"))
from alternativas import caja, redondeada, cil, cil_y, bocina, moleteado, poligono, caja_de  # noqa: E402

REVISION = "P5"
PAPEL_Z, AREA, SHIFT = 55.0, (60.0, 80.0), (0.0, 10.0)        # del P3 (prototipo/parametros.py)
NUCLEO = dict(x=(-42.0, 48.0), y=(-52.0, 52.0), z=(0.0, 58.0))
CAMARA = dict(x=(-34.5, 34.5), y=(-45.0, 45.0), z=(1.2, 56.0))  # hueco negro mate
MODULO = dict(x=(-45.0, 51.0), y=(-98.0, -54.0), z=(0.0, 66.0), pared=2.5)
BASE = dict(x=(-46.0, 66.0), y=(-122.0, -98.0), z=(-34.0, 70.0), pared=2.0)
RANURA = dict(x=(-41.0, 41.0), y=(-94.4, -92.8))                # salida de la tira de 80 mm
OJO = dict(x=33.0, y=38.0, ventana=(14.0, 16.0), campo=(35.0, 55.0))
POMOS = dict(alcance=-22.0, shift=26.0, boton=2.0, z=22.0, radio=11.0)
BANDEJA = dict(centro_z=-100.0, registro_x=33.0)                # los pernos coinciden con capas.TIRA


def cil_x(y, z, r, x0, x1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, x1-x0, cq.Vector(x0, y, z), cq.Vector(1, 0, 0))])


def cono_y(x, z, r0, r1, y0, y1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCone(r0, r1, y1-y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))])


def cuerpo_hueco(d, pared):
    (x0, x1), (y0, y1), (z0, z1) = d["x"], d["y"], d["z"]
    return redondeada(x0, x1, y0, y1, z0, z1, 3).cut(caja(x0+pared, x1-pared, y0+pared, y1-pared, z0+pared, z1-pared))


# --- Piezas ------------------------------------------------------------------------------------------
def nucleo():
    (x0, x1), (y0, y1), (z0, z1) = NUCLEO.values()
    p = redondeada(x0, x1, y0, y1, z0, z1, 3).cut(caja(*CAMARA["x"], *CAMARA["y"], *CAMARA["z"]))
    p = p.cut(caja(-4, 4, -4, 14, -1, 2))                                   # paso del estenopo en sus dos alturas
    vx, vy = OJO["ventana"]
    p = p.cut(caja(OJO["x"]-vx/2, OJO["x"]+vx/2, OJO["y"]-vy/2, OJO["y"]+vy/2, -1, 12))   # bolsillo del ojo, sellado
    p = p.cut(caja(-8, 18, 45.8, 50.8, 26, 54))                              # bolsillo del GNSS bajo la tapa superior
    return p


def frente():
    p = redondeada(-44, 50, -54, 54, -5, 0, 6)
    p = p.cut(cil(0, 0, 17.2, -6, 1)).cut(cil(0, 10, 17.2, -6, 1)).cut(caja(-17.2, 17.2, 0, 10, -6, 1))
    vx, vy = OJO["ventana"]
    p = p.cut(caja(OJO["x"]-vx/2, OJO["x"]+vx/2, OJO["y"]-vy/2, OJO["y"]+vy/2, -6, 1))
    p = p.cut(caja(-20.4, 20.4, -30.4, 40.4, -3.2, 1))                     # rebaje donde corre la corredera
    for x, y in ((-37, -47), (-37, 47), (43, -47), (43, 47)):                # Allen a ras, como el P3
        p = p.cut(cil(x, y, 2.95, -6, -3))
    return p


def corredera(h=0.0):
    """La bocina cónica con el estenopo, a la altura h del shift."""
    b = bocina(0, h, 16.5, 15, -14, -2.9)
    return b.union(caja(-20, 20, h-30, h+30, -3, 0).cut(cil(0, h, 2, -4, 1))).cut(cil(0, h, 3.2, -.3, 1))   # asiento de la lámina


def lamina(h=0.0):
    """El estenopo: lámina de plata (o latón) de 0,1 mm con un agujero de 0,33 mm."""
    return cil(0, h, 3, -.3, 0)


def tapa_en_la_mesa():
    t = cil(0, 0, 19.3, 0, 7).cut(cil(0, 0, 16.8, 2.4, 8))
    t = moleteado(t, 0, 0, 19.3, 0, 7, n=36)
    t = t.rotate((0, 0, 0), (1, 0, 0), 90)                                   # boca abajo sobre la mesa
    return t.translate((-70, BASE["y"][0] + 7, -52))


def ojo_termico():
    x, y = OJO["x"], OJO["y"]
    return caja(x-6, x+6, y-6, y+6, -.6, 0).union(cil(x, y, 3.2, -1.6, -.6))


def pomos():
    r, z = POMOS["radio"], POMOS["z"]
    y1 = NUCLEO["y"][1]
    p = cil_y(POMOS["alcance"], z, r, y1, y1+12).union(cil_y(POMOS["shift"], z, r, y1, y1+12))
    return p, cil_y(POMOS["boton"], z, 3.5, y1, y1+4)


def modulo():
    p = cuerpo_hueco(MODULO, MODULO["pared"])
    return p.cut(caja(*RANURA["x"], *RANURA["y"], -1, 4))


def dientes():
    """Borde de corte bajo la ranura: la tira se arranca contra él."""
    x0, x1 = RANURA["x"]
    d = caja(x0, x1, RANURA["y"][0]-1.6, RANURA["y"][0]-.6, -2.2, 0)
    for i in range(41):
        x = x0 + 1 + i*(x1-x0-2)/40
        d = d.union(poligono([(x-.9, RANURA["y"][0]-.6), (x+.9, RANURA["y"][0]-.6), (x, RANURA["y"][0]-.1)], -2.2, -1.2))
    return d


def respaldo():
    (x0, x1), (y0, y1), _ = NUCLEO.values()
    z = NUCLEO["z"][1]
    p = redondeada(x0, x1, y0, y1, z, z+3, 3)
    for x in range(int(x0)+8, int(x1)-6, 5):
        p = p.union(caja(x-1, x+1, y0+8, y1-8, z+2.99, z+4.2))
    bisagra = cil_x(y0-.6, z+5, 1.4, x0+10, x1-10)                         # abre hacia abajo, sobre el módulo
    pestillo = caja(-6, 6, y1, y1+4, z+1, z+6)
    return p, bisagra.union(pestillo)


def soporte():
    """K: la base guarda el litio y se adelanta como bandeja de la tira; el brazo doblado sube a la derecha."""
    (x0, x1), (y0, y1), (z0, z1) = BASE["x"], BASE["y"], BASE["z"]
    base = redondeada(x0, x1, y0, y1, z0, z1, 3).cut(caja(x0+2, x1-2, y0+2, y1-2, -12, z1-2))
    base = base.cut(cil_y(30, 20, 3.5, y0-1, y0+3))                         # tuerca 1/4-20 bajo el estenopo (aprox.)
    xe = NUCLEO["x"][1] + 3                                                  # ranura de sombra de 3 mm (P3)
    yq = -52 + 104*.68
    dx = (52 - yq)*tan(radians(40))
    perfil = [(xe, y1), (xe+6, y1), (xe+6, yq), (xe+6+dx, 52+6), (xe+dx, 52+6), (xe, yq)]
    brazo = poligono(perfil, 8, 50)
    return base, brazo


def tira():
    """La tira que acaba de salir: baja desde la ranura y se apoya en el labio de la base."""
    y_r = sum(RANURA["y"])/2
    y_m = BASE["y"][1] + .15                                                 # apoyada sobre la base
    perfil = [(y_r+.15, 0), (y_r-.15, 0), (y_m, -8), (y_m, -32), (y_m+.3, -32), (y_m+.3, -8.4)]
    papel = cq.Workplane("YZ").polyline(perfil).close().extrude(80).translate((-40, 0, 0))
    puntos = None
    for k in range(28):
        x = -26 + 52*k/27
        z = -22 + 3*sin(x/6)
        p = cil_y(x, z, .9, y_m+.3, y_m+.45)
        puntos = p if puntos is None else puntos.union(p)
    return papel, puntos


def punta():
    """Punta para raspar y perforar, sujeta al costado izquierdo con dos grapas."""
    x, z = NUCLEO["x"][0]-4.5, 30
    cuerpo = cil_y(x, z, 2.4, -40, 22).union(cono_y(x, z, 2.4, .2, 22, 36))
    for i in range(10):
        cuerpo = cuerpo.cut(cil_y(x, z, 2.6, -36+i*2.2, -35.2+i*2.2).cut(cil_y(x, z, 2.1, -40, 40)))
    grapas = caja(x-3, NUCLEO["x"][0], -30, -24, z-3.5, z+3.5).union(caja(x-3, NUCLEO["x"][0], 6, 12, z-3.5, z+3.5))
    return cuerpo.rotate((x, 0, z), (x, 1, z), 0), grapas.cut(cil_y(x, z, 2.45, -40, 40))


def bandeja():
    """La placa: bandeja de aluminio con la copia de plata en un rebaje, capa de cera negra y dos pernos."""
    zc = BANDEJA["centro_z"]
    y0 = BASE["y"][0]
    caja_b = caja(-46, 46, y0, y0+6, zc-56, zc+56).edges("|Y").fillet(4)
    caja_b = caja_b.cut(caja(-42, 42, y0+3, y0+7, zc-52, zc+52))
    cera = caja(-42, 42, y0+3, y0+4.2, zc-52, zc+52).cut(caja(-30, 30, y0+2, y0+5, zc-40, zc+40))
    copia = caja(-30, 30, y0+3, y0+3.4, zc-40, zc+40)
    pernos = None
    for sx in (-1, 1):
        p = cil_y(sx*BANDEJA["registro_x"], zc, 1.4, y0+3, y0+6.5)
        pernos = p if pernos is None else pernos.union(p)
    violeta = None                                                          # la propuesta ya transferida
    for k in range(30):
        x = -27 + 54*k/29
        p = cil_y(x, zc + 8 + 3*sin(x/6), .8, y0+3.4, y0+3.55)
        violeta = p if violeta is None else violeta.union(p)
    return caja_b, cera, copia, pernos, violeta


def componentes():
    """Volúmenes de control de lo que se compra. Todo A MEDIR antes de modelar la revisión de taller."""
    return {
        "mecanismo": caja(-42, 42, -95.4, -80, 2.6, 28),                   # mecanismo térmico de 80 mm y su placa
        "rollo": cil_x(-76, 48, 15, -41, 41),                                # papel de 80 mm, rollo de Ø 30
        "pi": caja(-33, 32, -79, -74.2, 2.6, 31),                           # Raspberry Pi Zero 2 W
        "sensores": caja(36, 46, -79, -74.2, 2.6, 18),                      # BNO055 y BME280
        "celda_1": cil_x(-110, 6, 9.3, -38, 27),                             # 2 × 18650 en serie (7,4 V)
        "celda_2": cil_x(-110, 30, 9.3, -38, 27),
        "carga": caja(34, 62, -118, -102, 8, 48),                            # cargador 2S, reductor a 5 V e INA219
        "gnss": caja(-7, 17, 46, 50.5, 27, 53),
        "mlx90640": caja(OJO["x"]-6, OJO["x"]+6, OJO["y"]-6, OJO["y"]+6, 0, 9),
    }


def piezas():
    pomo, boton = pomos()
    resp, herrajes = respaldo()
    base, brazo = soporte()
    papel, puntos = tira()
    estilete, grapas = punta()
    b_caja, b_cera, b_copia, b_pernos, b_violeta = bandeja()
    return [
        ("nucleo", nucleo(), "negro"), ("frente", frente(), "blanco"),
        ("corredera", corredera(SHIFT[0]), "negro"), ("lamina", lamina(SHIFT[0]), "laton"),
        ("ojo", ojo_termico(), "oscuro"), ("pomos", pomo, "aluminio"), ("boton", boton, "aluminio"),
        ("modulo", modulo(), "aluminio"), ("dientes", dientes(), "oscuro"),
        ("respaldo", resp, "negro"), ("herrajes", herrajes, "aluminio"),
        ("base", base, "gris"), ("brazo", brazo, "gris"),
        ("tira", papel, "cera"), ("tira_puntos", puntos, "violeta"),
        ("punta", estilete, "aluminio"), ("grapas", grapas, "aluminio"),
        ("tapa", tapa_en_la_mesa(), "negro"),
        ("bandeja", b_caja, "aluminio"), ("bandeja_cera", b_cera, "oscuro"), ("bandeja_copia", b_copia, "claro"),
        ("bandeja_pernos", b_pernos, "aluminio"), ("bandeja_violeta", b_violeta, "violeta"),
    ]


VISTAS = [
    ("P5", (.36, -.80, .48), None),
    ("P5-cerca", (.42, -.84, .34), {"bandeja", "bandeja_cera", "bandeja_copia", "bandeja_pernos", "bandeja_violeta", "tapa"}),
    ("P5-atras", (-.50, .70, .50), None),
    ("P5-interior", (.40, -.78, .52), {"frente", "nucleo", "modulo", "respaldo", "base", "corredera", "lamina",
                                        "tira", "tira_puntos", "bandeja", "bandeja_cera", "bandeja_copia",
                                        "bandeja_pernos", "bandeja_violeta", "tapa", "herrajes", "dientes"}),
]


def exportar(salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    todas = piezas()
    indice = []
    for nombre, direccion, ocultar in VISTAS:
        lista = []
        partes = [(n, w, m) for n, w, m in todas if not (ocultar and n in ocultar)]
        if ocultar and "nucleo" in ocultar:
            partes += [(n, w, {"pi": "pcb", "sensores": "pcb", "gnss": "pcb", "mlx90640": "pcb", "rollo": "cera",
                               "carga": "modulo"}.get(n, "celda" if n.startswith("celda") else "oscuro"))
                       for n, w in componentes().items()]
        for n, w, m in partes:
            assert w.val().isValid(), n
            archivo = f"{nombre}_{n}.stl"
            cq.exporters.export(w, str(salida/archivo), tolerance=.06, angularTolerance=.15)
            lista.append({"archivo": archivo, "material": m})
        indice.append({"letra": nombre, "nombre": nombre, "direccion": direccion, "piezas": lista})
    bb = caja_de([(n, w, m) for n, w, m in todas if not n.startswith(("bandeja", "tapa"))])
    print("cámara (sin bandeja ni tapa):", round(bb.xlen), "×", round(bb.ylen), "×", round(bb.zlen), "mm")
    (salida/"indice.json").write_text(json.dumps(indice, indent=1))


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else "_stl")
