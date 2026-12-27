"""Borradores de alternativas formales para Jayri: seis direcciones, cada una con su
versión de papel (estenopo y plancha) y su hermana digital (Raspberry Pi, sin estenopo).

Son volumetrías, no piezas de taller. Todas respetan el núcleo de la versión de papel:
cámara oscura de 69 × 90, papel de 64 × 84 a 55 mm del estenopo, 10 mm de shift y carga
por detrás. Las digitales reservan lugar para la cámara HQ (38 × 38), una Pi Zero 2 W
(65 × 30) y una celda 18650.

Ejes como en el CAD: X horizontal, Y arriba, Z desde el frente hacia atrás (mm).
Uso:  python alternativas.py SALIDA/      (escribe STL y un manifiesto por alternativa)
"""
import json
import sys
from math import radians, sin, cos, tan, sqrt
from pathlib import Path

import cadquery as cq


# ---------------------------------------------------------------- primitivas
def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def redondeada(x0, x1, y0, y1, z0, z1, r):
    return caja(x0, x1, y0, y1, z0, z1).edges("|Z").fillet(r)


def cil(x, y, r, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1-z0)


def cil_y(x, z, r, y0, y1):
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(r, y1-y0, cq.Vector(x, y0, z), cq.Vector(0, 1, 0))])


def cono(x, y, r_frente, r_fondo, z_frente, z_fondo):
    return cq.Workplane("XY").newObject([cq.Solid.makeCone(r_frente, r_fondo, z_fondo-z_frente,
                                         cq.Vector(x, y, z_frente), cq.Vector(0, 0, 1))])


def estadio(x, y, largo, diametro, z0, z1, angulo=0):
    return (cq.Workplane("XY").workplane(offset=z0).center(x, y)
            .slot2D(largo, diametro, angulo).extrude(z1-z0))


def poligono(puntos, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).polyline(puntos).close().extrude(z1-z0)


def aletas(x0, x1, y0, y1, z0, z1, n, ancho):
    paso = (x1-x0-ancho)/(n-1)
    pieza = None
    for i in range(n):
        x = x0 + ancho/2 + i*paso
        a = redondeada(x-ancho/2, x+ancho/2, y0, y1, z0, z1, ancho/2-.05)
        pieza = a if pieza is None else pieza.union(a)
    return pieza


def moleteado(pieza, x, y, r, z0, z1, n=24, ancho=1.0, hondo=.6):
    for i in range(n):
        surco = (cq.Workplane("XY").newObject([cq.Solid.makeBox(2*hondo, ancho, z1-z0+2,
                 cq.Vector(r-hondo, -ancho/2, z0-1))]).rotate((0, 0, 0), (0, 0, 1), i*360/n)
                 .translate((x, y, 0)))
        pieza = pieza.cut(surco)
    return pieza


def pomo_y(x, z, r, y0, y1, n=20):
    """Pomo moleteado de eje vertical."""
    p = cil_y(x, z, r, y0, y1)
    for i in range(n):
        a = radians(i*360/n)
        p = p.cut(cil_y(x+r*cos(a), z+r*sin(a), .7, y0-1, y1+1))
    return p


def hexagono_y(x, z, ancho, y0, y1):
    return (cq.Workplane("XZ").workplane(offset=-y1).center(x, z).polygon(6, ancho/(sqrt(3)/2))
            .extrude(y1-y0))


def bocina(x, y, r_ext, r_boca, z_boca, z_base, r_garganta=2.0):
    cuerpo = cil(x, y, r_ext, z_boca, z_base)
    return cuerpo.cut(cono(x, y, r_boca, r_garganta, z_boca, z_base+.01))


def respaldo(x0, x1, y0, y1, z0, r=3, estrias=True):
    p = redondeada(x0, x1, y0, y1, z0, z0+3, r)
    if estrias:
        x = x0 + 6
        while x <= x1 - 6:
            p = p.union(caja(x-1, x+1, y0+10, y1-20, z0+2.99, z0+4.2))
            x += 5
    return p


def soporte_k(x_cuerpo, y0, y1, z0, z1, brazo=(8, 50), ranura=3.0, espesor=6.0, quiebre=0.68, angulo=40):
    """Placa doblada de la referencia 3, al costado derecho de un cuerpo que termina en x_cuerpo."""
    x_in, x_out = x_cuerpo + ranura, x_cuerpo + ranura + espesor
    yq = y0 + (y1-y0)*quiebre
    dx = (y1-yq)*tan(radians(angulo))
    base = caja(x_cuerpo-(x_cuerpo-(-40)), x_out, y0-8, y0, z0, z1)
    perfil = [(x_in, y0-8), (x_out, y0-8), (x_out, yq), (x_out+dx, y1), (x_in+dx, y1), (x_in, yq)]
    return base, poligono(perfil, *brazo)


