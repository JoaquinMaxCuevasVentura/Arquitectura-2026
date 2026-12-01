"""Cuaderno A4 de Tríptico 135. Los cortes salen del B-Rep y la carta usa sus cotas."""

from math import atan2, cos, degrees, radians, sin
from pathlib import Path
import sys

import cadquery as cq
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

import camara as t
from verificar import tangencia

TINTA = "#202C2D"
SEC = "#516463"
ACENTO = "#98551F"
MARCO = "#CBD3CD"
FONDO = "#FAF9F5"
RAIZ = Path(__file__).resolve().parent


def txt(c, x, y, cadena, tam=10, fuente="Deja", color=TINTA):
    c.setFillColor(HexColor(color))
    c.setFont(fuente, tam)
    c.drawString(x * mm, y * mm, cadena)


def linea(c, x, y, X, Y, color=MARCO, peso=0.25):
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(peso * mm)
    c.line(x * mm, y * mm, X * mm, Y * mm)


def bloque(c, x, y, lineas, tam=9.5, paso=6):
    for i, s in enumerate(lineas):
        txt(c, x, y - i * paso, s, tam)


def pagina(c, n, titulo, bajada):
    c.setFillColor(HexColor(FONDO))
    c.rect(0, 0, 297 * mm, 210 * mm, stroke=0, fill=1)
    txt(c, 12, 195, titulo, 22, "DejaB")
    txt(c, 12, 184, bajada, 10, color=SEC)
    linea(c, 12, 178, 285, 178)
    linea(c, 12, 16, 285, 16)
    txt(c, 12, 9, "TRÍPTICO 135   /   T1       Diseño nominal en milímetros", 8, color=SEC)
    txt(c, 270, 9, f"{n} / 4", 8, color=SEC)


def polilinea(c, coords, color, peso=0.3, cerrada=False):
    p = c.beginPath()
    for i, (x, y) in enumerate(coords):
        (p.moveTo if i == 0 else p.lineTo)(x * mm, y * mm)
    if cerrada:
        p.close()
    c.setStrokeColor(HexColor(color))
    c.setLineWidth(peso * mm)
    c.drawPath(p)


def corte(c, partes):
    def papel(x, z):
        return 148 + x * 0.97, 72 + z * 0.97

    for s, color in partes:
        w = cq.Workplane("XZ").newObject([s.val()]).section(0).wires().vals()
        for wire in w:
            puntos = wire.sample(0.035)[0]
            if len(puntos) >= 2:
                polilinea(c, [papel(p.x, p.z) for p in puntos], color, 0.25, True)
    x, z = t.MEDIDOR
    c.saveState()
    c.setDash(2, 2)
    c.setLineWidth(0.25 * mm)
    c.setStrokeColor(HexColor(SEC))
    for (cx, cz), r in [(t.MEDIDOR, t.RADIO_PASO), (t.RECEPTOR, 10)]:
        xx, zz = papel(cx, cz)
        c.circle(xx * mm, zz * mm, r * 0.97 * mm, stroke=1, fill=0)
    c.restoreState()
    a, b, _ = tangencia(10)
    fin = degrees(atan2(a[1] - z, a[0] - x))
    arco = [
        (
            x + t.RADIO_PASO * cos(radians(90 + (fin - 90) * i / 40)),
            z + t.RADIO_PASO * sin(radians(90 + (fin - 90) * i / 40)),
        )
        for i in range(41)
    ]
    recorrido = [(-102.3, 70.8), (-73, t.F), (x, t.F), *arco, b]
    polilinea(c, [papel(*q) for q in recorrido], ACENTO, 0.65)
    for signo in (-1, 1):
        polilinea(c, [papel(0, 0), papel(signo * t.ANCHO / 2, t.F)], "#75969B", 0.27)
    for x, z, texto in [
        (-126, 83, "cartucho"),
        (-19, 83, "plano de emulsión"),
        (72, 83, "medición"),
        (109, -3, "receptor"),
    ]:
        txt(c, *papel(x, z), texto, 8, color=SEC)
    xx, zz = papel(-60, 0)
    _, ZZ = papel(-60, t.F)
    linea(c, xx, zz, xx, ZZ, SEC)
    for v in (zz, ZZ):
        linea(c, xx - 1.5, v, xx + 1.5, v, SEC)
    txt(c, xx + 2, zz + 27, "72", 9, color=SEC)


