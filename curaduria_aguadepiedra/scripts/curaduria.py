#!/usr/bin/env python3
"""Curaduría visual para «Aguadepiedra / Caput lupinum».

  python3 curaduria.py buscar      busca en las API de los repositorios y guarda los candidatos en busquedas.json
  python3 curaduria.py construir   comprueba la licencia de cada pieza en su fuente, descarga el archivo y escribe el catálogo
  python3 curaduria.py construir --solo 3,12      solo esas piezas (el catálogo conserva las demás)

Si la fuente no confirma la licencia, la pieza no se descarga ni entra al catálogo.
Requiere: requests, Pillow (con soporte JPEG 2000).
"""
import argparse, datetime, hashlib, html, io, json, re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import requests
from PIL import Image

sys.dont_write_bytecode = True
from piezas import PIEZAS

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "imagenes"
UA = {"User-Agent": "visual-curation-script/1.0 (python-requests)"}
Image.MAX_IMAGE_PIXELS = 200_000_000

EUROPEANA = "api2demo"      # clave pública de demostración de Europeana; para un uso intensivo hay que pedir una propia
CC0 = ("CC0 1.0", "https://creativecommons.org/publicdomain/zero/1.0/")
PDM = ("Public Domain Mark 1.0", "https://creativecommons.org/publicdomain/mark/1.0/")
CCBY = ("CC BY 4.0", "https://creativecommons.org/licenses/by/4.0/")


def get(url, params=None, intentos=5, **k):
    ultimo = None
    for i in range(intentos):
        try:
            ultimo = requests.get(url, params=params, headers=UA, timeout=120, **k)
            if ultimo.status_code not in (429, 500, 502, 503):
                ultimo.raise_for_status()
                return ultimo
        except requests.HTTPError:
            raise
        except requests.RequestException as e:
            ultimo = e
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"sin respuesta útil de {url}: {ultimo}")


# ---------------------------------------------------------------- licencias
# Cada función devuelve (nivel, licencia, url_licencia, evidencia) o lanza una excepción.
# Nivel A: licencia o marca explícita. Nivel B: declaración de la institución de que no conoce restricciones.

def lic_cma(ident):
    d = get(f"https://openaccess-api.clevelandart.org/api/artworks/{ident}").json()["data"]
    assert d["share_license_status"] == "CC0", d["share_license_status"]
    return "A", *CC0, f"share_license_status = CC0 (API de Cleveland, obra {ident})"


def lic_met(ident):
    d = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{ident}").json()
    assert d["isPublicDomain"] is True, "isPublicDomain no es true"
    return "A", *CC0, f"isPublicDomain = true (API del Met, objeto {ident}; Open Access publica estas imágenes bajo CC0)"


def lic_wellcome(obra, v):
    base = "https://api.wellcomecollection.org/catalogue/v2"
    ids = [i["id"] for i in get(f"{base}/works/{obra}", {"include": "images"}).json().get("images", [])]
    for i in ids:
        for loc in get(f"{base}/images/{i}").json()["locations"]:
            if v in loc["url"]:
                lic = {"pdm": PDM, "cc-0": CC0, "cc-by": CCBY}[loc["license"]["id"]]
                return "A", *lic, f"license.id = {loc['license']['id']} (API de Wellcome, imagen {i}, archivo {v})"
    raise AssertionError(f"la API no lista {v} en la obra {obra}")


def lic_loc(ident, _):
    d = get(f"https://www.loc.gov/item/{ident}/", {"fo": "json", "at": "item"}).json()["item"]
    texto = " ".join(str(x) for x in (d.get("rights_advisory"), d.get("rights"), d.get("item", {}).get("rights_advisory")) if x)
    texto = re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", texto)))
    assert "No known restrictions" in texto, texto[:200]
    assert "are in the public domain and are free to use and reuse" in texto, texto[:400]
    return ("B", "Dominio público según la Library of Congress", "https://www.loc.gov/rr/print/res/071_fsab.html",
            "La ficha dice «No known restrictions» y que la colección está «in the public domain and … free to use and reuse» (JSON del ítem en loc.gov)")


