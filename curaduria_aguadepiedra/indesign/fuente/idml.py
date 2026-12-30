#!/usr/bin/env python3
"""Escribe un IDML editable (InDesign CS6 o posterior, Affinity Publisher, Scribus) a partir de las medidas de extraer.js.

python3 idml.py medidas.json carpeta_del_html salida.idml "Título" """
import base64, collections, io, json, math, re, sys, zipfile
from html import escape
from pathlib import Path
import numpy as np
from PIL import Image

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
K = 72 / 25.4                                   # mm → pt
PW, PH, SANGRE = 180 * K, 235 * K, 3 * K
FAM = {"Old": "Old Standard TT", "Archivo": "Archivo SemiCondensed", "Mano": "Nothing You Could Do"}
COLOR = {(17, 16, 14): "Tinta", (235, 230, 216): "Papel", (93, 90, 85): "Grafito", (44, 42, 39): "Grafito oscuro", (111, 107, 98): "Filete"}
NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="8.0"'
CAB = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
CAPA, NADA = "capa1", "Swatch/None"

medidas, base, salida, titulo_doc = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
PLIEGOS = json.loads(medidas.read_text(encoding="utf-8"))
PIEZAS = {p["n"]: p["titulo"] for p in json.loads((RAIZ / "catalogo.json").read_text(encoding="utf-8"))["seleccion"]}
PIEZAS.update({p["n"]: p["titulo"] for p in json.loads((RAIZ / "ensayo" / "laminas.json").read_text(encoding="utf-8"))})
_n = [0]


def uid(p="u"):
    _n[0] += 1
    return f"{p}{_n[0]:x}"


e = lambda t: escape(str(t), quote=True)
num = lambda v: f"{v:.4f}".rstrip("0").rstrip(".") if abs(v) > 5e-5 else "0"
atr = lambda d: "".join(f' {k}="{e(v)}"' for k, v in d.items() if v is not None)


def color(c):
    if not c:
        return NADA
    t = tuple(int(float(x)) for x in re.findall(r"[\d.]+", c)[:3])
    COLOR.setdefault(t, "RGB " + " ".join(map(str, t)))
    return "Color/" + COLOR[t]


# ------------------------------------------------------------ estilos de texto
def cara(c):
    if c["fam"] == "Archivo":
        return "Regular" if c["peso"] < 600 else "SemiBold" if c["peso"] < 750 else "ExtraBold"
    return "Regular" if c["fam"] == "Mano" else "Bold" if c["peso"] >= 600 else "Italic" if c["cursiva"] else "Regular"


def forma(c):
    return {"AppliedFont": FAM[c["fam"]], "FontStyle": cara(c), "PointSize": round(c["pt"], 1), "FillColor": color(c["color"]),
            "Tracking": round(c["tr"] / (c["pt"] * 4 / 3) * 1000), "Capitalization": "AllCaps" if c["may"] else "Normal"}


NOMBRES = [  # clase más cercana → nombre del estilo
    ("resto", "Lápiz, resto"), ("fuentes", "Fuentes al pie"), ("cancion", "Canción"), ("lista", "Vocabulario"), ("inv", "Inventario"), ("sumario", "Sumario"),
    ("cab", "Cabecera"), ("capnum", "Número de capítulo"), ("cap", "Título de capítulo"), ("num", "Numeral"), ("tit", "Portadilla"), ("sub", "Subtítulo"), ("meta", "Ficha técnica"),
    ("margen", "Pie de lámina"), ("dato", "Dato"), ("lams", "Láminas"), ("bib", "Bibliografía"), ("biblio", "Bibliografía"), ("indice", "Índice de piezas"), ("nota", "Nota final"),
    ("ficha", "Nota de pieza"), ("cuerpo", "Cuerpo"), ("texto", "Cuerpo"), ("versos", "Poema"), ("poema", "Poema"), ("verso", "Verso"), ("cita", "Cita"), ("mano", "Lápiz")]


def nombre(clases):
    for c in clases:
        for k, n in NOMBRES:
            if k in c.split():
                return n
    return "Texto"


LETRA = {("Archivo", "ExtraBold"): "Número de pieza", ("Archivo", "SemiBold"): "Negrita de ficha", ("Old", "Bold"): "Negrita", ("Old", "Italic"): "Cursiva"}
estilos, enlaces = {}, []                           # nombre → propiedades
estilos_letra = {"Enlace": {"Underline": "true", "UnderlineWeight": .43, "UnderlineOffset": 2}}


