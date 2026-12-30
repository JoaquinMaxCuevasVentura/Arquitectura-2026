#!/usr/bin/env python3
"""Compone ensayo.html a partir de ../quedarse-piedra.md. Usa el motor del cuaderno."""
import ast, html, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
CUAD = RAIZ / "cuaderno" / "fuente"
sys.path.insert(0, str(CUAD))
import motor
from motor import *

AQUI = Path(__file__).resolve().parent      # motor.py define su propio AQUI
motor.CACHE = AQUI / "_cache"
CAT.update({p["n"]: p for p in json.loads((AQUI.parent / "laminas.json").read_text(encoding="utf-8"))})
IA = "https://archive.org/download/{}/page/n{}.jpg"
PAGINAS = {  # páginas de libros reproducidas: ítem, hoja, referencia, derechos
    "garcilaso": ("A1100867", 95, "Garcilaso, <i>Comentarios reales</i>, 1609, f. 48v", "Public Domain Mark 1.0"),
    "markham127": ("narrativesrites00moligoog", 160, "Ávila, en Markham, 1873, p. 127", "Sin copyright (NOT_IN_COPYRIGHT en Internet Archive)"),
    "markham147": ("narrativesrites00moligoog", 176, "Ávila, en Markham, 1873, p. 147", "Sin copyright (NOT_IN_COPYRIGHT en Internet Archive)"),
    "nordenskiold": ("nordenskiold_1915_forskningar", 70, "Nordenskiöld, <i>Forskningar och äventyr</i>, 1915, p. 63", "Public Domain Mark 1.0"),
    "orbigny": ("voyagedanslamr3121844orbi", 225, "D'Orbigny, <i>Voyage</i>, t. III, p. 212", "Sin copyright vigente (BHL)"),
    "bertonio": ("vocabulariodela03bertgoog", 138, "Bertonio, <i>Vocabulario</i>, 2.ª parte, facsímil de 1879, p. 130", "Sin copyright (NOT_IN_COPYRIGHT en Internet Archive)"),
}
FACSIMILES.update({k: IA.format(a, n) for k, (a, n, *_) in PAGINAS.items()})
usadas = []
_img = motor.img


def img(ref, *a, **k):
    if ref not in usadas:
        usadas.append(ref)
    return _img(ref, *a, **k)


def fac(ref, x, y, w, h, crop, **k):
    return img("fac:" + ref, x, y, w, h, crop, **{**dict(plano=True, lo=.32, hi=.86, curva=0, grano=.06, gamma=1.15, dpi=230), **k})


# ------------------------------------------------------------ texto
def cursiva(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\[([^]]+)]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<i>\1</i>", re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t))


MD = (AQUI.parent / "quedarse-piedra.md").read_text(encoding="utf-8")
SEC = {s.split("\n", 1)[0].strip(): s.split("\n", 1)[1].strip() for s in re.split(r"^## ", MD, flags=re.M)[1:]}
E = next(ast.literal_eval(n.value) for n in ast.parse((CUAD / "cuaderno.py").read_text(encoding="utf-8")).body
         if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "E")
assert all(v in SEC["Aguadepiedra"] for est in E for v in est), "el poema del ensayo no coincide con el del cuaderno"
CAPS = [k for k in SEC if re.match(r"[IVX]+\. ", k)]
RESTOS = {}


def bloques(clave, saltar_lista=False):
    o = []
    for b in re.split(r"\n\s*\n", SEC[clave]):
        if b.startswith("> "):
            RESTOS[clave] = [x[2:] for x in b.split("\n")]
            o.append('<div class="resto">' + "<br>".join(RESTOS[clave]) + "</div>")
        elif b.startswith("*Fuentes:*"):
            o.append(f'<div class="fuentes">{cursiva(b.replace("*Fuentes:* ", ""))}</div>')
        elif b.startswith("- "):
            if not saltar_lista:
                o.append('<div class="lista">' + "".join(f"<div>{cursiva(x[2:])}</div>" for x in b.split("\n")) + "</div>")
        elif re.fullmatch(r"\*[^*]+ / [^*]+\*", b):
            o.append('<p class="cancion">' + cursiva(b).replace(" / ", "<br>") + "</p>")
        else:
            t = guiones(cursiva(b)).rsplit(" ", 1)      # la última palabra del párrafo no se parte
            o.append("<p>" + " ".join(t[:-1] + [t[-1].replace("\u00ad", "").replace("&shy;", "")]) + "</p>")
    return o


def texto(bl, x=44, y=30, w=272, h=184, una=False):
    return caja("texto" + (" una" if una else ""), x, y, w, "".join(bl), h=h)


P, SUMARIO, folio = [], [], [0]


def paso():
    folio[0] += 2
    return folio[0]


def cab(der="", clase="", izq="Quedarse piedra"):
    return cabeza(paso(), izq, der, clase)


