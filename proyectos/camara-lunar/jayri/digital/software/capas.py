"""Jayri de litio · la placa de dos capas (esgrafiado).

    capa de abajo   lo hallado: una huella pobre del lugar. El ojo de doce píxeles de la cámara
                    o el negativo de plata de Jayri P3, escaneado.
    capa de encima  la propuesta de la máquina: lo que supone que hay ahí, calculado sin luz,
                    en línea punteada violeta sobre una capa opaca (cera o grafito).

Las dos capas se generan por separado, en la misma geometría, con marcas de registro, y nunca se
mezclan: la placa sale cubierta y la mano raspa. Salidas por toma:
    encima.svg   para el plotter o para perforar y estarcir (línea punteada, violeta)
    encima.png   la capa de encima sobre la capa opaca, para el visor de esgrafiado
    abajo.png    la capa de abajo (doce píxeles, escaneo o papel sin exponer)
"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import datos as d

VIOLETA = (94, 42, 132)                 # tinta de sello
CAPAS_OPACAS = {"cera": (233, 228, 216), "grafito": (58, 58, 62)}
PX_MM = 10                              # resolución de los PNG
FUENTE = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# Geometrías: dónde cae cada dirección en la placa. Así las dos capas registran.
GEOMETRIAS = {
    # Jayri de plata P3: estenopo a 55 mm de un papel de 60 × 80 (vertical); shift 0 o +10 mm.
    "plata": dict(f=55.0, ancho=60.0, alto=80.0, shift=0.0, escala=1.0, margen=(12.0, 12.0, 30.0), letra=.8),
    # Ojo de doce píxeles de Jayri de litio: estenopo a 20 mm de 4 × 3 fotodiodos de 5,5 mm.
    "doce": dict(f=20.0, ancho=22.0, alto=16.5, shift=0.0, escala=5.0, margen=(10.0, 10.0, 30.0), letra=1.0, rejilla=(4, 3)),
    # Ojo térmico: MLX90640BAB, 32 × 24 píxeles en 55° × 35°. Unidades de imagen = píxeles.
    "termica": dict(f=16/math.tan(math.radians(27.5)), fy=12/math.tan(math.radians(17.5)), ancho=32.0, alto=24.0,
                    shift=0.0, escala=4.0, margen=(10.0, 10.0, 30.0), letra=1.0, rejilla=(32, 24)),
    # El mismo sensor girado 90° en la cámara única: 24 × 32 en 35° × 55°, vertical como el papel del P3.
    "termica_vertical": dict(f=12/math.tan(math.radians(17.5)), fy=16/math.tan(math.radians(27.5)), ancho=24.0,
                             alto=32.0, shift=0.0, escala=4.0, margen=(10.0, 10.0, 30.0), letra=1.0, rejilla=(24, 32)),
}


class Placa:
    def __init__(self, geometria, acimut, inclinacion, shift=None):
        self.g = dict(GEOMETRIAS[geometria])
        if shift is not None:
            self.g["shift"] = shift
        self.nombre = geometria
        self.F = d.vector(acimut, inclinacion)
        r = np.cross(self.F, [0, 0, 1.0])
        self.R = r/np.linalg.norm(r)
        self.U = np.cross(self.R, self.F)
        e, (mx, my, mb) = self.g["escala"], self.g["margen"]
        self.w, self.h = self.g["ancho"]*e, self.g["alto"]*e         # área de imagen en la placa, mm
        self.mx, self.my, self.mb = mx, my, mb
        self.ancho_hoja, self.alto_hoja = self.w + 2*mx, self.h + my + mb

    # imagen (mm desde el centro, y hacia arriba, en el positivo) <-> dirección
    def proyectar(self, acimut, altura):
        v = d.vector(acimut, altura)
        c = float(v @ self.F)
        if c < .05:
            return None
        f, fy = self.g["f"], self.g.get("fy", self.g["f"])
        return f*float(v @ self.R)/c, fy*float(v @ self.U)/c - self.g["shift"]

    def direccion(self, x, y):
        f, fy = self.g["f"], self.g.get("fy", self.g["f"])
        v = self.F + (x/f)*self.R + ((y + self.g["shift"])/fy)*self.U
        v = v/np.linalg.norm(v)
        return math.degrees(math.atan2(v[0], v[1])) % 360, math.degrees(math.asin(v[2]))

    def hoja(self, x, y):
        """mm de imagen -> mm de hoja (origen arriba a la izquierda, como SVG)."""
        e = self.g["escala"]
        return self.mx + self.w/2 + x*e, self.my + self.h/2 - y*e

    def dentro(self, x, y, holgura=0.0):
        return abs(x) <= self.g["ancho"]/2 + holgura and abs(y) <= self.g["alto"]/2 + holgura

    def borde(self, x, y):
        """Lleva un punto fuera del cuadro al borde, sobre la recta desde el centro."""
        a, b = self.g["ancho"]/2 - 1, self.g["alto"]/2 - 1
        k = min(a/abs(x) if x else 1e9, b/abs(y) if y else 1e9, 1.0)
        return x*k, y*k


# --- La propuesta de la máquina ---------------------------------------------------------------
def trazos(placa, t, terreno):
    """Lista de elementos en mm de imagen: ('punteada'|'rayada', [(x, y), ...]) y ('texto', (x, y), str, tam)."""
    out = []
    medio = math.degrees(math.atan(placa.g["ancho"]/2/placa.g["f"])) + 6
    acimuts = t["acimut"] + np.arange(-medio, medio, .25)
    ojo = t["elevacion"] + 1.5
    ang, _ = terreno.horizonte(t["lat"], t["lon"], ojo, acimuts, t["alcance_km"])
    for tipo, alturas in (("punteada", ang), ("rayada", np.zeros_like(ang))):
        tramo = []
        for az, al in zip(acimuts, alturas):
            p = placa.proyectar(az, al)
            if p and placa.dentro(*p):
                tramo.append(p)
            elif tramo:
                out.append((tipo, tramo)); tramo = []
        if tramo:
            out.append((tipo, tramo))
    # Escala de acimut en el borde de arriba: la máquina mide.
    for az in range(int(t["acimut"] - medio)//10*10, int(t["acimut"] + medio) + 10, 10):
        p = placa.proyectar(az, 0)
        if p and abs(p[0]) < placa.g["ancho"]/2 - 1:
            y0 = placa.g["alto"]/2
            out.append(("punteada", [(p[0], y0), (p[0], y0 - 1.5/placa.g["escala"]*2)]))
            out.append(("texto", (p[0], y0 - 3.2/placa.g["escala"]*2), f"{az % 360}°", 2.2))
    for c in t["cumbres"]:
        p = placa.proyectar(c["acimut"], c["angulo"])
        if not (p and placa.dentro(*p)):
            continue
        s = 1.2/placa.g["escala"]*2
        x, y = p
        out.append(("punteada", [(x - s, y + s*2.2), (x, y + s*.4), (x + s, y + s*2.2), (x - s, y + s*2.2)]))
        rot = c["nombre"] if c["visible"] else f"({c['nombre']}, detrás del cerro)"
        out.append(("texto", (x, y + s*3.6), f"{rot} · {c['km']:.0f} km", 2.2))
    for nombre, a, femenino in (("luna", t["luna"], True), ("sol", t["sol"], False)):
        p = placa.proyectar(a["acimut"], a["altura"])
        etiqueta = nombre
        if nombre == "luna":
            etiqueta = a["fase"].split(" (")[0] + f" {a['iluminacion_pct']:.0f} %"
        if a["estado"] == "bajo tus pies":
            etiqueta += f" · {-a['altura']:.0f}° bajo tierra"
        elif a["estado"] == "detrás del cerro":
            etiqueta += " · detrás del cerro"
        if p and placa.dentro(*p):
            r = max(3.0/placa.g["escala"], .27*placa.g["f"]*math.pi/180)
            circulo = [(p[0] + r*math.cos(k*math.pi/18), p[1] + r*math.sin(k*math.pi/18)) for k in range(37)]
            out.append(("punteada", circulo))
            if nombre == "luna" and 3 <= a["iluminacion_pct"] <= 97:
                out.append(("punteada", terminador(p, r, a)))
            if nombre == "sol":
                for k in range(8):
                    ang_k = k*math.pi/4
                    out.append(("punteada", [(p[0] + 1.4*r*math.cos(ang_k), p[1] + 1.4*r*math.sin(ang_k)),
                                             (p[0] + 2.0*r*math.cos(ang_k), p[1] + 2.0*r*math.sin(ang_k))]))
            arriba = nombre == "luna"                      # la luna rotula arriba y el sol abajo: no se pisan
            out.append(("texto", (p[0], p[1] + (r + .8/placa.g["escala"]*2 if arriba else -r - 2.6/placa.g["escala"]*2)),
                        etiqueta, 2.2))
        else:
            out.extend(flecha(placa, a["acimut"], a["altura"], etiqueta))
    for material, o in t["origenes"].items():
        p = placa.proyectar(o["acimut"], 0)
        texto_o = f"{material} · {o['nombre'].replace('el ', '')} · {o['km']:.0f} km"
        if p and abs(p[0]) <= placa.g["ancho"]/2:
            fondo = -placa.g["alto"]/2 + 2/placa.g["escala"]
            out.append(("rayada", [(p[0], p[1]), (p[0], fondo)]))
            out.append(("texto", (p[0], fondo - 2.2/placa.g["escala"]*2), texto_o, 2.0))
        else:
            out.extend(flecha(placa, o["acimut"], 0, texto_o))
    return out


def terminador(p, r, a):
    """Borde de la parte iluminada de la luna: media elipse según el ángulo de fase y el limbo."""
    i = math.radians(a["angulo_de_fase"])
    chi = math.radians(a["limbo"])                 # desde arriba, positivo a la derecha
    ux, uy = math.sin(chi), math.cos(chi)          # hacia el limbo iluminado
    vx, vy = -uy, ux
    pts = []
    for k in range(19):
        s = -math.pi/2 + k*math.pi/18
        a_ = math.cos(s)*math.cos(i)               # elipse del terminador
        b_ = math.sin(s)
        pts.append((p[0] + r*(a_*ux + b_*vx), p[1] + r*(a_*uy + b_*vy)))
    return pts


def flecha(placa, acimut, altura, etiqueta):
    """Algo fuera del cuadro: una flecha punteada en el borde que apunta hacia donde está."""
    dx = (acimut - math.degrees(math.atan2(placa.F[0], placa.F[1])) + 180) % 360 - 180
    dy = altura - math.degrees(math.asin(placa.F[2]))
    n = math.hypot(dx, dy) or 1
    ux, uy = dx/n, dy/n
    a, b = placa.g["ancho"]/2, placa.g["alto"]/2
    k = min(a/abs(ux) if ux else 1e9, b/abs(uy) if uy else 1e9)
    x, y = ux*k*.86, uy*k*.86
    s = 2.0/placa.g["escala"]*2
    cuerpo = [(x - ux*s*2, y - uy*s*2), (x, y)]
    punta = [(x - ux*s*.8 + uy*s*.6, y - uy*s*.8 - ux*s*.6), (x, y), (x - ux*s*.8 - uy*s*.6, y - uy*s*.8 + ux*s*.6)]
    detras = " (a tu espalda)" if abs(dx) > 90 else ""
    return [("punteada", cuerpo), ("punteada", punta),
            ("texto", (x - ux*s*3.2, y - uy*s*3.2 - s*.4), etiqueta + detras, 1.9)]


def pie(t, placa):
    h = t["hora_local"]
    return [f"Jayri de litio · toma {t['numero'] or '-'} · {h:%d-%m-%Y %H:%M} BOT · "
            f"{t['lat']:.4f}, {t['lon']:.4f} · {t['elevacion']:.0f} m",
            f"mira a {t['acimut']:.0f}° y {t['inclinacion']:+.0f}° · alcance {t['alcance_km']:.0f} km · "
            f"geometría {placa.nombre}{' con shift +%g' % placa.g['shift'] if placa.g['shift'] else ''}",
            "lo punteado es lo que la máquina supone: raspa lo que no quieras creerle"]


# --- Salidas ----------------------------------------------------------------------------------
def textos_en_hoja(placa, elementos):
    """Textos en mm de hoja, corridos para que entren en el área de imagen y no se pisen."""
    puestos, out = [], []
    x_min, x_max = placa.mx + .5, placa.mx + placa.w - .5
    for el in elementos:
        if el[0] != "texto":
            continue
        tam = el[3]*placa.g["letra"]
        x, y = placa.hoja(*el[1])
        ancho, alto = .58*tam*len(el[2]), tam*1.25
        x = min(max(x, x_min + ancho/2), x_max - ancho/2)
        y = min(max(y, placa.my + alto), placa.my + placa.h - .5)
        for intento in range(12):
            caja = (x - ancho/2, y - alto, x + ancho/2, y)
            if not any(caja[0] < c[2] and c[0] < caja[2] and caja[1] < c[3] and c[1] < caja[3] for c in puestos):
                break
            y += alto*(1 if intento % 2 == 0 else -1)*(intento + 1)
        puestos.append((x - ancho/2, y - alto, x + ancho/2, y))
        out.append((x, y, el[2], tam))
    return out


def tam_pie(placa, lineas):
    f = ImageFont.truetype(FUENTE, 100)
    largo = max(f.getlength(linea) for linea in lineas)/100          # mm por mm de cuerpo
    return min(2.6, (placa.ancho_hoja - placa.mx - 3)/largo)


def svg(placa, elementos, t):
    W, H = placa.ancho_hoja, placa.alto_hoja
    color = "#%02x%02x%02x" % VIOLETA
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{H:.1f}mm" '
              f'viewBox="0 0 {W:.2f} {H:.2f}">',
              f'<g fill="none" stroke="{color}" stroke-linecap="round" stroke-linejoin="round" stroke-width="0.35">']
    for el in elementos:
        if el[0] in ("punteada", "rayada"):
            pts = " ".join(f"{placa.hoja(x, y)[0]:.2f},{placa.hoja(x, y)[1]:.2f}" for x, y in el[1])
            dash = "0.01 1.1" if el[0] == "punteada" else "1.6 1.2"
            partes.append(f'<polyline points="{pts}" stroke-dasharray="{dash}"/>')
    partes.append("</g>")
    partes += registro_svg(placa, color)
    partes.append(f'<g fill="{color}" font-family="DejaVu Sans, sans-serif" text-anchor="middle">')
    for x, y, txt, tam in textos_en_hoja(placa, elementos):
        partes.append(f'<text x="{x:.2f}" y="{y:.2f}" font-size="{tam:.2f}">{escapar(txt)}</text>')
    lineas = pie(t, placa)
    tp = tam_pie(placa, lineas)
    for k, linea in enumerate(lineas):
        partes.append(f'<text x="{placa.mx:.2f}" y="{placa.my + placa.h + 8 + k*tp*1.6:.2f}" font-size="{tp:.2f}" '
                      f'text-anchor="start">{escapar(linea)}</text>')
    partes.append("</g></svg>")
    return "\n".join(partes)


def escapar(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def esquinas(placa):
    x0, y0 = placa.mx, placa.my
    return [(x0, y0), (x0 + placa.w, y0), (x0, y0 + placa.h), (x0 + placa.w, y0 + placa.h)]


def registro_svg(placa, color):
    """Cruces de registro en las cuatro esquinas del área de imagen: iguales en las dos capas."""
    out = [f'<g stroke="{color}" stroke-width="0.25">']
    for x, y in esquinas(placa):
        out.append(f'<path d="M{x-4:.2f},{y:.2f}H{x+4:.2f}M{x:.2f},{y-4:.2f}V{y+4:.2f}"/>')
        out.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.6" fill="none"/>')
    out.append("</g>")
    return out


def _lienzo(placa, fondo):
    return Image.new("RGB", (round(placa.ancho_hoja*PX_MM), round(placa.alto_hoja*PX_MM)), fondo)


def _registro(dib, placa, color):
    for x, y in esquinas(placa):
        X, Y = x*PX_MM, y*PX_MM
        dib.line([(X - 40, Y), (X + 40, Y)], fill=color, width=2)
        dib.line([(X, Y - 40), (X, Y + 40)], fill=color, width=2)
        dib.ellipse([X - 16, Y - 16, X + 16, Y + 16], outline=color, width=2)


def png_encima(placa, elementos, t, capa="cera"):
    im = _lienzo(placa, CAPAS_OPACAS[capa])
    dib = ImageDraw.Draw(im)
    for el in elementos:
        if el[0] in ("punteada", "rayada"):
            pts = [tuple(v*PX_MM for v in placa.hoja(x, y)) for x, y in el[1]]
            paso, largo = (11, 0) if el[0] == "punteada" else (28, 16)
            _discontinua(dib, pts, paso, largo)
    for x, y, txt, tam in textos_en_hoja(placa, elementos):
        dib.text((x*PX_MM, y*PX_MM), txt, fill=VIOLETA, font=ImageFont.truetype(FUENTE, round(tam*PX_MM)), anchor="ms")
    lineas = pie(t, placa)
    tp = tam_pie(placa, lineas)
    f = ImageFont.truetype(FUENTE, round(tp*PX_MM))
    for k, linea in enumerate(lineas):
        dib.text((placa.mx*PX_MM, (placa.my + placa.h + 8 + k*tp*1.6)*PX_MM), linea, fill=VIOLETA, font=f, anchor="ls")
    _registro(dib, placa, VIOLETA)
    return im


def _discontinua(dib, pts, paso, largo):
    """Puntos (largo 0) o trazos a lo largo de una polilínea, con el paso medido sobre la curva."""
    resto = 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        s = resto
        while s < L:
            ax, ay = x0 + (x1 - x0)*s/L, y0 + (y1 - y0)*s/L
            if largo:
                s2 = min(s + largo, L)
                dib.line([(ax, ay), (x0 + (x1 - x0)*s2/L, y0 + (y1 - y0)*s2/L)], fill=VIOLETA, width=3)
            else:
                dib.ellipse([ax - 2.4, ay - 2.4, ax + 2.4, ay + 2.4], fill=VIOLETA)
            s += paso
        resto = s - L


def png_abajo(placa, valores=None, escaneo=None, negativo=False):
    """La capa de abajo: los doce valores del ojo, un escaneo del negativo de plata, o papel sin exponer."""
    im = _lienzo(placa, (247, 245, 240))
    dib = ImageDraw.Draw(im)
    x0, y0 = placa.mx*PX_MM, placa.my*PX_MM
    W, H = round(placa.w*PX_MM), round(placa.h*PX_MM)
    if valores is not None:
        nx, ny = placa.g["rejilla"]
        v = np.asarray(valores, float).reshape(ny, nx)
        for j in range(ny):
            for i in range(nx):
                g = int(255*v[j, i]**(1/2.2))
                dib.rectangle([x0 + i*W/nx, y0 + j*H/ny, x0 + (i+1)*W/nx - 1, y0 + (j+1)*H/ny - 1], fill=(g, g, g))
    elif escaneo is not None:
        foto = Image.open(escaneo).convert("L")
        if negativo:
            foto = Image.eval(foto, lambda p: 255 - p)
        im.paste(foto.resize((W, H)).convert("RGB"), (round(x0), round(y0)))
    else:
        f = ImageFont.truetype(FUENTE, 3*PX_MM)
        dib.rectangle([x0, y0, x0 + W, y0 + H], outline=(200, 196, 188), width=2)
        dib.text((x0 + W/2, y0 + H/2), "aquí va la copia de plata", fill=(170, 166, 158), font=f, anchor="mm")
    _registro(dib, placa, (120, 120, 120))
    return im


# --- Un ojo de doce píxeles, simulado ------------------------------------------------------------
def simular_doce(placa, t, terreno, ruido=.02, semilla=0):
    """Lo que leerían doce fotodiodos detrás de un estenopo: cielo, terreno, sol y luna, promediados.

    Es un modelo grueso de luminancia (no una foto). Sirve para probar el flujo hasta tener el ojo.
    """
    nx, ny = placa.g["rejilla"]
    a, b = placa.g["ancho"], placa.g["alto"]
    hs = t["sol"]["altura"]
    dia = max(0.0, math.sin(math.radians(hs)))**.6 + max(0.0, (hs + 12)/12)*.03
    cielo = 0.002 + dia + t["luna"]["iluminacion_pct"]/100*max(0, math.sin(math.radians(t["luna"]["altura"])))*.004
    suelo = .3*cielo
    medio = math.degrees(math.atan(math.hypot(a, b)/2/placa.g["f"])) + 3
    acimuts = t["acimut"] + np.arange(-medio, medio, .5)
    horiz, _ = terreno.horizonte(t["lat"], t["lon"], t["elevacion"] + 1.5, acimuts, t["alcance_km"])
    valores = np.zeros((ny, nx))
    for j in range(ny):
        for i in range(nx):
            suma = 0.0
            for u in np.linspace(.05, .95, 8):
                for w in np.linspace(.05, .95, 8):
                    x = -a/2 + (i + u)*a/nx
                    y = b/2 - (j + w)*b/ny
                    az, al = placa.direccion(x, y)
                    k = int(round(((az - acimuts[0] + 180) % 360 - 180)/.5))
                    tierra = al < horiz[min(max(k, 0), len(horiz) - 1)]
                    suma += suelo if tierra else cielo*(1.15 - .15*min(al, 60)/60)
            valores[j, i] = suma/64
            for nombre, brillo in (("sol", 40.0), ("luna", .02*t["luna"]["iluminacion_pct"]/100)):
                p = placa.proyectar(t[nombre]["acimut"], t[nombre]["altura"])
                if p and t[nombre]["estado"] == "a la vista":
                    ci, cj = int((p[0] + a/2)/a*nx), int((b/2 - p[1])/b*ny)
                    if ci == i and cj == j:
                        valores[j, i] += brillo
    rng = np.random.default_rng(semilla)
    valores = valores*(1 + ruido*rng.standard_normal(valores.shape))
    return np.clip(valores/valores.max(), 0, 1)


def simular_termica(placa, t, terreno, ruido=.4, semilla=0):
    """Lo que leería un MLX90640: temperatura aparente por píxel, en °C. Modelo grueso, no una medición.

    Cielo despejado del Altiplano muy frío, terreno a la temperatura del aire (algo más si le da el sol),
    el sol saturado y la luna casi invisible: ocupa una fracción mínima de un píxel."""
    nx, ny = placa.g["rejilla"]
    a, b = placa.g["ancho"], placa.g["alto"]
    aire = t["ambiente"].get("temperatura", 8.0) if t["ambiente"] else 8.0
    hs = t["sol"]["altura"]
    suelo = aire + 12*max(0.0, math.sin(math.radians(hs)))
    medio = math.degrees(math.atan(a/2/placa.g["f"])) + 3
    acimuts = t["acimut"] + np.arange(-medio, medio, .5)
    horiz, _ = terreno.horizonte(t["lat"], t["lon"], t["elevacion"] + 1.5, acimuts, t["alcance_km"])
    T = np.zeros((ny, nx))
    for j in range(ny):
        for i in range(nx):
            suma = 0.0
            for u in (.25, .75):
                for w in (.25, .75):
                    az, al = placa.direccion(-a/2 + i + u, b/2 - j - w)
                    k = int(round(((az - acimuts[0] + 180) % 360 - 180)/.5))
                    if al < horiz[min(max(k, 0), len(horiz) - 1)]:
                        suma += suelo
                    else:
                        suma += aire - 45 + 25*(1 - min(max(al, 0), 60)/60)   # el cielo se entibia hacia el horizonte
            T[j, i] = suma/4
    pix = math.radians(55/32)*math.radians(35/24)
    for nombre, temp, radio in (("sol", 5500.0, .27), ("luna", 100.0*t["luna"]["iluminacion_pct"]/100, .26)):
        p = placa.proyectar(t[nombre]["acimut"], t[nombre]["altura"])
        if p and t[nombre]["estado"] == "a la vista":
            i, j = int(p[0] + a/2), int(b/2 - p[1])
            if 0 <= i < nx and 0 <= j < ny:
                fraccion = math.pi*math.radians(radio)**2/pix
                T[j, i] = min(300.0, T[j, i] + fraccion*(temp - T[j, i]))
    return T + ruido*np.random.default_rng(semilla).standard_normal(T.shape)


# --- Para la mano: plotter y esténcil térmico -------------------------------------------------------
PASO_PUNTO, TRAZO, HUECO = 1.1, 1.6, 1.2          # mm


def discontinuar(pts, paso, largo):
    """Segmentos (p, q) en mm a lo largo de una polilínea; con largo 0 son puntos (p == q)."""
    out, resto = [], 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        if L == 0:
            continue
        s = resto
        while s < L:
            s2 = min(s + largo, L)
            out.append(((x0 + (x1 - x0)*s/L, y0 + (y1 - y0)*s/L), (x0 + (x1 - x0)*s2/L, y0 + (y1 - y0)*s2/L)))
            s += paso
        resto = s - L
    return out


def _segmentos(placa, elementos):
    puntos, rayas = [], []
    for el in elementos:
        if el[0] in ("punteada", "rayada"):
            pts = [placa.hoja(x, y) for x, y in el[1]]
            if el[0] == "punteada":
                puntos += discontinuar(pts, PASO_PUNTO, 0)
            else:
                rayas += discontinuar(pts, TRAZO + HUECO, TRAZO)
    return puntos, rayas


def _ascii(txt):
    import unicodedata
    txt = txt.replace("·", "-").replace("°", "")
    return "".join(c for c in unicodedata.normalize("NFD", txt) if not unicodedata.combining(c))


def svg_plotter(placa, elementos, t, ruta):
    """SVG para plotter con vpype: cada punto es un golpe de pluma (no un trazo con dasharray, que los
    plotters ignoran), el texto en letra Hershey de un solo trazo y cuatro capas separadas."""
    import vpype as vp
    puntos, rayas = _segmentos(placa, elementos)
    golpe = .05                                    # mm: la pluma baja y sube
    capas_v = {1: [], 2: [], 3: [], 4: []}
    for (x, y), _ in puntos:
        capas_v[1].append(np.array([x + 1j*y, x + golpe + 1j*y]))
    for (x0, y0), (x1, y1) in rayas:
        capas_v[2].append(np.array([x0 + 1j*y0, x1 + 1j*y1]))
    for x, y, txt, tam in textos_en_hoja(placa, elementos):
        lc = vp.text_line(_ascii(txt), "futural", size=tam*.95, align="center")
        lc.translate(x, y)
        capas_v[3] += list(lc)
    lineas = pie(t, placa)
    tp = tam_pie(placa, lineas)
    for k, linea in enumerate(lineas):
        lc = vp.text_line(_ascii(linea), "futural", size=tp*.95)
        lc.translate(placa.mx, placa.my + placa.h + 8 + k*tp*1.6)
        capas_v[3] += list(lc)
    for x, y in esquinas(placa):
        capas_v[4] += [np.array([x - 4 + 1j*y, x + 4 + 1j*y]), np.array([x + 1j*(y - 4), x + 1j*(y + 4)]),
                       x + 1j*y + 1.6*np.exp(1j*np.linspace(0, 2*np.pi, 25))]
    k = 96/25.4                                     # vpype trabaja en px CSS
    doc = vp.Document()
    for capa, lineas_c in capas_v.items():
        lc = vp.LineCollection(lineas_c)
        lc.scale(k, k)
        doc.add(lc, layer_id=capa)
    for capa, nombre in ((1, "punteado"), (2, "rayado"), (3, "texto"), (4, "registro")):
        doc.layers[capa].set_property(vp.METADATA_FIELD_NAME, nombre)
        doc.layers[capa].set_property(vp.METADATA_FIELD_COLOR, vp.Color(*VIOLETA))
    with open(ruta, "w") as f:
        vp.write_svg(f, doc, page_size=(placa.ancho_hoja*k, placa.alto_hoja*k), source_string="Jayri de litio")
    return {c: len(v) for c, v in capas_v.items()}


def pdf_estencil(placa, elementos, t, ruta, espejo=False):
    """PDF a escala 1:1 en A4 para una impresora térmica de esténcil (M08F, TP88: 203 dpi).

    En papel de esténcil para tatuaje, lo negro sale en tinta hectográfica violeta, que se transfiere
    por contacto a la capa opaca. Va en negro puro: la impresora no tiene grises."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    pdfmetrics.registerFont(TTFont("DejaVu", FUENTE))
    W, H = A4
    c = canvas.Canvas(str(ruta), pagesize=A4)
    if espejo:
        c.translate(W, 0)
        c.scale(-1, 1)
    m = 10.0
    def P(x, y):
        return (m + x)*mm, H - (m + y)*mm
    puntos, rayas = _segmentos(placa, elementos)
    c.setFillGray(0)
    c.setStrokeGray(0)
    for (x, y), _ in puntos:
        X, Y = P(x, y)
        c.circle(X, Y, .32*mm, stroke=0, fill=1)
    c.setLineWidth(.35*mm)
    c.setLineCap(1)
    for (x0, y0), (x1, y1) in rayas:
        c.line(*P(x0, y0), *P(x1, y1))
    c.setLineWidth(.25*mm)
    for x, y in esquinas(placa):
        c.line(*P(x - 4, y), *P(x + 4, y))
        c.line(*P(x, y - 4), *P(x, y + 4))
        c.circle(*P(x, y), 1.6*mm, stroke=1, fill=0)
    for x, y, txt, tam in textos_en_hoja(placa, elementos):
        c.setFont("DejaVu", tam/0.3528)          # mm a puntos
        c.drawCentredString(*P(x, y), txt)
    lineas = pie(t, placa)
    tp = tam_pie(placa, lineas)
    c.setFont("DejaVu", tp/0.3528)
    for k, linea in enumerate(lineas):
        c.drawString(*P(placa.mx, placa.my + placa.h + 8 + k*tp*1.6), linea)
    c.showPage()
    c.save()


