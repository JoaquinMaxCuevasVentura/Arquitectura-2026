"""Jayri, capa de litio · las dos capas de la placa, en la misma geometría que el negativo.

    abajo       lo hallado: la copia por contacto del negativo de plata (su escaneo, o una simulación rotulada)
    propuesta   lo que la máquina supone, en punteado violeta, para pasar a mano sobre la capa opaca

Las dos se generan por separado, con las mismas cruces de registro, y aquí nunca se mezclan. Todo lo que la
máquina supone va en puntos; lo que no se pudo calcular no se dibuja.
"""
import base64
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import datos as d
from acta import num, tramos

VIOLETA = (94, 42, 132)                  # tinta de sello
CERA = (233, 228, 216)
TIPOS = Path(__file__).resolve().parents[2]/"tipos"
LETRA = TIPOS/"DMMono-Regular.ttf"       # la monoespaciada es la voz de la máquina
F, ANCHO, ALTO = 55.0, 60.0, 80.0        # la óptica de la P6: ver ../p6/p6.py
MARGEN = (12.0, 12.0, 26.0)              # a los lados, arriba y abajo de la imagen, en mm
CUERPO, INTERLINEA = 1.9, 1.3            # letra de los rótulos, mm
PASO, RALO = 1.1, 2.4                    # separación de los puntos, mm: contorno y guías
PX_MM = 12
# Muescas del marco vistas en la copia positiva (x a la derecha, y arriba, mm desde el centro).
MUESCAS = [(22, 24, 39.9, 41.2), (17, 19, 39.9, 41.2), (29.9, 31.2, -32, -30)]


class Placa:
    """Dónde cae cada dirección del mundo en la copia: mm desde el centro, x a la derecha, y arriba."""

    def __init__(self, acimut, inclinacion=0.0, shift=0.0):
        self.shift = shift
        self.F = d.vector(acimut, inclinacion)
        a = math.radians(acimut)
        self.R = np.array([math.cos(a), -math.sin(a), 0.0])
        self.U = np.cross(self.R, self.F)
        mx, my, mb = MARGEN
        self.ancho_hoja, self.alto_hoja = ANCHO+2*mx, ALTO+my+mb

    def proyectar(self, acimut, altura):
        v = d.vector(acimut, altura)
        c = float(v @ self.F)
        return None if c < .05 else (F*float(v @ self.R)/c, F*float(v @ self.U)/c - self.shift)

    def rayos(self, x, y):
        """Acimut y altura (grados) de puntos de la imagen; acepta arreglos."""
        x, y = np.asarray(x, float)[..., None], np.asarray(y, float)[..., None]
        v = self.F + x/F*self.R + (y+self.shift)/F*self.U
        v = v/np.linalg.norm(v, axis=-1, keepdims=True)
        return np.degrees(np.arctan2(v[..., 0], v[..., 1])) % 360, np.degrees(np.arcsin(v[..., 2]))

    def campo_vertical(self):
        return tuple(float(self.rayos(0, y)[1]) for y in (-ALTO/2, ALTO/2))

    def dentro(self, x, y, holgura=0.0):
        return abs(x) <= ANCHO/2+holgura and abs(y) <= ALTO/2+holgura

    def hoja(self, x, y):
        """De mm de imagen a mm de hoja (origen arriba a la izquierda)."""
        return MARGEN[0]+ANCHO/2+x, MARGEN[1]+ALTO/2-y

    def esquinas(self):
        return [self.hoja(sx*ANCHO/2, sy*ALTO/2) for sx in (-1, 1) for sy in (1, -1)]