def titulo(clave, x, y, clase="", w=150, num=True):
    n, t = clave.split(". ")
    SUMARIO.append((n, t, folio[0]))
    return (caja("capnum " + clase, x, y, 40, n) if num else "") + caja("cap " + clase, x - .8, y + 8, w, t)


def cab_der(der):
    """Cabecera solo en la página derecha, cuando la izquierda es una imagen a sangre."""
    return caja("cab", 194, 9, 150, f"<span></span><i>{der}</i><span>{paso() + 1}</span>")


def margen(*refs, lado="iz"):
    """Pies de las láminas en el margen exterior: identifican lo que se acaba de ver."""
    t = "".join(f'<p><b>{r}.</b> {CORTO[r]}</p>' if isinstance(r, int) else f"<p>{PAGINAS[r][2]}</p>" for r in refs)
    return caja("dato margen", 13 if lado == "iz" else 322, 0, 25, t, estilo="top:auto;bottom:21mm")


CORTO = {15: "Eclipse de sol, isla Caroline, 1883", 28: "Botella con cabeza de zorro, arte moche, 500–800", 34: "El Titicaca desde la isla de la Luna, c. 1915",
         35: "La Paz, c. 1915", 37: "Medias lunas de Cahuapi", 38: "Balsa en el Titicaca, antes de 1928", 39: "Guaman Poma, 1615, p. 161",
         40: "Guaman Poma, 1615, p. 897", 41: "Paso del río San Mateo, camino de Cochabamba a Moxos", 42: "Estrecho de Tiquina"}


# ------------------------------------------------------------ cubierta
P.append(pliego(
    fac("nordenskiold", 8, 38, 344, 103.2, (.168, .085, .772, .395), rot=90, lo=.12, hi=.8, grano=.12, dpi=200),
    caja("cap", 195, 164, 156, "Quedarse<br>piedra", estilo="font-size:56pt;line-height:53pt"),
    caja("dato", 196.5, 210, 100, "Investigación para un poema<br>que todavía no existe"),
    caja("dato", 14, 210, 96, "Media luna de arenisca roja, 65 cm.<br>Cahuapi, Bolivia. Nordenskiöld, 1915"),
    ident="cubierta"))

# ------------------------------------------------------------ sumario y arranque
c = cab("Antes")
P.append(pliego(c, "{SUMARIO}",
    caja("cap", 211.2, 26, 130, "Antes"),
    texto(bloques("Antes"), x=212, y=52, w=104, h=160, una=True), ident="antes"))

# ------------------------------------------------------------ I
c1 = CAPS[0]; f = cab("", "")
P.append(pliego(
    fac("garcilaso", 0, 0, 180, 235, (.505, .455, .93, .857), lo=.30, hi=.88),
    trazo([(9, 40.6), (171, 41)], [(9, 52.8), (172, 53)], [(9, 64.8), (62, 65)], grosor=.75),
    caja("negra", 180, 0, 180, "", h=235, z=1),
    img(15, 180, 0, 180, 235, (.18, .06, .86, .70), foco=(.45, .4), lo="1", hi="99.5", gamma=1.2, curva=6, grano=.8, dpi=170, z=2),
    titulo(c1, 196, 20, "claro"), ident="I"))
P.append(pliego(cab("Ruido"), margen("garcilaso", 15), texto(bloques(c1)), ident="I-texto"))

# ------------------------------------------------------------ II
c2 = CAPS[1]; paso()
P.append(pliego(
    img(28, 0, 0, 180, 235, None, foco=(.5, .3), lo="1", hi="99", gamma=1.1, curva=6, grano=.8, dpi=190),
    titulo(c2, 212, 30),
    fac("markham127", 212, 116, 132, 75.5, (.128, .5895, .652, .807)),
    trazo([(207.5, 151), (206.3, 162), (207.8, 172)], grosor=.8),
    ident="II"))
P.append(pliego(cab("Harapos"), margen(28, "markham127"), texto(bloques(c2)), ident="II-texto"))

# ------------------------------------------------------------ III
c3 = CAPS[2]; paso()
filas = [re.match(r"- \*\*(.+?)\.?\*\* (.+)", x).groups() for x in SEC[c3].split("\n") if x.startswith("- ")]
P.append(pliego(
    titulo(c3, 16, 20, "claro"),
    caja("inv claro", 122, 24, 222, "".join(f"<div><b style='font-weight:400'>{a}</b><span>{b}</span></div>" for a, b in filas)),
    clase="negro", ident="III"))
b3 = bloques(c3, True)
P.append(pliego(cab_der("Inventario"), fac("nordenskiold", 0, 0, 180, 235, (.0, .03, 1, .815)),
    texto(b3[:3], x=212, w=104, una=True), ident="III-texto"))
