"""Tratamiento de imagen y piezas de maqueta para el cuaderno. Medidas en milímetros sobre un pliego de 360 × 235."""
import hashlib, html, json, random
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pyphen, requests
from PIL import Image, ImageFilter

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CACHE = AQUI / "_cache"
Image.MAX_IMAGE_PIXELS = None
TINTA, PAPEL = np.array([17, 16, 14.]), np.array([235, 230, 216.])
FACSIMILES = {
    "bandelier": "https://archive.org/download/islandsoftiticac00band_0/page/n623.jpg",
    "nasmyth": "https://archive.org/download/consideredasmoon00nasmrich/page/n62.jpg",
    "conway": "https://archive.org/download/bolivianandesrec1901conw/page/n133.jpg",
    "barba": "https://archive.org/download/b30524738/page/n42.jpg",
}
CAT = {p["n"]: p for p in json.loads((RAIZ / "catalogo.json").read_text(encoding="utf-8"))["seleccion"]}
_tareas = {}


def fuente(ref):
    """7 → imagen de la pieza 7; '6b' → archivo con sufijo b; 'fac:nasmyth' → página facsimilar."""
    if isinstance(ref, str) and ref.startswith("fac:"):
        f = CACHE / "fac" / (ref[4:] + ".jpg")
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            r = requests.get(FACSIMILES[ref[4:]], timeout=90, headers={"User-Agent": "visual-curation-script/1.0 (python-requests)"})
            r.raise_for_status(); f.write_bytes(r.content)
        return f
    n, suf = (ref, "") if isinstance(ref, int) else (int(ref[:-1]), ref[-1])
    return next(RAIZ / a["archivo"] for a in CAT[n]["archivos"] if not suf or a["archivo"].endswith(f"_{suf}.jpg"))


def _borroso(a, r):
    return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(r)), float) / 255