# --- La propuesta: líneas y pedidos de rótulo, en mm de imagen ------------------------------------------
def propuesta(placa, t, terreno):
    """(líneas, rótulos, huecos). Línea: (paso, [(x, y)...]). Rótulo: (ancla, radio, [renglones])."""
    lineas, rotulos = [], []
    medio = math.degrees(math.atan(ANCHO/2/F))+5
    if abs(t["inclinacion"]) > 40:
        medio = 180.0
    az = t["acimut"]+np.arange(-medio, medio+.01, .25)
    ang, _, hasta = terreno.horizonte(t["lat"], t["lon"], t["ojo"], az, t["alcance_km"])
    sabido = hasta >= t["alcance_km"]-.2
    for ok, alturas, paso in ((sabido, ang, PASO), (np.ones_like(sabido), 0*ang, RALO)):
        tramo = []
        for a, al, s in zip(az, alturas, ok):
            p = placa.proyectar(a, al) if s else None
            if p and placa.dentro(*p):
                tramo.append(p)
            elif tramo:
                lineas.append((paso, tramo)); tramo = []
        if tramo:
            lineas.append((paso, tramo))
    # Rumbo en el borde de arriba, cada 10°.
    y1 = ALTO/2
    alto = placa.campo_vertical()[1]
    if abs(alto) < 80:
        for a in range(int((t["acimut"]-medio)//10*10), int(t["acimut"]+medio)+10, 10):
            p = placa.proyectar(a, alto)
            if p and abs(p[0]) < ANCHO/2-3:
                lineas.append((.55, [(p[0], y1), (p[0], y1-1.7)]))
                rotulos.append(((p[0], y1-3.9), None, [f"{a % 360}°"]))
    for c in t["cumbres"]:
        p = placa.proyectar(c["acimut"], c["altura"])
        if p and placa.dentro(*p, -1):
            (x, y), s = p, 1.25
            if c["visible"] and c["sabido"]:
                # La marca va por debajo de la cumbre: el cielo queda libre para la luna y el sol.
                lineas.append((.7, [(x-s, y-s*2.4), (x, y-s*.7), (x+s, y-s*2.4), (x-s, y-s*2.4)]))
                rotulos.append(((x, y-s*1.7), s*1.5, [c["nombre"], f"{num(c['km'])} km"]))
            else:
                rotulos.append(((x, y), .6, [c["nombre"], "detrás del cerro"]))
    for nombre in ("luna", "sol"):
        a = t[nombre]
        renglones = [a["fase"].split(", ")[-1], f"{num(a['iluminacion_pct'])} %"] if nombre == "luna" else ["sol"]
        estado = {"a la vista": None, "bajo tierra": f"{num(-a['altura'])}° bajo tierra",
                  "detrás del cerro": "detrás del cerro", "sin saber": "¿la tapa un cerro?" if nombre == "luna" else "¿lo tapa un cerro?"}[a["estado"]]
        p = placa.proyectar(a["acimut"], a["altura"])
        if p and placa.dentro(*p, -3):
            r = 2.6
            lineas.append((.8, [(p[0]+r*math.cos(k*math.pi/24), p[1]+r*math.sin(k*math.pi/24)) for k in range(49)]))
            if nombre == "luna" and 3 <= a["iluminacion_pct"] <= 97:
                lineas.append((.8, _terminador(p, r, a)))
            if nombre == "sol":
                for k in range(8):
                    c_, s_ = math.cos(k*math.pi/4), math.sin(k*math.pi/4)
                    lineas.append((.6, [(p[0]+1.4*r*c_, p[1]+1.4*r*s_), (p[0]+2*r*c_, p[1]+2*r*s_)]))
            rotulos.append((p, r*(2.1 if nombre == "sol" else 1.1), renglones+([estado] if estado else [])))
        else:
            _flecha(placa, t, a["acimut"], a["altura"], [renglones[0]]+([estado] if estado else []), lineas, rotulos)
    for material, o in t["origenes"].items():
        p = placa.proyectar(o["acimut"], 0)
        if p and placa.dentro(*p):
            lineas.append((RALO, [p, (p[0], max(p[1]-14, -ALTO/2+6))]))
            rotulos.append(((p[0], max(p[1]-14, -ALTO/2+6)), .6, [material, o["nombre"], f"{num(o['km'])} km"]))
        else:
            _flecha(placa, t, o["acimut"], 0, [material, o["nombre"]], lineas, rotulos)
    return lineas, rotulos, tramos(~sabido, az) if (~sabido).any() else []


def _terminador(p, r, a):
    i, chi = math.radians(a["angulo_de_fase"]), math.radians(a["limbo"])
    ux, uy = math.sin(chi), math.cos(chi)                                       # hacia el limbo iluminado
    pts = []
    for k in range(25):
        s = -math.pi/2+k*math.pi/24
        u, v = math.cos(s)*math.cos(i), math.sin(s)
        pts.append((p[0]+r*(u*ux-v*uy), p[1]+r*(u*uy+v*ux)))
    return pts


def _flecha(placa, t, acimut, altura, renglones, lineas, rotulos):
    """Algo fuera del cuadro: una flecha corta en el borde, hacia donde está."""
    dx = (acimut-t["acimut"]+180) % 360-180
    dy = altura-sum(placa.campo_vertical())/2
    n = math.hypot(dx, dy) or 1
    ux, uy = dx/n, dy/n
    k = min((ANCHO/2-1.5)/abs(ux) if ux else 1e9, (ALTO/2-7)/abs(uy) if uy else 1e9)
    x, y = ux*k, uy*k
    # Dos flechas no comparten lugar: la segunda busca el sitio libre más cercano sobre el borde.
    puestas = [q[1] for paso, q in lineas if paso == .6 and len(q) == 5]
    cerca = [q for _, linea in lineas for q in linea if abs(q[0]-x) < 6]
    libre = lambda v: all(math.hypot(q[0]-x, q[1]-v) >= 7.5 for q in puestas) and all(abs(q[1]-v) > 2.4 for q in cerca)
    y = min((v for v in np.arange(-ALTO/2+7, ALTO/2-6.9, .5) if libre(v)), key=lambda v: abs(v-y), default=y)
    s = 1.5
    cola, punta = (x-ux*4.5, y-uy*4.5), (x, y)
    ala = lambda sg: (x-ux*s+sg*uy*s*.8, y-uy*s-sg*ux*s*.8)
    lineas.append((.6, [cola, punta, ala(1), punta, ala(-1)]))
    rotulos.append((cola, .8, renglones+(["a tu espalda"] if abs(dx) > 90 else [])))


# --- Composición: cada rótulo busca un lugar libre ---------------------------------------------------------
def puntear(pts, paso):
    out, resto = [], 0.0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0)
        s = resto
        while L and s < L:
            out.append((x0+(x1-x0)*s/L, y0+(y1-y0)*s/L))
            s += paso
        resto = s-L
    return out


def componer(placa, lineas, rotulos):
    """Puntos y rótulos en mm de hoja. Ningún rótulo pisa puntos, cruces ni otro rótulo; el que no entra
    va a `sin_lugar`, y se escribe al pie en vez de encimarse."""
    fuente = ImageFont.truetype(str(LETRA), 200)
    ancho_letra = fuente.getlength("0")/200*CUERPO
    puntos = [placa.hoja(*q) for paso, pts in lineas for q in puntear(pts, paso)]
    res = .2
    nx, ny = round(placa.ancho_hoja/res), round(placa.alto_hoja/res)
    ocupado = np.zeros((ny, nx), bool)

    def marcar(x0, y0, x1, y1):
        ocupado[max(0, int(y0/res)):int(y1/res)+1, max(0, int(x0/res)):int(x1/res)+1] = True

    for x, y in puntos:
        marcar(x-.45, y-.45, x+.45, y+.45)
    for x, y in placa.esquinas():
        marcar(x-4.4, y-.6, x+4.4, y+.6); marcar(x-.6, y-4.4, x+.6, y+4.4); marcar(x-2, y-2, x+2, y+2)
    X0, Y0 = placa.hoja(-ANCHO/2+.8, ALTO/2-.8)
    X1, Y1 = placa.hoja(ANCHO/2-.8, -ALTO/2+.8)
    puestos, sin_lugar, guias = [], [], []

    def libre(x0, y0, x1, y1):
        return (x0 >= X0 and y0 >= Y0 and x1 <= X1 and y1 <= Y1 and
                not ocupado[int(y0/res):int(y1/res)+1, int(x0/res):int(x1/res)+1].any())

    for ancla, radio, renglones in rotulos:
        ax, ay = placa.hoja(*ancla)
        w = max(len(r) for r in renglones)*ancho_letra
        h = CUERPO*(.95+(len(renglones)-1)*INTERLINEA)
        opciones = []
        if radio is None:                                                            # rumbos: lugar fijo
            opciones.append((0, ax-w/2, ay-h/2, None))
        else:
            for extra in np.arange(.5, 24, .7):
                for k in range(24):
                    g = k*math.pi/12
                    ex, ey = math.cos(g), -math.sin(g)
                    # La caja se apoya en el anillo de radio `radio+extra` alrededor del símbolo.
                    s = min((w/2)/abs(ex) if abs(ex) > 1e-9 else 1e9, (h/2)/abs(ey) if abs(ey) > 1e-9 else 1e9)
                    q = radio+extra+s
                    cx, cy = ax+ex*q, ay+ey*q
                    preferencia = {6: 0, 5: .2, 7: .2, 0: .5, 12: .5, 18: .6}.get(k, .9)      # arriba, a los lados, abajo
                    opciones.append((extra+preferencia, cx-w/2, cy-h/2, (ex, ey, extra)))
            opciones.sort(key=lambda o: o[0])
        for _, x0, y0, guia in opciones:
            if not libre(x0-.3, y0-.3, x0+w+.3, y0+h+.3):
                continue
            tira = []
            if guia and guia[2] > 3:                                                   # lejos del símbolo: guía de puntos
                ex, ey, extra = guia
                tira = [(ax+ex*(radio+.8+.9*i), ay+ey*(radio+.8+.9*i)) for i in range(int((extra-1)/.9))]
                if any(c[0]-.5 <= gx <= c[2]+.5 and c[1]-.5 <= gy <= c[3]+.5 for c in puestos+[(x0, y0, x0+w, y0+h)]
                       for gx, gy in tira):
                    continue
            caja = (x0, y0, x0+w, y0+h)
            puestos.append(caja + (renglones,))
            marcar(*caja)
            guias += tira
            for gx, gy in tira:
                marcar(gx-.3, gy-.3, gx+.3, gy+.3)
            break
        else:
            sin_lugar.append(" · ".join(renglones))
    return dict(puntos=puntos+guias, rotulos=puestos, sin_lugar=sin_lugar)


def pie(t, placa, sin_lugar=()):
    f, h = t["ficha"], t["hora_local"]
    L = [f"Placa {f['placa']} · {h:%d-%m-%Y} · {h:%H:%M}" + (" · SIMULACIÓN" if f["simulacion"] else ""),
         f"{num(abs(t['lat']), 4)} {'S' if t['lat'] < 0 else 'N'}  {num(abs(t['lon']), 4)} {'O' if t['lon'] < 0 else 'E'} · "
         f"{num(t['elevacion'])} m · {num(t['acimut'])}° · shift {num(t['shift'], 1 if t['shift'] % 1 else 0)}",
         "Lo punteado es lo que la máquina supone.", "Raspa lo que no le creas."]
    return L + (["Fuera de lugar: " + "; ".join(sin_lugar)] if sin_lugar else [])


def _renglones(caja):
    x0, y0, x1, _, renglones = caja
    return [((x0+x1)/2, y0+CUERPO*(.78+i*INTERLINEA), r) for i, r in enumerate(renglones)]


def _pie_en_hoja(placa, lineas):
    y = MARGEN[1]+ALTO+8.5
    return [(MARGEN[0], y+i*3.1, linea) for i, linea in enumerate(lineas)]


# --- Salidas -----------------------------------------------------------------------------------------------
def svg(placa, c, lineas_pie):
    W, H, col = placa.ancho_hoja, placa.alto_hoja, "#%02x%02x%02x" % VIOLETA
    esc = lambda s: s.replace("&", "&amp;").replace("<", "&lt;")
    letra = base64.b64encode(LETRA.read_bytes()).decode()
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:g}mm" height="{H:g}mm" viewBox="0 0 {W:g} {H:g}">',
         f'<style>@font-face{{font-family:"DM Mono";src:url(data:font/ttf;base64,{letra})}}text{{font:{CUERPO}px "DM Mono",monospace}}</style>',
         f'<g id="puntos" fill="{col}">'] + [f'<circle cx="{x:.2f}" cy="{y:.2f}" r=".17"/>' for x, y in c["puntos"]]
    o.append(f'</g><g id="registro" fill="none" stroke="{col}" stroke-width=".2">')
    o += [f'<path d="M{x-4:g},{y:g}h8M{x:g},{y-4:g}v8"/><circle cx="{x:g}" cy="{y:g}" r="1.6"/>' for x, y in placa.esquinas()]
    o.append(f'</g><g id="texto" fill="{col}" text-anchor="middle">')
    o += [f'<text x="{x:.2f}" y="{y:.2f}">{esc(s)}</text>' for caja in c["rotulos"] for x, y, s in _renglones(caja)]
    o.append(f'</g><g fill="{col}">')
    o += [f'<text x="{x:.2f}" y="{y:.2f}">{esc(s)}</text>' for x, y, s in _pie_en_hoja(placa, lineas_pie)]
    return "\n".join(o+["</g></svg>"])