P.append(pliego(cab(der="", izq="Quedarse piedra").replace(f"<span>{folio[0] + 1}</span>", ""), margen("nordenskiold", 37), texto(b3[3:], w=104, una=True),
    img(37, 180, 0, 180, 235, (.0, .0, .50, .735), foco=(0, .5), lo="1", hi="97", gamma=1.05, curva=4, blur=.5, grano=.8, dpi=160), ident="III-texto2"))

# ------------------------------------------------------------ IV
c4 = CAPS[3]; paso()
P.append(pliego(
    img(42, 0, 0, 360, 235, (.076, .118, .933, .742), foco=(.5, 1), rot=-90, lo="1", hi="99.5", gamma=1.05, curva=4, grano=.5, dpi=200),
    titulo(c4, 212, 26), ident="IV"))
P.append(pliego(cab("Deudas"), margen(42), texto(bloques(c4)), ident="IV-texto"))

# ------------------------------------------------------------ V
c5 = CAPS[4]; paso()
P.append(pliego(
    img(41, 0, 0, 360, 235, (.068, .462, .926, .862), foco=(.5, 1), lo="1", hi="99.5", gamma=1.05, curva=5, grano=.5, dpi=200),
    caja("velo", 0, 0, 190, "", h=90, z=2), titulo(c5, 16, 24, "claro"), ident="V"))
b5 = bloques(c5)
P.append(pliego(cab_der("Agua de piedra"),
    img(39, 0, 0, 180, 235, (.105, .03, .965, .985), foco=(.5, 1), lo=.2, hi=.86, gamma=1.05, curva=3, grano=.35, dpi=190),
    texto(b5[:3], x=212, w=104, una=True), ident="V-texto"))
P.append(pliego(cab("Agua de piedra"), margen(41, 39), texto(b5[3:]), ident="V-texto2"))

# ------------------------------------------------------------ VI
c6 = CAPS[5]; paso()
P.append(pliego(
    img(40, 0, 0, 180, 235, (.12, .03, .985, .985), foco=(.4, 0), lo=.2, hi=.86, gamma=1.05, curva=3, grano=.35, dpi=190),
    titulo(c6, 212, 26),
    img(35, 180, 150, 180, 85, (.502, .22, .745, .955), foco=(.3, 1), lo="1", hi="99", gamma=1.1, curva=5, grano=.6),
    ident="VI"))
P.append(pliego(cab("Mirar"), margen(40, 35), texto(bloques(c6)), ident="VI-texto"))
paso()
P.append(pliego(
    img(34, 0, 14, 360, 40, (.008, .035, .992, .955), lo="1", hi="99", gamma=1.1, curva=4, grano=.4, dpi=200),
    img(34, 0, 60, 360, 175, (.919, .40, .986, .82), foco=(.5, .55), lo="1", hi="99", gamma=1.05, curva=5, blur=1.1, grano=1., dpi=150),
    marco(333, 29, 24.5, 18.5, clase="tiza", grosor=.5), clase="negro", ident="VI-gente"))

# ------------------------------------------------------------ VII
c7 = CAPS[6]; paso()
P.append(pliego(
    fac("orbigny", 0, 0, 360, 152, (.235, .503, .735, .65), foco=(0, .5), invertir=True, lo=.35, hi=.9),
    titulo(c7, 16, 178, "claro"),
    ident="VII", clase="negro"))
P.append(pliego(cab("Acompañar"), margen(34, "orbigny"), texto(bloques(c7)), ident="VII-texto"))

# ------------------------------------------------------------ VIII
c8 = CAPS[7]; paso()
P.append(pliego(
    fac("bertonio", 0, 0, 360, 235, (.15, .58, .985, .932), foco=(.5, 1)),
    caja("capnum", 292, 219.5, 20, "VIII"),
    ident="VIII"))
SUMARIO.append((*c8.split(". "), folio[0]))
P.append(pliego(cab("Hihua-"), margen("bertonio"), texto(bloques(c8)), ident="VIII-texto"))

# ------------------------------------------------------------ IX
c9 = CAPS[8]; paso()
P.append(pliego(
    img(38, 0, 0, 360, 235, (.0, .0, .94, .96), foco=(.3, .75), lo="1", hi="99.3", gamma=1.1, curva=4.5, blur=.6, grano=.95, dpi=150),
    titulo(c9, 280, 22), ident="IX"))
P.append(pliego(cab("Quedarse"), margen(38), texto(bloques(c9)), ident="IX-texto"))
paso()
P.append(pliego(fac("markham147", 0, 84, 360, 62, (.33, .474, .74, .53), foco=(.5, .5)), ident="corte"))

# ------------------------------------------------------------ restos
R = [r for c in CAPS for r in RESTOS[c]]
paso()
P.append(pliego("{RESTOS}", clase="negro", ident="restos"))