def preparar(p):
    """Propiedades de párrafo a partir de las medidas."""
    cs = [c for c in p["corridas"] if not c.get("salto") and c["t"].strip()]
    nom = nombre(p["clases"])
    if nom == "Cabecera" and not p.get("rejilla"):
        nom = "Folio"
    peso = collections.Counter()
    if p.get("rejilla"):                        # manda la celda principal
        act, celdas = 0, {}
        for c in p["corridas"]:
            act = c.get("celda", act)
            if c["t"].strip():
                celdas.setdefault(act, []).append(c)
        cs = celdas.get(1 if nom == "Cabecera" else 0) or cs
    for c in cs:                                # la negrita y la cursiva mezcladas van en estilos de carácter
        peso[json.dumps({k: v for k, v in forma(c).items() if k != "FontStyle"}, sort_keys=True)] += len(c["t"].strip())
    b = json.loads(peso.most_common(1)[0][0]); caras = {cara(c) for c in cs}
    b["FontStyle"] = caras.pop() if len(caras) == 1 else "Regular"
    if nom == "Lápiz":                          # un solo estilo a mano; el cuerpo de cada anotación es un ajuste local
        b["PointSize"] = 18.0
    al = {"justify": "LeftJustified", "center": "CenterAlign", "right": "RightAlign"}.get(p["alinea"], "LeftAlign")
    if p.get("rejilla"):
        al = "LeftAlign"
    izq, sang = p["izq"], p["sangria"]
    if any(c.get("abs") for c in p["corridas"]):
        sang = -izq
    d = {**b, "Leading": "Auto" if nom == "Lápiz" else round(p["interlinea"], 1), "Justification": al, "LeftIndent": round(izq * K, 1), "FirstLineIndent": round(sang * K, 1),
         "Hyphenation": "true" if nom in ("Cuerpo", "Nota de pieza", "Nota final") else "false", "KeepAllLinesTogether": "true" if p["unido"] else "false", "KeepLinesTogether": "true"}
    tabs = []
    if p.get("rejilla"):
        for k, c in enumerate(p["rejilla"]):
            centro = len(p["rejilla"]) == 3 and k == 1 and nom == "Cabecera"
            if centro:
                tabs.append(("CenterAlign", round(p["w"] / 2 * K)))
            elif k:
                tabs.append(("RightAlign", math.floor(((c["x"] + c["w"]) * K - 1) * 10) / 10) if c["al"] == "right" else ("LeftAlign", round(c["x"] * K)))
    elif any(c.get("abs") for c in p["corridas"]):
        tabs = [("LeftAlign", round(izq * K))]
    d["_tabs"] = tuple(tabs)
    d["_regla"] = None
    for lado, k in (("Below", "bajo"), ("Above", "sobre")):
        if p[k] and p[k]["g"] < 3:
            d["_regla"] = (lado, round(p[k]["g"], 2), round(p[k]["d"] * K, 1), color(p[k]["c"]))
    p["prop"], p["nombre"] = d, nom
    return p


def sufijo(d, r):
    """Describe en qué se aparta una variante de su estilo base."""
    s = []
    if d["AppliedFont"] != r["AppliedFont"] or d["PointSize"] != r["PointSize"]:
        s.append(f"{d['PointSize']:g} pt".replace(".", ","))
    if d["FillColor"] != r["FillColor"]:
        s.append(d["FillColor"].split("/")[1].lower())
    if d["FontStyle"] != r["FontStyle"]:
        s.append({"Italic": "cursiva", "Regular": "redonda"}.get(d["FontStyle"], d["FontStyle"].lower()))
    if d["Justification"] != r["Justification"]:
        s.append({"LeftAlign": "a la izquierda", "CenterAlign": "centrado", "RightAlign": "a la derecha", "LeftJustified": "justificado"}[d["Justification"]])
    if (d["FirstLineIndent"], d["LeftIndent"]) != (r["FirstLineIndent"], r["LeftIndent"]):
        s.append("con sangría" if d["FirstLineIndent"] > 0 else "francesa" if d["FirstLineIndent"] < 0 else "sin sangría")
    if d["_tabs"] != r["_tabs"]:
        s.append("tabulado" if d["_tabs"] else "sin tabuladores")
    return ", ".join(s) or "variante"


def nombrar(todos):
    for p in todos:
        preparar(p)
    grupos = collections.defaultdict(collections.Counter)
    for p in todos:
        grupos[p["nombre"]][json.dumps(p["prop"], sort_keys=True)] += 1
    for n, c in grupos.items():
        orden = c.most_common()
        if n == "Cuerpo":                       # el estilo base es el del texto seguido, sin sangría
            orden.sort(key=lambda t: (json.loads(t[0])["FirstLineIndent"] != 0, -t[1]))
        ref = json.loads(orden[0][0])
        for k, (s, _) in enumerate(orden):
            d = json.loads(s); m = n if not k else f"{n} · {sufijo(d, ref)}"; q, j = m, 2
            while m in estilos:
                m = f"{q} {j}"; j += 1
            estilos[m] = {**d, "_de": n if k else None}
            for p in todos:
                if p["nombre"] == n and json.dumps(p["prop"], sort_keys=True) == s and "estilo" not in p:
                    p["estilo"] = m


def partir(texto):
    """Cada fragmento a lápiz es un párrafo, no un renglón forzado."""
    o = []
    for p in texto["parrafos"]:
        if "resto" not in p["clases"][0] or not any(c.get("salto") for c in p["corridas"]):
            o.append(p); continue
        g = [[]]
        for c in p["corridas"]:
            g.append([]) if c.get("salto") else g[-1].append(c)
        o += [{**p, "corridas": q, "base1": p["base1"] + k * p["interlinea"] / K, "baseN": p["base1"] + k * p["interlinea"] / K} for k, q in enumerate(g)]
    texto["parrafos"] = o