def lic_ia(ident):
    m = get(f"https://archive.org/metadata/{ident}/metadata").json()["result"]
    e = m.get("possible-copyright-status") or ""
    ok = {"NOT_IN_COPYRIGHT": "Sin copyright vigente (NOT_IN_COPYRIGHT)",
          "No known copyright restrictions as determined by scanning institution.": "Sin restricciones conocidas (institución que digitalizó)",
          "The Library of Congress is unaware of any copyright restrictions for this item.": "Sin restricciones conocidas (Library of Congress)"}
    assert e in ok, f"estado de derechos no aceptado: {e!r}"
    return "B", ok[e], f"https://archive.org/details/{ident}", f"possible-copyright-status = «{e}» (metadatos de Internet Archive)"


def lic_rijks(ident, micrio):
    t = get(f"https://data.rijksmuseum.nl/{ident}", {"_profile": "la"}).text
    assert "creativecommons.org/publicdomain/zero/1.0" in t, "sin CC0 en la ficha"
    assert micrio in t, f"la imagen {micrio} no figura en la ficha"
    return "A", *CC0, f"La ficha {ident} de data.rijksmuseum.nl declara CC0 para la imagen {micrio}"


def lic_europeana(ident):
    a = get(f"https://api.europeana.eu/record/v2/{ident}.json", {"wskey": EUROPEANA}).json()["object"]["aggregations"][0]
    url = a["edmRights"]["def"][0]
    lic = {"http://creativecommons.org/publicdomain/mark/1.0/": PDM, "http://creativecommons.org/publicdomain/zero/1.0/": CC0}[url]
    return "A", *lic, f"edmRights = {url} (API de Europeana, registro {ident.split('/')[0]})"


LIC = {"cma": lic_cma, "met": lic_met, "wellcome": lic_wellcome, "loc": lic_loc, "ia": lic_ia, "rijks": lic_rijks, "europeana": lic_europeana}


# ---------------------------------------------------------------- descarga
def descargar(p, suf, url):
    """Los JPEG se guardan tal como llegan. TIFF y JPEG 2000 se convierten a JPEG (calidad 92)."""
    crudo = get(url).content
    im = Image.open(io.BytesIO(crudo))
    formato, original = im.format, im.size
    ruta = IMG / f"{p['n']:02d}_{p['slug']}{'_' + suf if suf else ''}.jpg"
    giro = p.get("rotar")
    if formato == "JPEG" and not giro:
        im.load()
        ruta.write_bytes(crudo)
        tratamiento = "JPEG original, sin cambios"
    else:
        im = im.convert("L" if im.mode in ("L", "I;16", "1") else "RGB")
        if giro:
            im = im.rotate(giro, expand=True)
        im.save(ruta, quality=92, subsampling=0, optimize=True)
        tratamiento = f"{formato} convertido a JPEG" if formato != "JPEG" else "JPEG recomprimido"
        if giro:
            tratamiento += f", girado {abs(giro)}° para leerlo en horizontal"
    with Image.open(ruta) as f:
        w, h = f.size
    b = ruta.read_bytes()
    return dict(archivo=f"imagenes/{ruta.name}", ancho=w, alto=h, bytes=len(b), sha256=hashlib.sha256(b).hexdigest(),
                fuente=url, formato_fuente=formato, dimensiones_fuente=list(original), tratamiento=tratamiento)


def procesar(p):
    try:
        tipo, *args = p["verificacion"]
        nivel, lic, lic_url, evid = LIC[tipo](*args)
        if p["slug"] == "abrazo-de-piedra":      # cuatro obras distintas: se comprueban todas
            for obra, v in (("p9mz2v85", "M0017987EB"), ("f73kqxdh", "M0017987EC"), ("nganwhqw", "M0017987ED")):
                assert lic_wellcome(obra, v)[1] == lic, f"{v}: licencia distinta"
            evid += "; comprobado también en p9mz2v85, f73kqxdh y nganwhqw"
        archivos = [descargar(p, s, u) for s, u in p["archivos"].items()]
    except Exception as e:
        print(f"  ✗ {p['n']:02d} {p['slug']}: {type(e).__name__}: {e}", flush=True)
        return None
    print(f"  ✓ {p['n']:02d} {p['slug']}: {lic} [{nivel}] " + ", ".join(f"{a['ancho']}×{a['alto']}" for a in archivos), flush=True)
    r = {k: p[k] for k in ("n", "slug", "titulo", "autoria", "fecha", "tecnica", "repositorio", "url", "verso", "nota")}
    r["licencia"] = dict(nombre=lic, url=lic_url, nivel=nivel, evidencia=evid, comprobada=datetime.date.today().isoformat())
    if lic == CCBY[0]:
        r["licencia"]["atribucion"] = "Wellcome Collection. CC BY 4.0"
    for k in ("nota_legal", "observacion"):
        if p.get(k):
            r[k] = p[k]
    r["bolivia"] = bool(p.get("bolivia"))
    r["archivos"] = archivos
    return r