# --- La tira de la cámara única (P5): impresora térmica de 80 mm ---------------------------------------
# 576 puntos útiles a 8 puntos/mm (203 dpi). La propuesta va a escala 1:1; dos agujeros de registro a
# ±33 mm del eje (dentro de los 72 mm útiles), a la altura del centro de la imagen, entran en los pernos de la bandeja.
TIRA = dict(puntos=576, por_mm=8.0, registro_x=33.0, agujero=1.5)


def tira(placa, elementos, t, hallado=None, litio=None):
    """La tira que sale por la ranura: arriba la propuesta 1:1 para transferir; abajo, separado por una
    línea de corte, el colofón (acta, lo que vio el ojo pobre y el litio). Imagen de 1 bit."""
    k = TIRA["por_mm"]
    W = TIRA["puntos"]
    ancho_mm = W/k
    alto_img = placa.h + 16
    lineas = pie(t, placa)[:2] + ["-"*10] + __import__("acta").texto(t)
    f = ImageFont.truetype(FUENTE, round(2.1*k))
    envueltas = []
    for linea in lineas:
        actual = ""
        for palabra in linea.split(" "):
            prueba = (actual + " " + palabra).strip()
            if f.getlength(prueba) > (ancho_mm - 6)*k and actual:
                envueltas.append(actual); actual = palabra
            else:
                actual = prueba
        envueltas.append(actual)
    alto_colofon = 8 + len(envueltas)*3.1 + (placa.g["alto"]*1.2 + 6 if hallado is not None else 0) + (6 if litio else 0)
    im = Image.new("1", (W, round((alto_img + alto_colofon + 10)*k)), 1)
    d_ = ImageDraw.Draw(im)
    ox = (ancho_mm - placa.w)/2 - placa.mx            # hoja -> tira: el área de imagen queda centrada
    oy = 8 - placa.my
    def T(x, y):
        return (x + ox)*k, (y + oy)*k
    puntos, rayas = _segmentos(placa, elementos)
    for (x, y), _ in puntos:
        X, Y = T(x, y)
        d_.ellipse([X - 2.5, Y - 2.5, X + 2.5, Y + 2.5], fill=0)
    for (x0, y0), (x1, y1) in rayas:
        d_.line([T(x0, y0), T(x1, y1)], fill=0, width=3)
    for x, y, txt, tam in textos_en_hoja(placa, elementos):
        d_.text(T(x, y), txt, fill=0, font=ImageFont.truetype(FUENTE, round(tam*k)), anchor="ms")
    yc = 8 + placa.h/2
    for sx in (-1, 1):                                # agujeros de registro para los pernos de la bandeja
        X, Y = (ancho_mm/2 + sx*TIRA["registro_x"])*k, yc*k
        r = TIRA["agujero"]*k
        d_.ellipse([X - r, Y - r, X + r, Y + r], outline=0, width=2)
        d_.line([(X - 2*r, Y), (X + 2*r, Y)], fill=0, width=1)
        d_.line([(X, Y - 2*r), (X, Y + 2*r)], fill=0, width=1)
    for x, y in esquinas(placa):
        X, Y = T(x, y)
        d_.line([(X - 24, Y), (X + 24, Y)], fill=0, width=2)
        d_.line([(X, Y - 24), (X, Y + 24)], fill=0, width=2)
    y = (alto_img + 2)*k
    for x in range(0, W, 12):                          # línea de corte: aquí se separa el colofón
        d_.line([(x, y), (x + 6, y)], fill=0, width=1)
    y += 4*k
    for linea in envueltas:
        d_.text((3*k, y), linea, fill=0, font=f, anchor="la")
        y += 3.1*k
    if hallado is not None:                           # lo que vio el ojo pobre, como dato y no como imagen
        v = np.asarray(hallado, float)
        ny, nx = v.shape
        lado = 1.2*k
        x0 = (ancho_mm/2)*k - nx*lado/2
        y += 2*k
        for j in range(ny):
            for i in range(nx):
                if v[j, i] > .5:
                    d_.rectangle([x0 + i*lado, y + j*lado, x0 + (i+1)*lado - 2, y + (j+1)*lado - 2], fill=0)
                else:
                    d_.rectangle([x0 + i*lado, y + j*lado, x0 + (i+1)*lado - 2, y + (j+1)*lado - 2], outline=0)
        y += ny*lado + 2*k
    if litio:
        palabras, actual = litio.split(" "), ""
        for palabra in palabras + [None]:
            prueba = (actual + " " + palabra).strip() if palabra else None
            if palabra is None or (f.getlength(prueba) > (ancho_mm - 6)*k and actual):
                d_.text((3*k, y), actual, fill=0, font=f, anchor="la")
                y += 3.1*k
                actual = palabra or ""
            else:
                actual = prueba
    negro = np.where(~np.asarray(im).all(axis=1))[0]
    return im.crop((0, 0, W, min(im.height, int(negro.max() + 6*k)))) if len(negro) else im