def svg_plotter(placa, c, lineas_pie, ruta):
    """Para plotter, con vpype: cada punto es un golpe de pluma y la letra es de un solo trazo (Hershey)."""
    import vpype as vp
    capas = {1: [np.array([x+1j*y, x+.05+1j*y]) for x, y in c["puntos"]], 2: [], 3: []}

    def escribir(x, y, s, donde):
        # Hershey no tiene tildes: se escribe la letra y se agrega la tilde como un trazo aparte.
        import unicodedata
        base = "".join(ch for ch in unicodedata.normalize("NFD", s.replace("·", "-").replace("°", " gr").replace("¿", ""))
                       if not unicodedata.combining(ch))
        lc = vp.text_line(base, "futural", size=CUERPO*.95, align=donde)
        lc.translate(x, y)
        capas[2].extend(list(lc))
    for caja in c["rotulos"]:
        for x, y, s in _renglones(caja):
            escribir(x, y, s, "center")
    for x, y, s in _pie_en_hoja(placa, lineas_pie):
        escribir(x, y, s, "left")
    for x, y in placa.esquinas():
        capas[3] += [np.array([x-4+1j*y, x+4+1j*y]), np.array([x+1j*(y-4), x+1j*(y+4)]),
                     x+1j*y+1.6*np.exp(1j*np.linspace(0, 2*np.pi, 25))]
    k, doc = 96/25.4, vp.Document()
    for n, (capa, nombre) in enumerate(zip(capas.values(), ("puntos", "texto", "registro")), 1):
        lc = vp.LineCollection(capa)
        lc.scale(k, k)
        doc.add(lc, layer_id=n)
        doc.layers[n].set_property(vp.METADATA_FIELD_NAME, nombre)
        doc.layers[n].set_property(vp.METADATA_FIELD_COLOR, vp.Color(*VIOLETA))
    with open(ruta, "w") as f:
        vp.write_svg(f, doc, page_size=(placa.ancho_hoja*k, placa.alto_hoja*k), source_string="Jayri")