# ---------------------------------------------------------------- catálogo
def escribir_catalogo(filas):
    A = sum(f["licencia"]["nivel"] == "A" for f in filas)
    datos = dict(proyecto="Curaduría visual para «Aguadepiedra / Caput lupinum»", generado=datetime.date.today().isoformat(),
                 piezas=len(filas), niveles_de_derechos={
                     "A": "Licencia o marca explícita: CC0, Public Domain Mark o CC BY 4.0",
                     "B": "La institución declara que no conoce restricciones o que no hay copyright vigente. No es una licencia."},
                 seleccion=filas)
    (RAIZ / "catalogo.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    o = [(RAIZ / "scripts" / "introduccion.md").read_text(encoding="utf-8").strip()
         .replace("{N}", str(len(filas))).replace("{A}", str(A)).replace("{B}", str(len(filas) - A)), "", "## Piezas", ""]
    for f in filas:
        L = f["licencia"]
        o += [f"### {f['n']}. {f['titulo']}", "", f"> {f['verso']}", "", f"![{f['titulo']}]({f['archivos'][0]['archivo']})", "", f["nota"], "",
              f"- **Autoría:** {f['autoria']}", f"- **Fecha:** {f['fecha']}", f"- **Técnica:** {f['tecnica']}",
              f"- **Repositorio:** {f['repositorio']}", f"- **Obra original:** <{f['url']}>",
              f"- **Licencia:** [{L['nombre']}]({L['url']}), nivel {L['nivel']}. {L['evidencia']}. Comprobada el {L['comprobada']}."]
        if "atribucion" in L:
            o.append(f"- **Atribución obligatoria:** {L['atribucion']}")
        if "nota_legal" in f:
            o.append(f"- **Nota legal:** {f['nota_legal']}")
        o.append("- **Archivos:** " + "; ".join(
            f"[`{Path(a['archivo']).name}`]({a['archivo']}) ({a['ancho']} × {a['alto']} px, {a['bytes'] / 1e6:.1f} MB; {a['tratamiento']})" for a in f["archivos"]))
        if "observacion" in f:
            o.append(f"- **Observación:** {f['observacion']}")
        o.append("")
    o.append((RAIZ / "scripts" / "cierre.md").read_text(encoding="utf-8").strip())
    (RAIZ / "catalogo.md").write_text("\n".join(o) + "\n", encoding="utf-8")


def construir(solo):
    IMG.mkdir(exist_ok=True)
    pedidas = [p for p in PIEZAS if not solo or p["n"] in solo]
    with ThreadPoolExecutor(4) as ex:
        nuevas = {f["n"]: f for f in ex.map(procesar, pedidas) if f}
    previas = {}
    if solo and (RAIZ / "catalogo.json").exists():
        previas = {f["n"]: f for f in json.loads((RAIZ / "catalogo.json").read_text(encoding="utf-8"))["seleccion"]}
    filas = sorted({**previas, **nuevas}.values(), key=lambda f: f["n"])
    escribir_catalogo(filas)
    faltan = [p["n"] for p in pedidas if p["n"] not in nuevas]
    print(f"\n{len(nuevas)} de {len(pedidas)} piezas verificadas y descargadas; {len(filas)} en el catálogo." + (f" Fallaron: {faltan}" if faltan else ""))
    return 1 if faltan else 0


# ---------------------------------------------------------------- búsquedas
BUSQUEDAS = {
    "met": ["moon", "eclipse", "lunar photograph", "eye miniature", "water deity", "moses rock", "telegraph cable", "fragment face", "fox", "nocturne"],
    "cma": ["moon", "wolf", "melancholy", "munch", "eclipse", "lunar"],
    "wellcome": ["wolf tracks", "écorché skin", "petrifying", "amulet stone bolivia", "physiognomy expression", "moon"],
    "ia": ['title:(moon) AND mediatype:texts AND date:[1800-01-01 TO 1925-12-31]', '(bolivia) AND mediatype:texts AND date:[1600-01-01 TO 1925-12-31]',
           '(aymara) AND mediatype:texts AND date:[1600-01-01 TO 1925-12-31]', '(tiahuanaco OR tiwanaku) AND mediatype:texts',
           '(titicaca) AND mediatype:texts AND date:[1800-01-01 TO 1925-12-31]', 'title:("string figures")'],
    "europeana": ["telegraph wires", "telefoonkabel", "Mondkarte", "lune photographie", "månen foto", "stone river", "petrified", "embrace sculpture", "Aymara", "La Paz Bolivia"],
    "loc": ["telephone wires", "telegraph poles", "moonlight"],
}


