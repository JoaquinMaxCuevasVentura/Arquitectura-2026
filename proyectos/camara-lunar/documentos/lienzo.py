"""Dibujar en una página, en milímetros: pone los dibujos de `dibujos/`, acota, señala y escribe."""
import itertools
import json
import math
from functools import lru_cache
from pathlib import Path

AQUI = Path(__file__).resolve().parent
TINTA, GRIS, VIOLETA, FILETE = "var(--tinta)", "var(--gris)", "var(--violeta)", "var(--filete)"
_RECORTES = itertools.count()                     # un nombre distinto por recorte: si se repite, el visor usa el primero
JUNTA = "#c8463a"                                 # el terciopelo que cierra la luz


@lru_cache(None)
def leer(nombre):
    return json.loads((AQUI/"dibujos"/f"{nombre}.json").read_text())


def num(x, dec=None):
    if dec is None:
        dec = 0 if abs(x-round(x)) < 1e-6 else 1 if abs(x*10-round(x*10)) < 1e-6 else 2
    return f"{x:.{dec}f}".replace(".", ",").replace("-", "−")


def punto(nombre, x, y, z):
    """Dónde cae en el dibujo un punto de la cámara (mm del CAD, sin espejar: aquí se espeja)."""
    d = leer(nombre)
    n, up, v = d["hacia"], d["arriba"], (-x, y, z)
    cruz = lambda a, b: (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
    uno = lambda a: tuple(c/math.hypot(*a) for c in a)
    n = uno(n)
    der = uno(cruz(up, n))
    arr = cruz(n, der)
    return sum(a*b for a, b in zip(v, der)), sum(a*b for a, b in zip(v, arr))


class Lienzo:
    def __init__(self, ancho, alto):
        self.w, self.h, self.o = ancho, alto, []

    def __str__(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w:g}mm" height="{self.h:g}mm" '
                f'viewBox="0 0 {self.w:g} {self.h:g}">{"".join(self.o)}</svg>')

    # --- Dibujos del CAD
    def dibujo(self, nombre, cx, cy, escala, foco=None, relleno="var(--blanco)", fino=.11, grueso=.32, ventana=None, corte=None):
        """Centra el dibujo (o el punto `foco`, en mm del dibujo) en (cx, cy). Devuelve la función mm de dibujo → página."""
        d = leer(nombre)
        x0, y0, x1, y1 = d["caja"]
        fx, fy = foco or ((x0+x1)/2, (y0+y1)/2)
        P = lambda x, y: (cx+(x-fx)*escala, cy-(y-fy)*escala)
        camino = lambda pts, z="": "M"+"L".join("%.3f,%.3f" % P(*q) for q in pts)+z
        abre, cierra = "", ""
        if ventana:
            i = f"r{next(_RECORTES)}"
            a, b, w, h = ventana
            abre, cierra = f'<clipPath id="{i}"><rect x="{a}" y="{b}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{i})">', "</g>"
        s = [f'<path d="{"".join(camino(c, "Z") for c in d["contorno"])}" fill="{relleno}" fill-rule="evenodd"/>']
        s += [f'<path d="{"".join(camino(a, "Z") for a in j)}" fill="{JUNTA}" fill-rule="evenodd"/>' for j in d.get("juntas", {}).values() if j]
        if corte:
            for pieza, caras in d.get("caras", {}).items():
                tono = corte(pieza)
                if tono:
                    s += [f'<path d="{"".join(camino(a, "Z") for a in cara)}" fill="{tono}" fill-rule="evenodd"/>' for cara in caras]
        s.append(f'<path d="{"".join(camino(a) for a in d["aristas"])}" fill="none" stroke="{TINTA}" stroke-width="{fino}" stroke-linecap="round" stroke-linejoin="round"/>')
        s.append(f'<path d="{"".join(camino(c, "Z") for c in d["contorno"])}" fill="none" stroke="{TINTA}" stroke-width="{grueso}" stroke-linejoin="round"/>')
        self.o.append(abre+"".join(s)+cierra)
        return P

    # --- Trazos
    def linea(self, *pts, color=TINTA, ancho=.15, guion=None, cerrar=False, relleno="none"):
        g = f' stroke-dasharray="{guion}"' if guion else ""
        self.o.append(f'<path d="M{"L".join("%.3f,%.3f" % p for p in pts)}{"Z" if cerrar else ""}" fill="{relleno}" stroke="{color}" stroke-width="{ancho}"{g}/>')

    def caja(self, x, y, w, h, relleno="none", color=TINTA, ancho=.15, r=0, guion=None):
        g = f' stroke-dasharray="{guion}"' if guion else ""
        self.o.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{r}" fill="{relleno}" stroke="{color}" stroke-width="{ancho}"{g}/>')

    def circulo(self, x, y, r, relleno="none", color=TINTA, ancho=.15, guion=None):
        g = f' stroke-dasharray="{guion}"' if guion else ""
        self.o.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{relleno}" stroke="{color}" stroke-width="{ancho}"{g}/>')

    def flecha(self, x0, y0, x1, y1, color=TINTA, ancho=.4, punta=2.2):
        a = math.atan2(y1-y0, x1-x0)
        self.linea((x0, y0), (x1, y1), color=color, ancho=ancho)
        self.linea(*[(x1-punta*math.cos(a+s*.45), y1-punta*math.sin(a+s*.45)) if s else (x1, y1) for s in (1, 0, -1)], color=color, ancho=ancho)

    def texto(self, x, y, s, cuerpo=2.3, ancla="start", color=TINTA, giro=0, tipo="Mono", peso=400):
        g = f' transform="rotate({giro} {x:.3f} {y:.3f})"' if giro else ""
        renglones = str(s).split("\n")
        t = "".join(f'<tspan x="{x:.3f}" dy="{0 if i == 0 else cuerpo*1.3:.3f}">{r}</tspan>' for i, r in enumerate(renglones))
        self.o.append(f'<text x="{x:.3f}" y="{y:.3f}" text-anchor="{ancla}" style="font:{peso} {cuerpo}px {tipo};fill:{color}"{g}>{t}</text>')

    def imagen(self, ruta, x, y, w, h):
        self.o.append(f'<image href="{ruta}" x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="xMidYMid slice"/>')

    # --- Cotas y llamadas
    def cota(self, p, q, desde, texto=None, vertical=False, escala=1.0, cuerpo=2.3, lado=1):
        """Cota entre dos puntos de página. `desde` es la x (vertical) o la y (horizontal) de la línea de cota."""
        medida = abs(q[1]-p[1])/escala if vertical else abs(q[0]-p[0])/escala
        s = texto if texto is not None else num(round(medida, 2))
        t = .9
        if vertical:
            for x, y in (p, q):
                self.linea((x+math.copysign(.8, desde-x), y), (desde+math.copysign(.8, desde-x), y), color=GRIS, ancho=.09)
                self.linea((desde-t*.6, y+t*.6), (desde+t*.6, y-t*.6), ancho=.2)
            self.linea((desde, p[1]), (desde, q[1]), color=GRIS, ancho=.09)
            m = (p[1]+q[1])/2
            if abs(q[1]-p[1]) > len(s)*cuerpo*.62+1:
                self.texto(desde-.8, m, s, cuerpo, "middle", giro=-90)
            else:
                self.texto(desde+1.3*lado, m+cuerpo*.35, s, cuerpo, "start" if lado > 0 else "end")
        else:
            for x, y in (p, q):
                self.linea((x, y+math.copysign(.8, desde-y)), (x, desde+math.copysign(.8, desde-y)), color=GRIS, ancho=.09)
                self.linea((x-t*.6, desde+t*.6), (x+t*.6, desde-t*.6), ancho=.2)
            self.linea((p[0], desde), (q[0], desde), color=GRIS, ancho=.09)
            m = (p[0]+q[0])/2
            if abs(q[0]-p[0]) > len(s)*cuerpo*.62+1:
                self.texto(m, desde-.8, s, cuerpo, "middle")
            else:
                self.texto(max(p[0], q[0])+1.3 if lado > 0 else min(p[0], q[0])-1.3, desde+cuerpo*.35, s, cuerpo, "start" if lado > 0 else "end")

    def llamada(self, x, y, tx, ty, s, cuerpo=2.3, ancla="start", color=TINTA):
        codo = tx-1.2 if ancla == "start" else tx+1.2
        self.linea((x, y), (codo, ty-cuerpo*.32), color=color, ancho=.12)
        self.o.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r=".45" fill="{color}"/>')
        self.texto(tx, ty, s, cuerpo, ancla, color=color)

    def numero(self, x, y, n, r=2.1):
        self.circulo(x, y, r, relleno=TINTA, ancho=0)
        self.texto(x, y+.85, n, 2.4, "middle", color="var(--papel)")