def espaciar(texto):
    """Espacio anterior de cada párrafo, medido de línea base a línea base."""
    X, cw = texto["x"], (texto["w"] + texto["hueco"]) / texto["columnas"]
    previo = None
    for p in texto["parrafos"]:
        p["antes"] = p["columna"] = None
        if previo:
            col, colp = int((p["x1"] - X + 1) // cw), int((previo["xN"] - X - .5) // cw)
            if texto["columnas"] > 1 and col > colp:
                p["columna"] = True
            else:
                p["antes"] = max(0, round((p["base1"] - previo["baseN"]) * K - p["interlinea"], 1))
        previo = p


def moda_espacios(textos):
    c = collections.defaultdict(collections.Counter)
    for t in textos:
        for p in t["parrafos"]:
            if p["antes"] is not None:
                c[p["estilo"]][p["antes"]] += 1
    for n, d in estilos.items():
        d["SpaceBefore"] = c[n].most_common(1)[0][0] if c[n] else 0


# ------------------------------------------------------------ relatos
def corrida(c, prop, folio=None):
    """Una corrida de texto con su estilo de carácter."""
    f = forma(c); dif = {k: v for k, v in f.items() if v != prop[k]}; est = "$ID/[No character style]"; t = c["t"].replace("\u202f", "\u00a0")      # Old Standard no trae el espacio fino
    if dif and set(dif) != {"PointSize"}:
        n = LETRA.get((c["fam"], f["FontStyle"])) if "FontStyle" in dif or "PointSize" in dif and f["FontStyle"] == "ExtraBold" else None
        if not n:
            n = "Folio" if folio is not None else "Lugar" if c["fam"] == "Archivo" and prop["AppliedFont"] != FAM["Archivo"] else {"Regular": "Redonda"}.get(f["FontStyle"], "Variante")
        if n not in estilos_letra:
            estilos_letra[n] = {**dif, "AppliedFont": f["AppliedFont"], "FontStyle": f["FontStyle"]}      # la fuente va explícita: otros programas no la heredan
        dif = {k: v for k, v in f.items() if (estilos_letra[n].get(k, prop[k])) != v}
        est = n
    if c.get("url"):
        if est.startswith("$ID"):
            est = "Enlace"
            for k in ("AppliedFont", "FontStyle"):
                if estilos_letra[est].setdefault(k, f[k]) != f[k]:
                    dif[k] = f[k]
        else:
            dif["Underline"] = "true"; dif["UnderlineWeight"] = .43; dif["UnderlineOffset"] = 2
    fuente = dif.pop("AppliedFont", None)
    cont = ("<Content>\t</Content>" if t.startswith("\t") else "") + "<Content><?ACE 18?></Content>" if folio is not None and t.strip() == str(folio) else f"<Content>{escape(t, quote=False)}</Content>"
    pr = f'<Properties><AppliedFont type="string">{e(fuente)}</AppliedFont></Properties>' if fuente else ""
    a, z = "", ""
    if c.get("url"):
        s = uid("hs"); enlaces.append((s, c["url"])); a, z = f'<HyperlinkTextSource Self="{s}" Name="Enlace {len(enlaces)}" Hidden="false" AppliedCharacterStyle="n">', "</HyperlinkTextSource>"
    return f'{a}<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/{e(est)}"{atr(dif)}>{pr}{cont}', f"</CharacterStyleRange>{z}"


def limpiar(cs):
    """Recorta los espacios que HTML ignora: al principio, al final y junto a un salto."""
    cs = [dict(c) for c in cs if c["t"]]
    for i, c in enumerate(cs):
        if c.get("salto"):
            continue
        if i == 0 or cs[i - 1].get("salto") or cs[i - 1]["t"].endswith((" ", "\t")):
            c["t"] = c["t"].lstrip(" ")
        if i == len(cs) - 1 or cs[i + 1].get("salto"):
            c["t"] = c["t"].rstrip(" ")
    o = []
    for c in cs:                                # un espacio suelto se une a la corrida anterior
        if o and not c.get("salto") and not c["t"].strip() and not o[-1].get("salto"):
            o[-1]["t"] += c["t"]
        elif c["t"]:
            o.append(c)
    return o


def corridas(p):
    """Pasa las rejillas y los números colgados a tabuladores."""
    cs = p["corridas"]
    if p.get("rejilla"):
        celdas, act = collections.defaultdict(list), 0
        for c in cs:
            act = c.get("celda", act); celdas[act].append(c)
        o, resto, pend = [], [], 0
        n = max(k for k, v in celdas.items() if any(c["t"].strip() for c in v))
        for k in range(n + 1):
            v = limpiar(celdas[k]); lin = p["rejilla"][k].get("lineas")
            if len(v) == 1 and lin and len(lin) > 1:
                resto = [{**v[0], "t": "\u2028" + " ".join(lin[1:])}]; v = [{**v[0], "t": lin[0]}]
            if k and v:
                v[0] = {**v[0], "t": "\t" * (pend + 1) + v[0]["t"]}; pend = 0
            elif k:
                pend += 1
            o += v
        return o + resto
    if any(c.get("abs") for c in cs):
        i = max(k for k, c in enumerate(cs) if c.get("abs"))
        sig = limpiar(cs[i + 1:]); sig[0]["t"] = "\t" + sig[0]["t"]
        return limpiar(cs[:i + 1]) + sig
    return limpiar(cs)


def relato(ps, folio=None):
    s = uid("st"); x = []
    for i, p in enumerate(ps):
        prop, est = p["prop"], estilos[p["estilo"]]; loc = {}
        if abs((p["antes"] or 0) - est["SpaceBefore"]) > .3:
            loc["SpaceBefore"] = p["antes"] or 0
        if p["columna"]:
            loc["StartParagraph"] = "NextColumn"
        cs = corridas(p)
        prev = next(q for q in cs if not q.get("salto"))
        for c in cs:                            # los saltos heredan la forma de lo que tienen delante
            if c.get("salto"):
                c.update({k: v for k, v in prev.items() if k not in ("t", "salto", "url")})
            else:
                prev = c
        fol = folio if p["nombre"] == "Cabecera" else None
        trozos = [corrida(c, prop, fol) for c in cs]
        x.append(f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{e(p["estilo"])}"{atr(loc)}>')
        for k, (a, z) in enumerate(trozos):
            fin = k == len(trozos) - 1 and i < len(ps) - 1
            if fin and "</HyperlinkTextSource>" in z:       # el retorno queda fuera del enlace
                z += '<CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"><Br /></CharacterStyleRange>'; fin = False
            x.append(a + ("<Br />" if fin else "") + z)
        x.append("</ParagraphStyleRange>")
    cuerpo = "".join(x)
    archivos[f"Stories/Story_{s}.xml"] = (f'{CAB}<idPkg:Story {NS}><Story Self="{s}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n">'
        f'<StoryPreference OpticalMarginAlignment="false" OpticalMarginSize="12" FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection" />'
        f'<InCopyExportOption IncludeGraphicProxies="true" IncludeAllResources="false" />{cuerpo}</Story></idPkg:Story>')
    relatos.append(s)
    return s


# ------------------------------------------------------------ objetos
def geometria(trayectos):
    """trayectos: [(abierto, [(ancla, entrada, salida)])]"""
    g = "".join(f'<GeometryPathType PathOpen="{"true" if ab else "false"}"><PathPointArray>' + "".join(
        f'<PathPointType Anchor="{num(a[0])} {num(a[1])}" LeftDirection="{num(b[0])} {num(b[1])}" RightDirection="{num(c[0])} {num(c[1])}" />' for a, b, c in pts) +
        "</PathPointArray></GeometryPathType>" for ab, pts in trayectos)
    return f"<PathGeometry>{g}</PathGeometry>"


def rect(w, h):
    q = [(-w / 2, -h / 2), (-w / 2, h / 2), (w / 2, h / 2), (w / 2, -h / 2)]
    return geometria([(False, [(a, a, a) for a in q])])


def matriz(i, w=None):
    """Transformación de un objeto con el origen en su centro; coordenadas de pliego con el lomo en x = 0."""
    w = i["w"] if w is None else w
    a, b, c, d = i.get("matriz") or (1, 0, 0, 1)
    ox, oy = i["origen"] if i.get("matriz") else (0, 0)
    vx, vy = w / 2 - ox, i["h"] / 2 - oy
    cx, cy = i["x"] + ox + a * vx + c * vy, i["y"] + oy + b * vx + d * vy
    return f"{num(a)} {num(b)} {num(c)} {num(d)} {num(cx * K - PW)} {num(cy * K - PH / 2)}"


comun = lambda n: {"ItemLayer": CAPA, "Locked": "false", "Visible": "true", "Name": n}
ENVOL = '<TextWrapPreference Inverse="false" ApplyToMasterPageOnly="false" TextWrapSide="BothSides" TextWrapMode="None"><Properties><TextWrapOffset Top="0" Left="0" Bottom="0" Right="0" /></Properties></TextWrapPreference>'


def fondo(i, relleno, n="Fondo"):
    return (f'<Rectangle Self="{uid()}"{atr({"ContentType": "Unassigned", "AppliedObjectStyle": "ObjectStyle/$ID/[None]", "FillColor": relleno, "StrokeColor": NADA, "StrokeWeight": 0, "ItemTransform": matriz(i), **comun(n)})}>'
            f'<Properties>{rect(i["w"] * K, i["h"] * K)}</Properties>{ENVOL}</Rectangle>')


def imagen(i, datos, archivo, n, formato="$ID/JPEG"):
    px, py = Image.open(io.BytesIO(datos)).size; w, h = i["w"] * K, i["h"] * K
    b64 = base64.b64encode(datos).decode()
    return (f'<Rectangle Self="{uid()}"{atr({"ContentType": "GraphicType", "AppliedObjectStyle": "ObjectStyle/$ID/[None]", "FillColor": NADA, "StrokeColor": NADA, "StrokeWeight": 0, "ItemTransform": matriz(i), **comun(n)})}>'
            f'<Properties>{rect(w, h)}</Properties>{ENVOL}<FrameFittingOption AutoFit="false" LeftCrop="0" TopCrop="0" RightCrop="0" BottomCrop="0" FittingOnEmptyFrame="FillProportionally" />'
            f'<Image Self="{uid()}" Space="$ID/#Links_RGB" ActualPpi="72 72" EffectivePpi="{round(px / w * 72)} {round(py / h * 72)}" ImageRenderingIntent="UseColorSettings" LocalDisplaySetting="Default" ImageTypeName="{formato}" AppliedObjectStyle="ObjectStyle/$ID/[None]"'
            f' ItemTransform="{w / px:.8f} 0 0 {h / py:.8f} {num(-w / 2)} {num(-h / 2)}" Visible="true" Name="$ID/">'
            f'<Properties><Profile type="string">$ID/None</Profile><GraphicBounds Left="0" Top="0" Right="{px}" Bottom="{py}" /><Contents><![CDATA[{b64}]]></Contents></Properties>'
            f'<Link Self="{uid()}" AssetURL="$ID/" AssetID="$ID/" LinkResourceURI="file:{archivo}" LinkResourceFormat="{formato}" StoredState="Embedded" LinkClassID="35906" LinkClientID="257" LinkResourceModified="false" LinkObjectModified="false" ShowInUI="true" CanEmbed="true" CanUnembed="true" CanPackage="true" ImportPolicy="NoAutoImport" ExportPolicy="NoAutoExport" LinkImportStamp="file 0 {len(datos)}" LinkResourceSize="0~{len(datos):x}" />'
            '</Image></Rectangle>')


def trazo(i):
    ts = []
    for d in i["d"]:
        toks = re.findall(r"([MQL])([^MQL]*)", d); pts = []
        for o, v in toks:
            v = [float(z) for z in v.split()]; v = [(v[k] * K - PW, v[k + 1] * K - PH / 2) for k in range(0, len(v), 2)]
            if o == "Q":
                p0, c, p1 = pts[-1][0], v[0], v[1]
                pts[-1][2] = tuple(p0[k] + 2 / 3 * (c[k] - p0[k]) for k in (0, 1))
                pts.append([p1, tuple(p1[k] + 2 / 3 * (c[k] - p1[k]) for k in (0, 1)), p1])
            else:
                pts.append([v[0], v[0], v[0]])
        ts.append((True, pts))
    return (f'<Polygon Self="{uid()}"{atr({"ContentType": "Unassigned", "AppliedObjectStyle": "ObjectStyle/$ID/[None]", "FillColor": NADA, "StrokeColor": color(i["color"]), "StrokeWeight": round(i["grosor"] * K, 2), "EndCap": "RoundEndCap", "EndJoin": "RoundEndJoin", "ItemTransform": "1 0 0 1 0 0", **comun("Lápiz")})}>'
            f"<Properties>{geometria(ts)}</Properties>{ENVOL}</Polygon>")


def marco_texto(i, st, w, h, ident, prev="n", sig="n", columnas=1, hueco=0, base1=0, auto=True, n="Texto", relleno=None):
    ins = [v * K for v in i["relleno"]]
    tf = {"TextColumnCount": columnas, "TextColumnGutter": num(hueco * K), "FirstBaselineOffset": "FixedHeight", "MinimumFirstBaselineOffset": num(base1), "VerticalJustification": "TopAlign", "IgnoreWrap": "true",
          "AutoSizingType": "HeightOnly" if auto else "Off", "AutoSizingReferencePoint": "TopCenterPoint", "UseMinimumHeightForAutoSizing": "false", "VerticalBalanceColumns": "false"}
    return (f'<TextFrame Self="{ident}" ParentStory="{st}" PreviousTextFrame="{prev}" NextTextFrame="{sig}"{atr({"ContentType": "TextType", "AppliedObjectStyle": "ObjectStyle/$ID/[None]", "FillColor": relleno or NADA, "StrokeColor": NADA, "StrokeWeight": 0, "ItemTransform": matriz({**i, "h": h}, w) if not i.get("matriz") else i["_m"], **comun(n)})}>'
            f'<Properties>{rect(w * K, h * K)}</Properties><TextFramePreference{atr(tf)}><Properties><InsetSpacing type="list">' + "".join(f'<ListItem type="unit">{num(ins[k])}</ListItem>' for k in (0, 3, 2, 1)) +
            f'</InsetSpacing></Properties></TextFramePreference>{ENVOL}</TextFrame>')


def texto(i, folio):
    ps = i["parrafos"]; b1 = (ps[0]["base1"] - i["y"] - i["relleno"][0]) * K; n = ps[0]["nombre"]; rell = color(i["fondo"]) if i.get("fondo") else None
    if i.get("matriz"):                         # la línea base se midió girada: se recalcula sobre la caja recta
        b1 = (i["h"] / 2 - ps[0]["interlinea"] / K / 2) * K + ps[0]["interlinea"] * .68 if len(ps) == 1 else b1
    st = relato(ps, folio)
    if i["columnas"] == 2 and i["hueco"] > 30:  # texto corrido: un marco por página, enlazados
        w = (i["w"] - i["hueco"]) / 2; a, b = uid("tf"), uid("tf")
        return (marco_texto(i, st, w, i["h"], a, sig=b, base1=b1, auto=False, n="Texto, página izquierda") +
                marco_texto({**i, "x": i["x"] + w + i["hueco"]}, st, w, i["h"], b, prev=a, base1=b1, auto=False, n="Texto, página derecha"))
    w, h = i["w"], i["h"]
    if i["columnas"] > 1 and not i.get("fijo"):     # el texto corrido se reparte según la altura; las listas llevan su salto de columna
        h += .5 if n.startswith("Cuerpo") else 10
    if n.startswith("Lápiz"):
        w = w + max(4, w * .15); h += ps[-1]["interlinea"] / K * .6
        if i.get("matriz"):
            i = {**i, "_m": matriz({**i, "h": h}, w)}
    elif i.get("matriz"):
        i = {**i, "_m": matriz(i)}
    elif i["columnas"] == 1 and not rell and ps[0]["nombre"] in ("Verso", "Poema", "Dato", "Título de capítulo") and ps[0]["alinea"] not in ("justify", "center", "right") and not ps[0].get("rejilla") and all(abs(p["base1"] - p["baseN"]) < .1 for p in ps):
        borde = 176 if i["x"] < 180 and i["x"] + w <= 180 else 356      # holgura a la derecha: otros programas espacian distinto
        w = max(w, min(w * 1.06, borde - i["x"]))
    if i["columnas"] == 1 and not rell and not i.get("matriz") and not n.startswith("Lápiz"):
        h += ps[-1]["interlinea"] / K                                   # una línea de aire: el marco se ajusta solo en InDesign, en otros programas no
    return marco_texto(i, st, w, h, uid("tf"), columnas=i["columnas"], hueco=i["hueco"], base1=b1, auto=i["columnas"] == 1, n=n, relleno=rell)


def velo(i):
    """El degradado que oscurece una imagen bajo un título: PNG con transparencia."""
    W, H = round(i["w"] * 3), round(i["h"] * 3); y, x = np.mgrid[0:H, 0:W]; cx, cy = .28 * W, .32 * H
    rx, ry = max(cx, W - cx) * 2 ** .5, max(cy, H - cy) * 2 ** .5
    r = np.hypot((x - cx) / rx, (y - cy) / ry); a = np.interp(r, [0, .38, .72], [.8, .62, 0])
    im = np.zeros((H, W, 4), np.uint8); im[..., :3] = (17, 16, 14); im[..., 3] = np.uint8(a * 255 + .5)
    b = io.BytesIO(); Image.fromarray(im).save(b, "PNG"); return b.getvalue()


def nombre_imagen(ref, ident):
    if ref.startswith("fac:"):
        return f"Facsímil: {ref[4:]}", f"{ident}_facsimil-{ref[4:]}.jpg"
    n = int(re.match(r"\d+", ref).group())
    return f"Lámina {ref}: {PIEZAS[n]}", f"{ident}_lamina-{ref}.jpg"


# ------------------------------------------------------------ montaje
archivos, relatos = {}, []
TEXTOS = [i for P in PLIEGOS for i in P["items"] if i["tipo"] == "texto"]
for t in TEXTOS:
    partir(t)
nombrar([p for t in TEXTOS for p in t["parrafos"]])
for t in TEXTOS:
    espaciar(t)
moda_espacios(TEXTOS)


def pagina(s, x, n, maestra, tab=""):
    return (f'<Page Self="{s}" GeometricBounds="0 0 {num(PH)} {num(PW)}" ItemTransform="1 0 0 1 {num(x)} {num(-PH / 2)}" Name="{n}" AppliedMaster="{maestra}" OverrideList="" MasterPageTransform="1 0 0 1 0 0" TabOrder="" GridStartingPoint="TopOutside" UseMasterGrid="true">'
            f'<MarginPreference ColumnCount="1" ColumnGutter="12" Top="{num(30 * K)}" Bottom="{num(21 * K)}" Left="{num((32 if x == 0 else 44) * K)}" Right="{num((44 if x == 0 else 32) * K)}" ColumnDirection="Horizontal" /></Page>')


todo = {"x": -3, "y": -3, "w": 366, "h": 241}
for m, letra, nom, relleno in (("maA", "A", "Papel", "Color/Papel"), ("maB", "B", "Tinta", "Color/Tinta")):
    archivos[f"MasterSpreads/MasterSpread_{m}.xml"] = (f'{CAB}<idPkg:MasterSpread {NS}><MasterSpread Self="{m}" Name="{letra}-{nom}" NamePrefix="{letra}" BaseName="{nom}" ShowMasterItems="true" PageCount="2" ItemTransform="1 0 0 1 0 0">'
        + pagina(m + "p1", -PW, letra, "n") + pagina(m + "p2", 0, letra, "n") + fondo(todo, relleno, f"Fondo {nom.lower()}") + "</MasterSpread></idPkg:MasterSpread>")
pliegos = []
for k, P in enumerate(PLIEGOS):
    s, o = f"sp{k:02d}", []
    for i in sorted(P["items"], key=lambda i: i["z"]):
        if i["tipo"] == "img":
            n, a = nombre_imagen(i["ref"], P["id"]); o.append(imagen(i, (base / i["src"]).read_bytes(), a, n))
        elif i["tipo"] == "trazo":
            o.append(trazo(i))
        elif i["tipo"] == "fondo":
            o.append(imagen(i, velo(i), f"{P['id']}_velo.png", "Velo bajo el título", "$ID/Portable Network Graphics (PNG)") if i["velo"] else fondo(i, color(i["fondo"])))
        elif i["parrafos"]:
            o.append(texto(i, 2 * k + (1 if i["x"] >= 180 else 0)))
    m = "maB" if P["negro"] else "maA"
    nums = ("ii", "iii") if not k else (2 * k, 2 * k + 1)
    archivos[f"Spreads/Spread_{s}.xml"] = (f'{CAB}<idPkg:Spread {NS}><Spread Self="{s}" PageCount="2" BindingLocation="1" AllowPageShuffle="false" ShowMasterItems="true" ItemTransform="1 0 0 1 0 {num(k * (PH + 90))}">'
        + pagina(s + "p1", -PW, nums[0], m) + pagina(s + "p2", 0, nums[1], m) + "".join(o) + "</Spread></idPkg:Spread>")
    pliegos.append(s)

# ------------------------------------------------------------ recursos
sw = "".join(f'<Color Self="Color/{e(n)}" Model="Process" Space="RGB" ColorValue="{" ".join(map(str, c))}" ColorOverride="Normal" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="{e(n)}" ColorEditable="true" ColorRemovable="true" Visible="true" SwatchCreatorID="7937" />' for c, n in COLOR.items())
archivos["Resources/Graphic.xml"] = (f'{CAB}<idPkg:Graphic {NS}><Color Self="Color/Black" Model="Process" Space="CMYK" ColorValue="0 0 0 100" ColorOverride="Specialblack" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Black" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937" />'
    '<Color Self="Color/Paper" Model="Process" Space="CMYK" ColorValue="0 0 0 0" ColorOverride="Specialpaper" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Paper" ColorEditable="true" ColorRemovable="false" Visible="true" SwatchCreatorID="7937" />'
    '<Color Self="Color/Registration" Model="Registration" Space="CMYK" ColorValue="100 100 100 100" ColorOverride="Specialregistration" AlternateSpace="NoAlternateColor" AlternateColorValue="" Name="Registration" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937" />'
    f'{sw}<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true" SwatchCreatorID="7937" />'
    '<StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid" /></idPkg:Graphic>')

fam = collections.defaultdict(list)
for d in list(estilos.values()):
    if d["FontStyle"] not in fam[d["AppliedFont"]]:
        fam[d["AppliedFont"]].append(d["FontStyle"])
PS = {"Old Standard TT": "OldStandardTT-", "Archivo SemiCondensed": "ArchivoSemiCondensed-", "Nothing You Could Do": "NothingYouCouldDo"}
CARAS = {"Old Standard TT": ("Regular", "Italic", "Bold"), "Archivo SemiCondensed": ("Regular", "SemiBold", "ExtraBold"), "Nothing You Could Do": ("Regular",)}
archivos["Resources/Fonts.xml"] = f"{CAB}<idPkg:Fonts {NS}>" + "".join(
    f'<FontFamily Self="ff{k}" Name="{n}">' + "".join(f'<Font Self="ff{k}Fontn{n} {c}" FontFamily="{n}" Name="{n} {c}" PostScriptName="{PS[n] + (c if PS[n].endswith("-") else "")}" Status="Installed" FontStyleName="{c}" FontType="TrueType" WritingScript="0" FullName="{n} {c}" FullNameNative="{n} {c}" FontStyleNameNative="{c}" PlatformName="$ID/" Version="$ID/" />' for c in cs) + "</FontFamily>"
    for k, (n, cs) in enumerate(CARAS.items())) + "</idPkg:Fonts>"


def estilo_parrafo(n, d):
    pr = f'<BasedOn type="{"object" if d["_de"] else "string"}">{"ParagraphStyle/" + e(d["_de"]) if d["_de"] else "$ID/[No paragraph style]"}</BasedOn><PreviewColor type="enumeration">Nothing</PreviewColor><AppliedFont type="string">{e(d["AppliedFont"])}</AppliedFont>' + ('<Leading type="enumeration">Auto</Leading>' if d["Leading"] == "Auto" else f'<Leading type="unit">{d["Leading"]:g}</Leading>')
    if d["_tabs"]:
        pr += '<TabList type="list">' + "".join(f'<ListItem type="record"><Alignment type="enumeration">{a}</Alignment><AlignmentCharacter type="string">.</AlignmentCharacter><Leader type="string"></Leader><Position type="unit">{x}</Position></ListItem>' for a, x in d["_tabs"]) + "</TabList>"
    at = {k: v for k, v in d.items() if not k.startswith("_") and k not in ("AppliedFont", "Leading")}
    if d["Leading"] == "Auto":
        at["AutoLeading"] = 132
    if d["_regla"]:
        l, g, o, c = d["_regla"]
        at.update({f"Rule{l}": "true", f"Rule{l}LineWeight": g, f"Rule{l}Offset": o, f"Rule{l}Width": "ColumnWidth"}); pr += f'<Rule{l}Color type="object">{e(c)}</Rule{l}Color><Rule{l}Type type="object">StrokeStyle/$ID/Solid</Rule{l}Type>'
    return f'<ParagraphStyle Self="ParagraphStyle/{e(n)}" Imported="false" NextStyle="ParagraphStyle/{e(n)}" KeyboardShortcut="0 0" Name="{e(n)}" AppliedLanguage="$ID/Spanish: Castilian"{atr(at)}><Properties>{pr}</Properties></ParagraphStyle>'


def estilo_letra(n, d):
    f = f'<AppliedFont type="string">{e(d["AppliedFont"])}</AppliedFont>' if "AppliedFont" in d else ""
    return f'<CharacterStyle Self="CharacterStyle/{e(n)}" Imported="false" KeyboardShortcut="0 0" Name="{e(n)}"{atr({k: v for k, v in d.items() if k != "AppliedFont"})}><Properties><BasedOn type="string">$ID/[No character style]</BasedOn><PreviewColor type="enumeration">Nothing</PreviewColor>{f}</Properties></CharacterStyle>'


orden = sorted(estilos, key=lambda n: (n.split(" · ")[0], "·" in n))
archivos["Resources/Styles.xml"] = (f'{CAB}<idPkg:Styles {NS}><RootCharacterStyleGroup Self="rcs"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" Imported="false" Name="$ID/[No character style]" />'
    + "".join(estilo_letra(n, d) for n, d in sorted(estilos_letra.items())) + '</RootCharacterStyleGroup><RootParagraphStyleGroup Self="rps">'
    '<ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]" Imported="false" FillColor="Color/Black" FontStyle="Regular" PointSize="12" HorizontalScale="100" VerticalScale="100" KerningMethod="$ID/Metrics" Ligatures="true" Tracking="0" Composer="HL Composer" Hyphenation="true" HyphenateAfterFirst="2" HyphenateBeforeLast="3" HyphenateWordsLongerThan="6" HyphenateLadderLimit="3" HyphenationZone="36" HyphenateCapitalizedWords="false" HyphenateLastWord="false" AppliedLanguage="$ID/Spanish: Castilian" Justification="LeftAlign" AutoLeading="120" SpaceBefore="0" SpaceAfter="0" LeftIndent="0" RightIndent="0" FirstLineIndent="0" KeepLinesTogether="false" KeepFirstLines="2" KeepLastLines="2" OTFContextualAlternate="true" StrokeColor="Swatch/None"><Properties><Leading type="enumeration">Auto</Leading><AppliedFont type="string">Old Standard TT</AppliedFont></Properties></ParagraphStyle>'
    '<ParagraphStyle Self="ParagraphStyle/$ID/NormalParagraphStyle" Imported="false" NextStyle="ParagraphStyle/$ID/NormalParagraphStyle" KeyboardShortcut="0 0" Name="$ID/NormalParagraphStyle"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn><PreviewColor type="enumeration">Nothing</PreviewColor></Properties></ParagraphStyle>'
    + "".join(estilo_parrafo(n, estilos[n]) for n in orden) + '</RootParagraphStyleGroup><RootObjectStyleGroup Self="ros">'
    '<ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]" AppliedParagraphStyle="ParagraphStyle/$ID/[No paragraph style]" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0" />'
    '<ObjectStyle Self="ObjectStyle/$ID/[Normal Graphics Frame]" Name="$ID/[Normal Graphics Frame]" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0"><Properties><BasedOn type="string">$ID/[None]</BasedOn></Properties></ObjectStyle>'
    '<ObjectStyle Self="ObjectStyle/$ID/[Normal Text Frame]" Name="$ID/[Normal Text Frame]" FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0"><Properties><BasedOn type="string">$ID/[None]</BasedOn></Properties></ObjectStyle>'
    "</RootObjectStyleGroup></idPkg:Styles>")
archivos["Resources/Preferences.xml"] = (f'{CAB}<idPkg:Preferences {NS}>'
    f'<DocumentPreference PageHeight="{num(PH)}" PageWidth="{num(PW)}" PagesPerDocument="{2 * len(PLIEGOS)}" FacingPages="true" DocumentBleedTopOffset="{num(SANGRE)}" DocumentBleedBottomOffset="{num(SANGRE)}" DocumentBleedInsideOrLeftOffset="{num(SANGRE)}" DocumentBleedOutsideOrRightOffset="{num(SANGRE)}" DocumentBleedUniformSize="true" AllowPageShuffle="false" PreserveLayoutWhenShuffling="true" OverprintBlack="true" Intent="PrintIntent" PageBinding="LeftToRight" ColumnDirection="Horizontal" />'
    '<TransparencyPreference BlendingSpace="RGB" GlobalLightAngle="120" GlobalLightAltitude="30" />'
    '<ViewPreference PointsPerInch="72" HorizontalMeasurementUnits="Millimeters" VerticalMeasurementUnits="Millimeters" RulerOrigin="SpreadOrigin" ShowRulers="true" ShowFrameEdges="true" LineMeasurementUnits="Points" TypographicMeasurementUnits="Points" TextSizeMeasurementUnits="Points" StrokeMeasurementUnits="Points" />'
    '<TextPreference TypographersQuotes="true" UseParagraphLeading="true" SmartTextReflow="false" /></idPkg:Preferences>')
archivos["XML/Tags.xml"] = f'{CAB}<idPkg:Tags {NS}><XMLTag Self="XMLTag/Root" Name="Root"><Properties><TagColor type="enumeration">LightBlue</TagColor></Properties></XMLTag></idPkg:Tags>'
archivos["XML/BackingStory.xml"] = f'{CAB}<idPkg:BackingStory {NS}><XmlStory Self="xst" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/$ID/NormalParagraphStyle"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]"><XMLElement Self="di2" MarkupTag="XMLTag/Root" /></CharacterStyleRange></ParagraphStyleRange></XmlStory></idPkg:BackingStory>'

destinos = {u: k for k, u in enumerate(dict.fromkeys(u for _, u in enlaces), 1)}
hl = "".join(f'<HyperlinkURLDestination Self="hd{k}" Name="{e(u)}" DestinationURL="{e(u)}" Hidden="false" DestinationUniqueKey="{k}" />' for u, k in destinos.items())
hl += "".join(f'<Hyperlink Self="hl{k}" Name="Enlace {k}" Source="{s}" Visible="false" Highlight="None" Width="Thin" BorderStyle="Solid" Hidden="false" DestinationUniqueKey="{destinos[u]}"><Properties><BorderColor type="enumeration">Black</BorderColor><Destination type="object">hd{destinos[u]}</Destination></Properties></Hyperlink>' for k, (s, u) in enumerate(enlaces, 1))
seccion = lambda s, p, largo, estilo: f'<Section Self="{s}" Length="{largo}" Name="" ContinueNumbering="false" IncludeSectionPrefix="false" PageNumberStart="2" Marker="" PageStart="{p}" SectionPrefix=""><Properties><PageNumberStyle type="enumeration">{estilo}</PageNumberStyle></Properties></Section>'
src = lambda c: "".join(f'<idPkg:{c.rstrip("s") if c != "Stories" else "Story"} src="{a}" />' for a in sorted(archivos) if a.startswith(c + "/"))
mapa = (f'{CAB}<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="8.0(370)" ?>\n<Document xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="8.0" Self="d" StoryList="{" ".join(relatos)}" Name="{e(titulo_doc)}" ZeroPoint="0 0" ActiveLayer="{CAPA}" CMYKProfile="$ID/" RGBProfile="sRGB IEC61966-2.1" SolidColorIntent="UseColorSettings" AfterBlendingIntent="UseColorSettings" DefaultImageIntent="UseColorSettings" RGBPolicy="PreserveEmbeddedProfiles" CMYKPolicy="CombinationOfPreserveAndSafeCmyk" AccurateLABSpots="false">'
    '<idPkg:Graphic src="Resources/Graphic.xml" /><idPkg:Fonts src="Resources/Fonts.xml" /><idPkg:Styles src="Resources/Styles.xml" /><idPkg:Preferences src="Resources/Preferences.xml" /><idPkg:Tags src="XML/Tags.xml" />'
    f'<Layer Self="{CAPA}" Name="Maqueta" Visible="true" Locked="false" IgnoreWrap="false" ShowGuides="true" LockGuides="false" UI="true" Expendable="true" Printable="true"><Properties><LayerColor type="enumeration">LightBlue</LayerColor></Properties></Layer>'
    + src("MasterSpreads") + "".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml" />' for s in pliegos) + seccion("sec1", "sp00p1", 2, "LowerRoman") + seccion("sec2", "sp01p1", 2 * len(PLIEGOS) - 2, "Arabic")
    + '<idPkg:BackingStory src="XML/BackingStory.xml" />' + "".join(f'<idPkg:Story src="Stories/Story_{s}.xml" />' for s in relatos) + hl + "</Document>")

with zipfile.ZipFile(salida, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package")      # primero y sin comprimir
    z.writestr("designmap.xml", mapa)
    z.writestr("META-INF/container.xml", CAB + '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="designmap.xml" media-type="text/xml" /></rootfiles></container>')
    for a, t in archivos.items():
        z.writestr(a, t)
print(f"{salida.name}: {len(PLIEGOS)} pliegos, {len(relatos)} textos, {len(estilos)} estilos de párrafo, {len(estilos_letra)} de carácter, {len(enlaces)} enlaces, {salida.stat().st_size / 1e6:.1f} MB")