def b_met(q):
    ids = get("https://collectionapi.metmuseum.org/public/collection/v1.1/search", {"q": q, "hasImages": "true"}).json().get("objectIDs") or []
    for i in ids[:12]:
        try:
            d = get(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{i}").json()
        except Exception:
            continue
        if d.get("isPublicDomain"):
            yield d["title"], d["artistDisplayName"], d["objectDate"], d["objectURL"], "CC0"


def b_cma(q):
    for d in get("https://openaccess-api.clevelandart.org/api/artworks/", {"q": q, "cc0": 1, "has_image": 1, "limit": 20}).json()["data"]:
        yield d["title"], "; ".join(c["description"] for c in d["creators"]), d["creation_date"], d["url"], d["share_license_status"]


def b_wellcome(q):
    for d in get("https://api.wellcomecollection.org/catalogue/v2/images", {"query": q, "pageSize": 20, "locations.license": "pdm,cc-0,cc-by"}).json()["results"]:
        yield d["source"]["title"], "", "", "https://wellcomecollection.org/works/" + d["source"]["id"], d["locations"][0]["license"]["id"]


def b_ia(q):
    campos = ["identifier", "title", "creator", "date", "licenseurl", "possible-copyright-status"]
    r = get("https://archive.org/advancedsearch.php", {"q": q, "fl[]": campos, "rows": 40, "output": "json", "sort[]": "downloads desc"}).json()
    for d in r["response"]["docs"]:
        yield (d.get("title"), d.get("creator", ""), str(d.get("date", ""))[:10], "https://archive.org/details/" + d["identifier"],
               d.get("licenseurl") or d.get("possible-copyright-status") or "SIN DECLARAR")


def b_europeana(q):
    r = get("https://api.europeana.eu/record/v2/search.json",
            {"wskey": EUROPEANA, "query": q, "rows": 20, "reusability": "open", "qf": "TYPE:IMAGE", "media": "true"}).json()
    uno = lambda d, k: (d.get(k) or [""])[0]
    for d in r.get("items", []):
        yield uno(d, "title"), uno(d, "dcCreator") or uno(d, "dataProvider"), uno(d, "year"), "https://www.europeana.eu/item" + d["id"], uno(d, "rights")


def b_loc(q):
    time.sleep(4)       # loc.gov limita el ritmo de consultas
    r = get("https://www.loc.gov/collections/fsa-owi-black-and-white-negatives/", {"q": q, "fo": "json", "at": "results", "c": 20}).json()
    for d in r.get("results", []):
        yield d.get("title"), "; ".join(d.get("contributor") or []), str(d.get("date", "")), d.get("id"), "ver rights_advisory en la ficha"


def buscar():
    fn = dict(met=b_met, cma=b_cma, wellcome=b_wellcome, ia=b_ia, loc=b_loc, europeana=b_europeana)

    def una(par):
        repo, qs = par
        filas = []
        for q in qs:
            try:
                res = [dict(zip(("titulo", "autoria", "fecha", "url", "derechos"), x)) for x in fn[repo](q)]
                error = None
            except Exception as e:
                res, error = [], f"{type(e).__name__}: {e}"
            print(f"  {repo:9} {q[:60]:60} {len(res):3}" + (f"  {error}" if error else ""), flush=True)
            filas.append(dict(repositorio=repo, consulta=q, resultados=res, **({"error": error} if error else {})))
        return filas

    with ThreadPoolExecutor(6) as ex:
        todo = [f for fs in ex.map(una, BUSQUEDAS.items()) for f in fs]
    (RAIZ / "busquedas.json").write_text(json.dumps(dict(fecha=datetime.date.today().isoformat(), consultas=todo), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"\n{sum(len(f['resultados']) for f in todo)} candidatos en busquedas.json")
    return 0


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("orden", choices=("buscar", "construir"))
    a.add_argument("--solo", default="", help="números de pieza separados por comas")
    v = a.parse_args()
    sys.exit(buscar() if v.orden == "buscar" else construir({int(x) for x in v.solo.split(",") if x}))