# ------------------------------------------------------------ poema
paso()
V = lambda k: "<div>" + "".join(f"<p>{html.escape(v)}</p>" for v in E[k]) + "</div>"
P.append(pliego(
    caja("cap", 43.2, 96, 130, "Aguadepiedra", estilo="font-size:44pt;line-height:44pt"),
    caja("num", 44, 114, 104, "<i>Caput lupinum</i>", estilo="text-align:left"),
    caja("dato", 44, 206, 104, "Joaquin Max Cuevas Ventura", estilo="font-size:8.6pt"),
    caja("versos", 194, 26, 154, "".join(map(V, range(8)))),
    ident="poema"))

# ------------------------------------------------------------ nota y fuentes
def lista(clave):
    return "".join(f"<div>{cursiva(x[2:])}</div>" for x in SEC[clave].split("\n") if x.startswith("- "))


P.append(pliego(cab("Fuentes", izq="Nota"),
    caja("cuerpo nota", 44, 30, 104, "".join(f"<p>{guiones(cursiva(b))}</p>" for b in re.split(r"\n\s*\n", SEC["Nota"])), estilo="font-size:10.8pt;line-height:15.4pt"),
    caja("bib", 194, 28, 150, lista("Fuentes")), ident="nota")); FIN = folio[0]


def lam(n):
    p = CAT[n]
    p = {**p, "fecha": p["fecha"].replace("antes", "Antes", 1)}
    return (f'<div><b>{n}. {html.escape(p["titulo"])}</b><br>{punto(p["autoria"])} {punto(p["fecha"])} {punto(p["repositorio"])}<br>'
            f'<a href="{p["url"]}">Obra original</a> · {html.escape(p["licencia"]["nombre"])}, nivel {p["licencia"]["nivel"]}</div>')


nums = sorted(r for r in usadas if isinstance(r, int))
pags = [r[4:] for r in usadas if isinstance(r, str)]
P.append(pliego(cab("Derechos", izq="Láminas"),
    caja("lams", 16, 28, 150, "".join(map(lam, nums)) + "".join(
        f'<div><b>{PAGINAS[k][2]}</b><br><a href="https://archive.org/details/{PAGINAS[k][0]}">{PAGINAS[k][0]}</a> · {PAGINAS[k][3]}</div>' for k in pags)),
    caja("cuerpo nota", 212, 28, 104, "".join(f"<p>{guiones(x)}</p>" for x in (
        "La numeración de las láminas continúa la del cuaderno de investigación: de la 33 en adelante son nuevas.",
        "Nivel A: licencia o marca explícita. Nivel B: la institución declara que no conoce restricciones o que no hay copyright vigente; no es una licencia.",
        "Las imágenes están recortadas, pasadas a una tinta y granuladas. Los archivos sin intervenir están en las carpetas <i>laminas</i> e <i>imagenes</i>.",
        "De las fuentes que no declaran sus derechos se citan frases y no se reproduce ninguna página.",
        "Compuesto en Old Standard, Archivo y Nothing You Could Do.")), estilo="font-size:10.8pt;line-height:15.4pt"),
    ident="laminas"))

# ------------------------------------------------------------ sumario y restos
RES = [(26, 20, 24, -3), (118, 14, 18, 1.5), (214, 30, 23, -1), (40, 52, 19, 2), (150, 48, 20, -2), (292, 66, 19, 1), (22, 82, 22, -1.5), (124, 76, 24, 1.2),
       (206, 92, 18, -1), (30, 116, 24, 2), (142, 108, 20, -2), (244, 122, 30, 1), (56, 148, 18, 1), (120, 138, 20, -1.4), (222, 156, 18, 1.4), (24, 172, 22, -1.2),
       (116, 186, 18, 1.2), (250, 172, 22, -1.6), (36, 208, 19, 1), (156, 210, 21, -1), (270, 206, 26, 1)]
R = [r.split(", así")[0] for r in R]
sumario = caja("sumario", 44, 54, 104, "".join(f"<div><span>{n}</span><span>{t}</span><span>{f}</span></div>" for n, t, f in SUMARIO + [("", "Nota y fuentes", FIN)]))
restos = "".join(mano(x, y, r, pt, g, "tiza") for r, (x, y, pt, g) in zip(R, RES))
print(len(R), "restos:", R)
assert len(R) == len(RES)
P = [p.replace("{SUMARIO}", sumario).replace("{RESTOS}", restos) for p in P]

revelar()
(AQUI / "ensayo.html").write_text('<!DOCTYPE html><html lang="es"><meta charset="utf-8"><title>Quedarse piedra. Investigación para un poema que todavía no existe</title>'
    '<link rel="stylesheet" href="../../cuaderno/fuente/estilo.css"><link rel="stylesheet" href="ensayo.css"><body>' + "\n".join(P) + "</body></html>", encoding="utf-8")
print(len(P), "pliegos")