# ---------------------------------------------------------------- alternativas
def a_bloque(digital):
    """A · Bloque y soporte: la línea de P3/P4 (refs. 1-4 repartidas)."""
    if not digital:
        partes = [
            ("nucleo", redondeada(-40, 46, -52, 52, 0, 58, 3), "negro"),
            ("frente", redondeada(-42, 48, -52, 52, -5, 0, 6)
                .cut(estadio(0, 5, 10+36, 36, -6, 1, 90))
                .cut(estadio(24, -19, 49, 39, -6, -4.2)), "claro"),
            ("bocina", bocina(0, 0, 16.5, 15, -12, -2.9), "negro"),
            ("plancha", estadio(24, -19, 47, 37, -14.6, -12.6), "oscuro"),
            ("poste", cil(24, 5, 3.5, -12.6, -5), "negro"),
            ("respaldo", respaldo(-40, 46, -52, 52, 58), "negro"),
        ]
        base, brazo = soporte_k(46, -52, 52, -2, 61)
        partes += [("soporte_base", base, "gris"), ("soporte_brazo", brazo, "gris")]
        partes += [(f"pomo_q{i}", hexagono_y(x, 64, 11, 52, 58), "negro") for i, x in enumerate((-32.5, 32.5))]
        return partes
    m = 28
    partes = [
        ("nucleo", redondeada(-58, 52, -32, 32, 0, 40, 3), "negro"),
        ("frente", redondeada(0, 54, -32, 32, -4, 0, 6).cut(cil(m, 0, 23, -5, 1)), "claro"),
        ("aletas", aletas(-54, -6, -26, 26, -5, 0, 9, 2.4), "negro"),
        ("montura", moleteado(cil(m, 0, 22.5, -12, -4).cut(cil(m, 0, 16, -13, -3)), m, 0, 22.5, -12, -4), "negro"),
        ("tapa", cil(m, 0, 15.8, -14, -10), "oscuro"),
        ("disparador", pomo_y(-30, 18, 6, 32, 40), "negro"),
        ("respaldo", respaldo(-58, 52, -32, 32, 40, estrias=False), "negro"),
    ]
    base, brazo = soporte_k(52, -32, 32, -2, 43, brazo=(6, 34))
    return partes + [("soporte_base", base.intersect(caja(-58, 70, -40, -32, -2, 43)), "gris"),
                     ("soporte_brazo", brazo, "gris")]


def a_losa(digital):
    """B · Losa: un solo volumen claro de aristas blandas con un bloque escalonado (ref. 1)."""
    if not digital:
        losa = redondeada(-46, 64, -56, 56, -6, 61, 14)
        losa = losa.cut(cil(0, 5, 21, -7, 1))
        bloque = redondeada(24, 64, -56, 56, -16, -6, 12)
        bloque = bloque.cut(cil_y(44, -30, 16, -60, 60))                         # rehundido vertical
        bloque = bloque.cut(cil(44, 14, 19.5, -17, -10))                         # nicho de la plancha
        return [
            ("losa", losa, "claro"),
            ("bloque", bloque, "claro"),
            ("anillo", cil(0, 5, 21, -10, -6).cut(cil(0, 5, 17, -11, -5)), "claro"),
            ("bocina", bocina(0, 0, 16.5, 15, -12, -2.9), "negro"),
            ("plancha", cil(44, 14, 18, -14, -12), "oscuro"),
        ]
    losa = redondeada(-26, 26, -64, 64, 0, 34, 12)
    bloque = redondeada(-26, 26, -64, -4, -12, 0, 12).cut(cil_y(0, -26, 16, -70, 0))
    return [
        ("losa", losa, "claro"),
        ("bloque", bloque, "claro"),
        ("anillo", cil(0, 38, 26, -10, 0).cut(cil(0, 38, 16, -11, 1)), "claro"),
        ("tapa", cil(0, 38, 15.8, -12, -8), "oscuro"),
        ("disparador", cil(0, -32, 7, -14, -8), "negro"),
    ]