def pdf(placa, c, lineas_pie, ruta):
    """A4 a escala 1:1 en violeta: la página 1 al derecho (calcar o perforar) y la 2 en espejo (transferir)."""
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen import canvas
    pdfmetrics.registerFont(TTFont("Mono", str(LETRA)))
    W, H = A4
    ox, oy = (210-placa.ancho_hoja)/2, 40
    P = lambda x, y: ((ox+x)*mm, H-(oy+y)*mm)
    cv = canvas.Canvas(str(ruta), pagesize=A4)
    cv.setTitle("Jayri · la propuesta de la máquina, a escala 1:1")
    for espejo, nota in ((False, "al derecho: para calcar o perforar"), (True, "en espejo: para transferir por contacto")):
        cv.setFillGray(.35)
        cv.setFont("Mono", 7)
        cv.drawString(20*mm, H-18*mm, f"Escala 1:1, {nota}. Imprimir al 100 %, sin ajustar a la página.")
        cv.drawString(20*mm, H-22*mm, "Esta barra tiene que medir 50 mm:")
        cv.setFillGray(0)
        cv.rect(72*mm, H-22*mm, 50*mm, .5*mm, stroke=0, fill=1)
        cv.saveState()
        if espejo:
            cv.translate(W, 0)
            cv.scale(-1, 1)
        cv.setFillColorRGB(*(v/255 for v in VIOLETA))
        cv.setStrokeColorRGB(*(v/255 for v in VIOLETA))
        for x, y in c["puntos"]:
            cv.circle(*P(x, y), .19*mm, stroke=0, fill=1)
        cv.setLineWidth(.2*mm)
        for x, y in placa.esquinas():
            cv.line(*P(x-4, y), *P(x+4, y)); cv.line(*P(x, y-4), *P(x, y+4)); cv.circle(*P(x, y), 1.6*mm, stroke=1, fill=0)
        cv.setFont("Mono", CUERPO/.352778)
        for caja in c["rotulos"]:
            for x, y, s in _renglones(caja):
                cv.drawCentredString(*P(x, y), s)
        for x, y, s in _pie_en_hoja(placa, lineas_pie):
            cv.drawString(*P(x, y), s)
        cv.restoreState()
        cv.showPage()
    cv.save()