def escpos(im, cortar=True):
    """Bytes ESC/POS para una impresora térmica de 80 mm: GS v 0 en bandas de 255 líneas."""
    im = im.convert("1")
    ancho_b = (im.width + 7)//8
    bits = np.asarray(im, dtype=bool)
    datos_ = np.packbits(~bits, axis=1)               # 1 = punto negro
    out = bytearray(b"\x1b@")
    for y0 in range(0, im.height, 255):
        banda = datos_[y0:y0 + 255]
        h = banda.shape[0]
        out += b"\x1dv0\x00" + bytes([ancho_b % 256, ancho_b // 256, h % 256, h // 256]) + banda.tobytes()
    out += b"\x1bd\x04"
    if cortar:
        out += b"\x1dV\x01"
    return bytes(out)


def trama_fcl(im):
    """Bit image ESC * a 24 puntos, columnas MSB primero. Para la FTP-628DSL311."""
    tinta = ~np.asarray(im.convert("1"), dtype=bool)
    alto, ancho = tinta.shape
    salida = bytearray(b"\x1b@\x1b3\x18")  # paso de 24 puntos físicos a comprobar en taller
    for y in range(0, alto, 24):
        banda = np.zeros((24, ancho), dtype=bool)
        filas = min(24, alto-y)
        banda[:filas] = tinta[y:y+filas]
        salida.extend(b"\x1b*" + bytes([33, ancho % 256, ancho // 256]))
        salida.extend(np.packbits(banda.T, axis=1).tobytes())
        salida.extend(b"\n")
    salida.extend(b"\x1b2\x1bd\x04")
    return bytes(salida)


def leer_escpos(datos_):
    """Inversa de escpos (para probar): devuelve la imagen de 1 bit."""
    filas, i = [], 0
    while True:
        i = datos_.find(b"\x1dv0", i)
        if i < 0:
            break
        xl, xh, yl, yh = datos_[i+4:i+8]
        ancho_b, h = xl + 256*xh, yl + 256*yh
        bloque = np.frombuffer(datos_[i+8:i+8+ancho_b*h], dtype=np.uint8).reshape(h, ancho_b)
        filas.append(np.unpackbits(bloque, axis=1))
        i += 8 + ancho_b*h
    negro = np.vstack(filas).astype(bool)
    return Image.fromarray(~negro)