def a_cine(digital):
    """C · Caja de cine: caja negra en dos zonas, aletas y montura, Allen visibles y pomo (ref. 2)."""
    if not digital:
        tornillos = [cil(x, y, 2.8, -6.5, -4) for x in (-18, 42) for y in (-50, 50)]
        partes = [
            ("nucleo", redondeada(-80, 46, -56, 56, 0, 62, 2.5), "negro"),
            ("placa", redondeada(-22, 46, -56, 56, -4, 0, 2.5).cut(cil(0, 5, 21, -5, 1)), "negro"),
            ("aletas", aletas(-76, -26, -50, 50, -6, 0, 10, 2.6), "negro"),
            ("bocina", bocina(0, 0, 16.5, 15, -12, -2.9), "negro"),
            ("rieles", caja(-78, 30, 25, 28, -9, -4).union(caja(-78, 30, -28, -25, -9, -4)), "gris"),
            ("plancha", caja(-72, -30, -25, 25, -9.5, -7.5), "oscuro"),
            ("pomo_shift", pomo_y(0, 30, 8, 56, 66), "negro"),
            ("respaldo", respaldo(-80, 46, -56, 56, 62), "negro"),
        ]
        return partes + [(f"allen{i}", t, "claro") for i, t in enumerate(tornillos)]
    m = 30
    tornillos = [cil(x, y, 2.4, -5.5, -3.5) for x in (2, 56) for y in (-28, 28)]
    partes = [
        ("nucleo", redondeada(-60, 60, -33, 33, 0, 44, 2.5), "negro"),
        ("placa", redondeada(0, 60, -33, 33, -3.5, 0, 2.5).cut(cil(m, 0, 23, -5, 1)), "negro"),
        ("aletas", aletas(-56, -6, -28, 28, -6, 0, 9, 2.6), "negro"),
        ("montura", moleteado(cil(m, 0, 22.5, -11, -3.5).cut(cil(m, 0, 16, -12, -3)), m, 0, 22.5, -11, -3.5), "negro"),
        ("tapa", cil(m, 0, 15.8, -13, -9), "oscuro"),
        ("pomo", pomo_y(-30, 22, 7, 33, 42), "negro"),
    ]
    return partes + [(f"allen{i}", t, "claro") for i, t in enumerate(tornillos)]


def a_bocina(digital):
    """D · Bocina: la concavidad manda; cuerpo mínimo y pomos hexagonales (ref. 4)."""
    if not digital:
        visera = caja(-36, 36, 0, 4, -2, 44).rotate((0, 0, 0), (1, 0, 0), -100).translate((0, 37, -38))
        return [
            ("nucleo", redondeada(-40, 46, -52, 52, 0, 58, 4), "claro"),
            ("bocina", cono(0, 0, 36, 14, -36, -1).cut(cono(0, 0, 34, 2, -36.01, 0)), "claro"),
            ("interior", cono(0, 0, 33.8, 2.2, -35.9, -.1).cut(cono(0, 0, 33.3, 1.8, -36.2, .2)), "negro"),
            ("visera", visera, "oscuro"),
            ("pomo_q0", hexagono_y(-28, 12, 14, 52, 64), "claro"),
            ("pomo_q1", hexagono_y(34, 12, 14, 52, 64), "claro"),
            ("respaldo", respaldo(-40, 46, -52, 52, 58, r=4, estrias=False), "negro"),
        ]
    return [
        ("nucleo", redondeada(-36, 36, -30, 30, 0, 38, 4), "claro"),
        ("bocina", cono(0, 0, 26, 12, -26, -1).cut(cono(0, 0, 24, 5, -26.01, 0)), "claro"),
        ("interior", cono(0, 0, 23.8, 5.2, -25.9, -.1).cut(cono(0, 0, 23.3, 4.8, -26.2, .2)), "negro"),
        ("pomo_q0", hexagono_y(-24, 12, 12, 30, 40), "claro"),
        ("pomo_q1", hexagono_y(24, 12, 12, 30, 40), "claro"),
        ("disparador", cil_y(0, 26, 4, 30, 34), "negro"),
    ]