def carta(c):
    """Positivo esquemático a 1:1. Los bordes perforados muestran el soporte."""
    ox, oy = 18, 47
    ancho = t.ANCHO
    h = t.CENTROS[-1] * 2 + t.ALTO

    def dibujo():
        c.setFillColor(HexColor("#B6C4BB"))
        c.rect(ox * mm, oy * mm, ancho * mm, h * mm, stroke=0, fill=1)
        relieve = [
            (0, 48),
            (19, 66),
            (32, 61),
            (57, 92),
            (64, 83),
            (73, 89),
            (90, 72),
            (104, 75),
            (133, 53),
            (133, 0),
            (0, 0),
        ]
        path = c.beginPath()
        for i, (x, y) in enumerate(relieve):
            (path.moveTo if i == 0 else path.lineTo)((ox + x) * mm, (oy + y) * mm)
        path.close()
        c.setFillColor(HexColor("#607675"))
        c.drawPath(path, fill=1, stroke=0)
        for x, y, w, hh in [(8, 0, 25, 40), (37, 0, 19, 62), (59, 0, 49, 81), (111, 0, 15, 34)]:
            c.setFillColor(HexColor("#384748"))
            c.rect((ox + x) * mm, (oy + y) * mm, w * mm, hh * mm, fill=1, stroke=0)
            for col in range(3, int(w) - 1, 6):
                for fila in range(6, int(hh) - 2, 8):
                    c.setFillColor(HexColor("#A5ADA0"))
                    c.rect(
                        (ox + x + col) * mm, (oy + y + fila) * mm, 2.2 * mm, 3.6 * mm, fill=1, stroke=0
                    )
        linea(c, ox, oy + 9, ox + 133, oy + 101, "#E6C38D", 0.8)

    for num, y in enumerate(reversed(t.CENTROS), 1):
        base = oy + h / 2 + y - t.ALTO / 2
        c.saveState()
        clip = c.beginPath()
        clip.rect(ox * mm, base * mm, ancho * mm, t.ALTO * mm)
        c.clipPath(clip, stroke=0)
        dibujo()
        c.setFillColor(HexColor(FONDO))
        for lado in (-1, 1):
            yy = base + t.ALTO / 2 + lado * 14.95
            for j in range(29):
                x = ox + (j + 0.5) * t.PASO
                c.roundRect(
                    (x - 0.99) * mm, (yy - 1.4) * mm, 1.98 * mm, 2.8 * mm, 0.32 * mm, stroke=0, fill=1
                )
        c.restoreState()
        txt(c, ox + ancho + 3, base + t.ALTO / 2 - 1, str(num), 9, color=ACENTO)
    for x in (ox, ox + ancho):
        linea(c, x, oy - 5, x, oy - 8, SEC)
    linea(c, ox, oy - 6.5, ox + ancho, oy - 6.5, SEC)
    txt(c, ox + ancho / 2 - 5, oy - 12, "133 mm", 8, color=SEC)