def _tratar(ref, w, h, salida, crop, foco, dpi, lo, hi, gamma, curva, blur, halo, grano, plano, invertir, rot, espejo):
    im = Image.open(fuente(ref))
    px = int(w / 25.4 * dpi), int(h / 25.4 * dpi)
    W, H = im.size
    if im.format == "JPEG" and crop:            # evita decodificar a tamaño completo cuando sobra resolución
        esc = max(px) / max((crop[2] - crop[0]) * W, (crop[3] - crop[1]) * H)
        if esc < .5:
            im.draft("L", (int(W * esc * 1.3), int(H * esc * 1.3)))
    im = im.convert("L"); W, H = im.size
    if rot:
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC); W, H = im.size
    c = crop or (0, 0, 1, 1)
    x0, y0, x1, y1 = c[0] * W, c[1] * H, c[2] * W, c[3] * H
    cw, ch, ar = x1 - x0, y1 - y0, w / h        # encuadre tipo «cover» dentro del recorte
    if cw / ch > ar:
        n = ch * ar; x0 += (cw - n) * foco[0]; x1 = x0 + n
    else:
        n = cw / ar; y0 += (ch - n) * foco[1]; y1 = y0 + n
    im = im.resize(px, Image.LANCZOS, box=(x0, y0, x1, y1))
    g = np.asarray(im, float) / 255
    if plano:                                   # aplana el papel: el fondo de la página pasa a ser el papel del cuaderno
        chico = im.resize((max(1, px[0] // 8), max(1, px[1] // 8))).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(14))
        g = np.clip(g / np.maximum(np.asarray(chico.resize(px, Image.BICUBIC), float) / 255, .12), 0, 1)
    if blur:
        g = _borroso(g, blur)
    if isinstance(lo, str):
        a, b = np.percentile(g, float(lo)), np.percentile(g, float(hi))
    else:
        a, b = lo, hi
    g = np.clip((g - a) / max(b - a, 1e-3), 0, 1) ** gamma
    if invertir:
        g = 1 - g
    if curva:
        s = 1 / (1 + np.exp(-curva * (g - .5))); e = 1 / (1 + np.exp(curva * .5)); g = (s - e) / (1 - 2 * e)
    if halo:
        g = 1 - (1 - g) * (1 - halo * _borroso(g, px[0] / 45))
    if espejo:
        g = g[:, ::-1]
    if grano:
        rng = np.random.default_rng(7)
        r = np.asarray(Image.fromarray(np.uint8(np.clip(rng.normal(128, 52, g.shape), 0, 255))).filter(ImageFilter.GaussianBlur(.62)), float) / 255 - .5
        g = np.clip(g + r * grano * (0.35 + 1.5 * g * (1 - g) * 2), 0, 1)
    out = TINTA + (PAPEL - TINTA) * g[..., None]
    Image.fromarray(np.uint8(np.clip(out + .5, 0, 255))).save(salida, quality=80, subsampling=0 if plano else 2)


def img(ref, x, y, w, h, crop=None, foco=(.5, .5), dpi=190, lo="1", hi="99", gamma=1., curva=5., blur=0, halo=0, grano=.55, plano=False,
        invertir=False, rot=0, espejo=False, z=1, estilo=""):
    a = (ref, w, h, crop, foco, dpi, lo, hi, gamma, curva, blur, halo, grano, plano, invertir, rot, espejo)
    s = CACHE / (hashlib.sha1(repr(a).encode()).hexdigest()[:16] + ".jpg")
    if not s.exists():
        _tareas[s] = (ref, w, h, s, crop, foco, dpi, lo, hi, gamma, curva, blur, halo, grano, plano, invertir, rot, espejo)
    return f'<img src="_cache/{s.name}" data-ref="{ref}" alt="" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm;z-index:{z};{estilo}">'


def facsimil(ref, x, y, w, h, crop, **k):
    return img(ref, x, y, w, h, crop, **{**dict(plano=True, lo=.32, hi=.86, curva=0, grano=.06, gamma=1.15, dpi=230), **k})


def revelar():
    """Procesa en paralelo las imágenes pendientes."""
    CACHE.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(lambda t: _tratar(*t), _tareas.values()))
    print(f"{len(_tareas)} imágenes reveladas"); _tareas.clear()


# ------------------------------------------------------------ texto
_dic = pyphen.Pyphen(lang="es", left=2, right=3)


def guiones(t):
    """Guiones discretos en palabras largas; respeta las etiquetas HTML."""
    salida, dentro, palabra = [], False, ""
    def suelta():
        nonlocal palabra
        if palabra:
            salida.append(_dic.inserted(palabra, "\u00ad") if len(palabra) > 5 else palabra); palabra = ""
    for c in t:
        if c == "<": suelta(); dentro = True
        if dentro:
            salida.append(c)
            if c == ">": dentro = False
        elif c.isalpha(): palabra += c
        else: suelta(); salida.append(c)
    suelta()
    return "".join(salida)


def caja(clase, x, y, w, contenido, h=None, z=5, estilo=""):
    alto = f"height:{h}mm;" if h else ""
    return f'<div class="{clase}" style="left:{x}mm;top:{y}mm;width:{w}mm;{alto}z-index:{z};{estilo}">{contenido}</div>'


def parrafos(*ps):
    return "".join(f"<p>{guiones(p)}</p>" for p in ps)


def punto(t):
    """Cierra con punto sin duplicar el de una abreviatura (a. C.)."""
    t = html.escape(t)
    return t if t.endswith(".") else t + "."


def meta(n):
    p = CAT[n]
    return (f'<span class="n">{n}</span> <b>{html.escape(p["titulo"])}</b><br>{punto(p["autoria"])} {punto(p["fecha"])}<br>'
            f'{punto(p["repositorio"])} {punto(p["licencia"]["nombre"])}')


def ficha(n, x, y, w, clase="", nota=None, z=6, estilo=""):
    return caja("ficha " + clase, x, y, w, f'<div class="meta">{meta(n)}</div><p>{guiones(nota or CAT[n]["nota"])}</p>', z=z, estilo=estilo)


def cabeza(folio, izq="Aguadepiedra", der="Caput lupinum", clase=""):
    return (f'<div class="cab {clase}" style="left:16mm;top:9mm;width:150mm"><span>{folio}</span><i>{izq}</i><span></span></div>'
            f'<div class="cab {clase}" style="left:194mm;top:9mm;width:150mm"><span></span><i>{der}</i><span>{folio + 1}</span></div>')


def mano(x, y, texto, pt=13, giro=-2, clase="", w=None, z=20):
    a = f"width:{w}mm;white-space:normal;" if w else ""
    return f'<div class="mano {clase}" style="left:{x}mm;top:{y}mm;font-size:{pt}pt;transform:rotate({giro}deg);z-index:{z};{a}">{texto}</div>'


def _tembloroso(pts, paso=5, amp=.28, semilla=0):
    r = random.Random(repr(pts) + str(semilla)); q = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        d = max(((bx - ax) ** 2 + (by - ay) ** 2) ** .5, .01); n = max(2, int(d / paso))
        for i in range(n):
            t = i / n; q.append((ax + (bx - ax) * t + r.gauss(0, amp), ay + (by - ay) * t + r.gauss(0, amp)))
    q.append(pts[-1])
    s = f"M{q[0][0]:.2f} {q[0][1]:.2f}"
    for i in range(1, len(q) - 1):
        mx, my = (q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2
        s += f"Q{q[i][0]:.2f} {q[i][1]:.2f} {mx:.2f} {my:.2f}"
    return s + f"L{q[-1][0]:.2f} {q[-1][1]:.2f}"


def trazo(*lineas, clase="", grosor=.42, amp=.28, z=15, paso=5):
    """Líneas de lápiz: cada una es una lista de puntos en mm."""
    ds = "".join(f'<path d="{_tembloroso(l, paso, amp, i)}"/>' for i, l in enumerate(lineas))
    return f'<svg class="lapiz {clase}" viewBox="0 0 360 235" style="z-index:{z};stroke-width:{grosor}">{ds}</svg>'


def marco(x, y, w, h, **k):
    return trazo([(x + 1, y), (x + w, y - .6)], [(x + w - .4, y - 1.4), (x + w, y + h)], [(x + w + 1.2, y + h - .5), (x, y + h)], [(x, y + h + 1.2), (x + .4, y - 1)], **k)


def circulo(cx, cy, rx, ry, vueltas=1.12, fase=-2.2, **k):
    n = 46
    pts = [(cx + rx * (1 + .035 * i / n) * np.cos(fase + 6.2832 * vueltas * i / n), cy + ry * (1 + .05 * i / n) * np.sin(fase + 6.2832 * vueltas * i / n)) for i in range(n + 1)]
    return trazo([(float(a), float(b)) for a, b in pts], paso=50, amp=.12, **k)


def pliego(*partes, clase="", ident=""):
    return f'<section class="pliego {clase}" id="{ident}">{"".join(partes)}</section>'
