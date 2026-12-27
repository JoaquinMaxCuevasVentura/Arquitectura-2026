"""Láminas de secciones nominales de P5-C en mm, extraídas de los sólidos de compacta.py."""

import sys
from pathlib import Path

import cadquery as cq
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen.canvas import Canvas

import compacta as k

TINTA = "#25292D"
AZUL = "#256576"
GRIS = "#707478"


def texto(c, x, y, cadena, pt=9, color=TINTA):
    c.setFillColor(HexColor(color))
    c.setFont("Helvetica", pt)
    c.drawString(x * mm, y * mm, cadena)


def linea(c, x, y, X, Y, color=GRIS):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(0.28 * mm)
    c.line(x * mm, y * mm, X * mm, Y * mm)


def cota(c, x, y, X, Y, valor):
    vertical = x == X
    dx, dy = (1.5, 0) if vertical else (0, 1.5)
    linea(c, x, y, X, Y, AZUL)
    for a, b in ((x, y), (X, Y)):
        linea(c, a - dx, b - dy, a + dx, b + dy, AZUL)
    texto(c, (x + X) / 2 + (2 if vertical else -4), (y + Y) / 2 + 1.3, valor, 8, AZUL)


def seccion(c, elementos, plano, distancia, ox, oy, factor=1):
    for forma, color in elementos:
        corte = cq.Workplane(plano).newObject([forma.val()]).section(distancia)
        for anillo in corte.wires().vals():
            # OCCT calcula el contorno; sólo se discretizan curvas al dibujar el PDF.
            puntos = anillo.sample(0.025)[0]
            if len(puntos) < 2:
                continue
            ruta = c.beginPath()
            for i, p in enumerate(puntos):
                x, y = (p.z, p.y) if plano == "YZ" else (p.x, p.y)
                (ruta.lineTo if i else ruta.moveTo)((ox + factor * x) * mm, (oy + factor * y) * mm)
            ruta.close()
            c.setStrokeColor(HexColor(color))
            c.setLineWidth(0.22 * mm)
            c.drawPath(ruta)


def generar(ruta):
    rl_config.useA85 = False  # Los streams PDF se guardan con compresión binaria.
    c = Canvas(str(ruta), pagesize=landscape(A4), invariant=1)
    c.setTitle("Jayri P5-C | Secciones y registro")

    def pagina(n, titulo):
        texto(c, 12, 194, titulo, 19)
        texto(
            c,
            12,
            183,
            "Sección de diseño nominal  ·  milímetros  ·  imprimir al 100 % sin ajuste",
            10,
            GRIS,
        )
        linea(c, 12, 177, 285, 177)
        texto(c, 12, 9, f"Jayri   /   P5-C     ·     Estudio de prototipo     ·     {n} de 3", 9, GRIS)
        cota(c, 229, 12, 279, 12, "50 mm")

    f = k.fijas()
    m = k.moviles(0, cerrada=True)
    comp = k.componentes()
    pagina(1, "Cuerpo térmico   /   Corte longitudinal")
    formas = [(f[a], TINTA) for a in ("nucleo", "frente", "base", "registro_base")]
    formas += [(m[a], TINTA) for a in ("puerta", "carro", "tapa")]
    formas += [(comp[a], AZUL) for a in ("cabezal", "controlador", "celda1", "celda2", "pi", "rollo")]
    seccion(c, formas, "YZ", 0, 44, 122, 0.9)
    cota(c, 44, 171, 44 + 55 * 0.9, 171, "55")
    texto(c, 13, 18, "X = 0   ·   dibujo a 9:10   ·   equipos en azul", 8, GRIS)
    for j, s in enumerate(
        [
            "El estenopo fija Z = 0. La cara de emulsión apoya en Z = 55.",
            "El bolsillo recibe hoja de 64 × 84 y deja 60 × 80 para la imagen.",
            "La puerta abre hacia atrás; recorrido ensayado de 0° a 90°.",
            "Bajo el núcleo, el rollo se dispone detrás de las dos celdas.",
            "Mecanismo térmico de catálogo: 92,4 × 33 × 15,5.",
            "Envolvente con punta y tapa puesta: 113,5 × 168 × 86.",
            "Cuerpo para calco, sin imprenta: 113,5 × 155 × 83.",
        ]
    ):
        texto(c, 126, 150 - 10 * j, s, 9)
    c.showPage()
    pagina(2, "Movimiento   /   Husillo y carga trasera")
    partes = [
        (f["nucleo"], TINTA),
        (f["frente"], TINTA),
        (f["husillo"], AZUL),
        (m["carro"], TINTA),
        (m["tuerca"], AZUL),
        (m["puerta"], GRIS),
    ]
    seccion(c, partes, "YZ", 35, 25, 98, 1)
    texto(c, 14, 24, "X = 35   ·   1:1   ·   metal en azul", 8, GRIS)
    seccion(c, [(f["nucleo"], TINTA)], "XY", 54, 158, 99, 1)
    cota(c, 128, 47, 188, 47, "60")
    cota(c, 118, 59, 118, 139, "80")
    texto(c, 123, 24, "Ventana en Z = 54   ·   1:1", 8, GRIS)
    for j, s in enumerate(
        [
            "Eje X = 35, Z = 17.",
            "Husillo M4 × 0,7.",
            "Taladro de guía Ø4,70.",
            "Tuerca entre caras 7.",
            "Alojamiento entre caras 7,60.",
            "Topes en Y = 0 y +10.",
            "Eje de puerta Ø2,00.",
            "Taladros de bisagra Ø2,70.",
            "Ajustar el presor con espuma.",
            "Caja UNC sólo para 1/4-20.",
        ]
    ):
        texto(c, 207, 152 - 9 * j, s, 9)
    c.showPage()
    pagina(3, "Mesa de calco   /   Registro óptico a tamaño natural")
    mesa = k.mesa_lucida()
    seccion(
        c,
        [
            (mesa[n], AZUL if n == "vidrio" else TINTA)
            for n in ("cuna", "portacopia", "pantalla", "soporte_mesa", "vidrio")
        ],
        "YZ",
        0,
        28,
        44,
        1,
    )
    cota(c, 28 + 15, 35, 28 + 95, 35, "80")
    texto(c, 14, 22, "X = 0   ·   1:1   ·   vidrio en azul", 8, GRIS)
    for j, s in enumerate(
        [
            "Vidrio 96 × 146 × 1,5 con cantos pulidos.",
            "La cara reflectante sigue el plano Y = Z, a 45°.",
            "Pantalla en Z = 0. Superficie de trabajo en Y = 0.",
            "La reflexión lleva la luz (X, Y, 0) al punto (X, 0, Y).",
            "Centro de la placa en X = 0, Z = 55.",
            "Dos espigas Ø2,8 con centros separados 66.",
            "Portacopia de 80 × 92 con agujeros Ø3,5.",
            "Ajustar el calce a la altura real de la capa opaca.",
            "Comprobar regla de 50 y las cuatro esquinas.",
            "Objetivo de registro en las esquinas: error hasta 0,5.",
        ]
    ):
        texto(c, 155, 156 - 9 * j, s, 9)
    c.showPage()
    c.save()


if __name__ == "__main__":
    generar(Path(sys.argv[1]))