def generar(destino):
    rl_config.useA85 = False
    for n, archivo in (("Deja", "DejaVuSans.ttf"), ("DejaB", "DejaVuSans-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(n, "/usr/share/fonts/truetype/dejavu/" + archivo))
    c = Canvas(str(destino), pagesize=landscape(A4), invariant=1)
    c.setTitle("Tríptico 135 · Cámara estenopeica de tres rollos")
    c.setAuthor("Proyecto Tríptico 135")
    pagina(
        c,
        1,
        "Tríptico 135",
        "Cámara estenopeica de tres rollos para registrar una escena en tres negativos simultáneos.",
    )
    c.drawImage(str(RAIZ / "vistas/camara.jpg"), 12 * mm, 54 * mm, 177 * mm, 110.625 * mm)
    txt(c, 12, 48, "Simulación CAD   ·   obturador abierto", 8, color=SEC)
    txt(c, 197, 157, "Un solo disparo", 14, "DejaB")
    bloque(
        c,
        197,
        147,
        [
            "La placa clara guía el obturador.",
            "La lengüeta de latón se desplaza",
            "17 mm entre dos posiciones.",
            "Las tres marcas señalan el centro",
            "de cada banda de película.",
        ],
    )
    txt(c, 197, 103, "Una vuelta por toma", 14, "DejaB")
    bloque(
        c,
        197,
        93,
        [
            "El mando mueve las tres tiras y cae en",
            "un retén cada 142,5 mm. Un engranaje",
            "de 39:10 recoge; un embrague por bobina",
            "absorbe el exceso de tiro.",
        ],
    )
    txt(c, 12, 31, "133 × 106 mm", 17, "DejaB")
    txt(
        c,
        72,
        31,
        "Tres ventanas de 133 × 34 mm · Dos juntas de 2 mm · Un estenopo de 0,37 mm",
        10,
        color=SEC,
    )
    c.showPage()
    pagina(
        c,
        2,
        "Cargar el respaldo",
        "Vista desde la puerta  ·  los tres cartuchos quedan a la izquierda y los mandos de rebobinado encima.",
    )
    c.drawImage(str(RAIZ / "vistas/transporte.jpg"), 12 * mm, 50 * mm, 174 * mm, 108.75 * mm)
    txt(
        c,
        12,
        43,
        "Simulación CAD con tres tiras. Se representa el tramo plano de cada película.",
        8,
        color=SEC,
    )
    for yy, titulo, frases in [
        (
            155,
            "1   Asentar",
            [
                "Con luz tenue, bajar el respaldo sobre",
                "su bisagra y apoyar los tres chasis con",
                "el carrete hacia arriba y la emulsión al frente.",
            ],
        ),
        (
            115,
            "2   Engranar",
            [
                "Tender cada tira sobre su ventana.",
                "Engranar el mismo borde en las tres",
                "coronas y fijar la cola en su bobina.",
            ],
        ),
        (
            75,
            "3   Comprobar",
            [
                "Quitar la holgura y cerrar con los dos pomos.",
                "Cada presor flota sobre dos flejes.",
                "Avanzar dos vueltas: las colas veladas pasan.",
            ],
        ),
    ]:
        txt(c, 193, yy, titulo, 13, "DejaB")
        bloque(c, 193, yy - 10, frases, 9, 5.5)
    txt(
        c,
        12,
        27,
        "Al terminar, tirar del mando de avance y rebobinar cada tira con su mando de la izquierda. Se abre a la luz.",
        9,
        color=SEC,
    )
    c.showPage()
    pagina(
        c,
        3,
        "El recorrido de la película",
        "Sección central del modelo  ·  vista en X–Z  ·  recorrido nominal del rollo medio en ocre.",
    )
    p = t.piezas()
    corte(
        c,
        [
            (p[n][0], TINTA if n.startswith(("cuerpo", "respaldo")) else SEC)
            for n in (
                "cuerpo_izquierdo",
                "cuerpo_central",
                "cuerpo_derecho",
                "respaldo",
                "frente",
                "portalamina",
                "cartucho_2",
                "corona_2",
                "eje_receptor",
                "bobina_2",
                "presor_2",
            )
        ],
    )
    txt(c, 13, 48, "Alimentar", 12, "DejaB")
    bloque(
        c,
        13,
        39,
        [
            "El cartucho central queda retrasado en X.",
            "Los tres ejes caben sin abrir una junta",
            "mayor entre imágenes.",
        ],
        8.5,
        5,
    )
    txt(c, 108, 48, "Medir", 12, "DejaB")
    bloque(
        c,
        108,
        39,
        [
            "Un eje con tres pernos arrastra tres coronas.",
            "Cada vuelta cuenta 30 perforaciones.",
            "Al tirar del mando, las coronas quedan libres.",
        ],
        8.5,
        5,
    )
    txt(c, 204, 48, "Recoger", 12, "DejaB")
    bloque(
        c,
        204,
        39,
        [
            "Dos engranajes de módulo 1,6 (39 y 10)",
            "multiplican el giro por 3,9 e invierten el",
            "sentido. La curva supone una bobina de r 10.",
        ],
        8.5,
        5,
    )
    c.showPage()
    pagina(
        c,
        4,
        "Cómo leer las tres tiras",
        "Simulación de una carta de registro  ·  positivo orientado  ·  imprimir al 100 % para comprobar la escala.",
    )
    carta(c)
    txt(c, 169, 152, "Reconocer el orden", 13, "DejaB")
    bloque(
        c,
        169,
        141,
        [
            "La franja inferior de la cámara recibe el cielo.",
            "Las muescas del margen identifican las tiras.",
            "Al digitalizarlas, conservar la perforación,",
            "la misma escala y los 2 mm entre bandas.",
        ],
    )
    txt(c, 169, 105, "Primera toma", 13, "DejaB")
    bloque(
        c,
        169,
        94,
        [
            "Usar tres rollos de la misma emulsión.",
            "Una diagonal y una fachada cruzan ambas",
            "juntas. Si la diagonal se quiebra, medir",
            "el desfase de avance o el giro del escaneo.",
        ],
    )
    txt(c, 169, 58, "Exposición de partida", 13, "DejaB")
    bloque(
        c,
        169,
        47,
        [
            "Una lectura de 1/125 s a f/16 equivale",
            "a 1,18 s a f/195. Aplicar la reciprocidad",
            "de la película elegida antes de exponer.",
        ],
        9.5,
    )
    c.showPage()
    c.save()


if __name__ == "__main__":
    generar(Path(sys.argv[1]))