def a_fase(digital):
    """E · Fase: el frente es una luna llena; la plancha, una luna nueva que la eclipsa."""
    if not digital:
        disco = cil(0, 0, 54, -8, 0).cut(cil(0, 0, 17.5, -9, 1))
        surco = cil(0, 0, 37, -8.6, -7.4).cut(cil(0, 0, 35, -9, -7))
        a = radians(-38)
        return [
            ("nucleo", redondeada(-40, 46, -52, 52, 0, 58, 3), "negro"),
            ("disco", disco.cut(surco), "claro"),
            ("bocina", bocina(0, 0, 16.5, 15, -14, -2.9), "negro"),
            ("plancha", cil(36*cos(a), 36*sin(a), 19, -10.5, -8), "oscuro"),
            ("respaldo", respaldo(-40, 46, -52, 52, 58), "negro"),
        ]
    a = radians(-35)
    return [
        ("nucleo", redondeada(-58, 52, -30, 30, 0, 38, 3), "negro"),
        ("disco", cil(14, 0, 38, -6, 0).cut(cil(14, 0, 16.5, -7, 1)), "claro"),
        ("montura", cil(14, 0, 16.3, -10, -6).cut(cil(14, 0, 12, -11, -5)), "negro"),
        ("tapa", cil(14+27*cos(a), 27*sin(a), 12, -8.5, -6), "oscuro"),
        ("disparador", pomo_y(-34, 18, 6, 30, 38), "negro"),
    ]


def a_pirca(digital):
    """F · Pirca: volumen en talud, nicho trapezoidal y dintel (arquitectura andina, idea del mojón)."""
    def trapecio(b_abajo, b_arriba, y0, y1, z0, z1, dx=0):
        return poligono([(-b_abajo/2+dx, y0), (b_abajo/2+dx, y0), (b_arriba/2+dx, y1), (-b_arriba/2+dx, y1)], z0, z1)
    if not digital:
        cuerpo = trapecio(118, 94, -56, 56, -6, 60, dx=3)
        nicho = trapecio(56, 42, -30, 44, -7, 2)
        return [
            ("plinto", trapecio(132, 124, -64, -56, -10, 64, dx=3), "gris"),
            ("cuerpo", cuerpo.cut(nicho), "claro"),
            ("dintel", trapecio(104, 100, 56, 64, -9, 63, dx=3), "gris"),
            ("bocina", bocina(0, 0, 16.5, 15, -8, 2), "negro"),
            ("plancha", trapecio(44, 40, 16, 43, -5.5, -3.5), "oscuro"),
        ]
    cuerpo = trapecio(132, 104, -28, 28, 0, 40)
    nicho = trapecio(56, 46, -22, 22, -1, 6, dx=24)
    return [
        ("plinto", trapecio(146, 138, -36, -28, -4, 44), "gris"),
        ("cuerpo", cuerpo.cut(nicho), "claro"),
        ("dintel", trapecio(110, 106, 28, 34, -3, 43), "gris"),
        ("montura", cil(24, 0, 16, -4, 6).cut(cil(24, 0, 12, -5, 7)), "negro"),
        ("tapa", cil(24, 0, 11.8, -6, -3), "oscuro"),
    ]


ALTERNATIVAS = [
    ("A", "Bloque y soporte", a_bloque),
    ("B", "Losa", a_losa),
    ("C", "Caja de cine", a_cine),
    ("D", "Bocina", a_bocina),
    ("E", "Fase", a_fase),
    ("F", "Pirca", a_pirca),
]


def caja_de(partes):
    bb = None
    for _, w, _ in partes:
        b = w.val().BoundingBox()
        bb = b if bb is None else bb.add(b)
    return bb


def exportar(salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    indice = []
    for letra, nombre, funcion in ALTERNATIVAS:
        papel, digital = funcion(False), funcion(True)
        bp, bd = caja_de(papel), caja_de(digital)
        dx = bp.xmax + 55 - bd.xmin                     # la digital, a la derecha de la de papel
        dy = bp.ymin - bd.ymin                          # las dos apoyadas en la misma mesa
        piezas = []
        for version, partes, desplazamiento in (("papel", papel, (0, 0, 0)), ("digital", digital, (dx, dy, 0))):
            for parte, w, material in partes:
                pieza = w.translate(desplazamiento)
                assert pieza.val().isValid(), (letra, version, parte)
                archivo = f"{letra}_{version}_{parte}.stl"
                cq.exporters.export(pieza, str(salida/archivo), tolerance=.08, angularTolerance=.2)
                piezas.append({"archivo": archivo, "material": material})
        indice.append({"letra": letra, "nombre": nombre, "piezas": piezas,
                       "papel_mm": [round(bp.xlen), round(bp.ylen), round(bp.zlen)],
                       "digital_mm": [round(bd.xlen), round(bd.ylen), round(bd.zlen)]})
        print(letra, nombre, "papel", indice[-1]["papel_mm"], "digital", indice[-1]["digital_mm"])
    (salida/"indice.json").write_text(json.dumps(indice, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else "_stl")