def _registro(dib, placa, color, k):
    for x, y in placa.esquinas():
        dib.line([((x-4)*k, y*k), ((x+4)*k, y*k)], fill=color, width=round(.2*k))
        dib.line([(x*k, (y-4)*k), (x*k, (y+4)*k)], fill=color, width=round(.2*k))
        dib.ellipse([(x-1.6)*k, (y-1.6)*k, (x+1.6)*k, (y+1.6)*k], outline=color, width=round(.2*k))


def png_encima(placa, c, lineas_pie):
    """La propuesta sobre la capa opaca. Solo tiene dos colores: cera y tinta violeta."""
    k = PX_MM*2
    im = Image.new("RGB", (round(placa.ancho_hoja*k), round(placa.alto_hoja*k)), CERA)
    dib, f = ImageDraw.Draw(im), ImageFont.truetype(str(LETRA), round(CUERPO*k))
    for x, y in c["puntos"]:
        dib.ellipse([(x-.19)*k, (y-.19)*k, (x+.19)*k, (y+.19)*k], fill=VIOLETA)
    for caja in c["rotulos"]:
        for x, y, s in _renglones(caja):
            dib.text((x*k, y*k), s, fill=VIOLETA, font=f, anchor="ms")
    for x, y, s in _pie_en_hoja(placa, lineas_pie):
        dib.text((x*k, y*k), s, fill=VIOLETA, font=f, anchor="ls")
    _registro(dib, placa, VIOLETA, k)
    return im.resize((im.width//2, im.height//2), Image.LANCZOS)


def png_abajo(placa, imagen=None, rotulo=""):
    """La copia de contacto montada en la placa. `imagen`: 60 × 80 mm en grises (0–1), o None si todavía falta."""
    k = PX_MM
    im = Image.new("RGB", (round(placa.ancho_hoja*k), round(placa.alto_hoja*k)), (244, 242, 236))
    dib = ImageDraw.Draw(im)
    x0, y0 = placa.hoja(-ANCHO/2, ALTO/2)
    if imagen is None:
        dib.rectangle([x0*k, y0*k, (x0+ANCHO)*k, (y0+ALTO)*k], outline=(196, 191, 180), width=2)
        dib.text(((x0+ANCHO/2)*k, (y0+ALTO/2)*k), "falta la copia de plata", fill=(150, 146, 137),
                 font=ImageFont.truetype(str(LETRA), round(2.4*k)), anchor="mm")
    else:
        g = Image.fromarray((np.clip(imagen, 0, 1)*255).astype(np.uint8)).resize((round(ANCHO*k), round(ALTO*k)))
        # El borde del negativo no recibe luz: en la copia sale negro, salvo donde las muescas la dejan pasar.
        dib.rectangle([(x0-1.5)*k, (y0-2)*k, (x0+ANCHO+1.5)*k, (y0+ALTO+2)*k], fill=(18, 18, 18))
        for mx0, mx1, my0, my1 in MUESCAS:
            (a, b), (c_, e) = placa.hoja(mx0, my1), placa.hoja(mx1, my0)
            px = min(max(round((mx0+mx1)/2*k+g.width/2), 0), g.width-1)
            py = min(max(round(g.height/2-(my0+my1)/2*k), 0), g.height-1)
            tono = g.getpixel((px, py))
            dib.rectangle([a*k, b*k, c_*k, e*k], fill=(tono,)*3)
        im.paste(g.convert("RGB"), (round(x0*k), round(y0*k)))
    _registro(dib, placa, (90, 88, 84), k)
    if rotulo:
        dib.text((MARGEN[0]*k, (MARGEN[1]+ALTO+8.5)*k), rotulo, fill=(90, 88, 84),
                 font=ImageFont.truetype(str(LETRA), round(CUERPO*k)), anchor="ls")
    return im


def _difuminar(a, sigma):
    n = math.ceil(3*sigma)
    g = np.exp(-np.arange(-n, n+1)**2/(2*sigma**2))
    g /= g.sum()
    for eje in (0, 1):
        b = np.pad(a, [(n, n) if e == eje else (0, 0) for e in (0, 1)], mode="edge")
        a = sum(w*np.take(b, np.arange(i, i+a.shape[eje]), axis=eje) for i, w in enumerate(g))
    return a


# --- Una copia de plata simulada -------------------------------------------------------------------------------
def simular_plata(placa, t, terreno, semilla=0):
    """Lo que daría el estenopo si solo hubiera cielo y terreno: ni ciudad, ni nubes, ni árboles.

    Papel sensible al azul: cielo claro, lejanía velada y nieve blanca. Lleva la caída de luz cos⁴ y la mancha
    del estenopo. Sirve para probar el flujo; no es una predicción de la foto ni una medición."""
    k = PX_MM
    x, y = np.meshgrid((np.arange(ANCHO*k)+.5)/k-ANCHO/2, ALTO/2-(np.arange(ALTO*k)+.5)/k)
    az, al = placa.rayos(x, y)
    todos = t["inclinacion"] < -40
    rel = (az-t["acimut"]+180) % 360-180
    borde = 180.0 if todos else float(np.abs(rel).max())+.3
    ejes = np.arange(-borde, borde+.05, .1)
    ang, dist, cota = terreno.perfil(t["lat"], t["lon"], t["ojo"], t["acimut"]+ejes, t["alcance_km"])
    ang = np.where(np.isnan(ang), -90, ang)
    techo = np.maximum.accumulate(ang, axis=1)
    fila = np.clip(np.round((rel+borde)/.1).astype(int), 0, len(ejes)-1)
    golpe = np.full(x.shape, -1)
    for i in np.unique(fila):
        m = fila == i
        j = np.searchsorted(techo[i], al[m])
        golpe[m] = np.where(j < len(dist), j, -1)
    # Luz del terreno: pendiente hacia el sol más luz del cielo.
    sol = d.vector(t["sol"]["acimut"], max(t["sol"]["altura"], -90))
    dia = max(0.0, math.sin(math.radians(t["sol"]["altura"])))
    difusa = .01+.99*min(1, max(0, (t["sol"]["altura"]+12)/20))
    dd = np.gradient(dist)*1000
    pend_r = np.gradient(cota, axis=1)/dd
    pend_t = np.gradient(cota, axis=0)/(np.radians(.1)*np.maximum(dist, .15)*1000)
    a = np.radians(t["acimut"]+ejes)[:, None]
    nx = -(pend_r*np.sin(a)+pend_t*np.cos(a))
    ny = -(pend_r*np.cos(a)-pend_t*np.sin(a))
    n = np.sqrt(nx**2+ny**2+1)
    directa = np.clip((nx*sol[0]+ny*sol[1]+sol[2])/n, 0, 1) if t["sol"]["altura"] > 0 else 0*n
    nieve = np.clip((np.nan_to_num(cota)-5000)/250, 0, 1)
    suelo = (.10+.5*nieve)*(1.5*directa*(dia > 0)+.35*difusa)
    lejos = np.exp(-dist/45)[None, :]
    velo = .62*difusa
    tierra = suelo*lejos+velo*(1-lejos)*.9
    clar = np.cos(np.radians(np.clip(al, 0, 90)))
    cielo = difusa*(.62+.25*clar**3)
    im = np.where(golpe >= 0, tierra[fila, np.maximum(golpe, 0)], cielo)
    for nombre, brillo in (("sol", 30.0), ("luna", .25+1.2*(t["sol"]["altura"] < 2))):
        c = t[nombre]
        p = placa.proyectar(c["acimut"], c["altura"])
        if p and c["estado"] == "a la vista":
            radio = .27*math.pi/180*F
            im = im+brillo*((x-p[0])**2+(y-p[1])**2 < radio**2)*(golpe < 0)
    im = _difuminar(np.clip(im, 0, 4), .16*k)
    caida = (F/np.sqrt(F*F+x*x+(y+placa.shift)**2))**4
    im = im*caida
    im = im/max(np.percentile(im, 97), .12)                            # sin luz no hay imagen
    im = np.clip(im, 0, 1)**.8
    im = .04+.9*(3*im**2-2*im**3)                                    # curva de papel: sombras cerradas, blancos tapados
    rng = np.random.default_rng(semilla)
    grano = _difuminar(rng.standard_normal(x.shape), .9)
    return np.clip(im+.035*grano, 0, 1)
