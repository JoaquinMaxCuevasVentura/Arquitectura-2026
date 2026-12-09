"""Láminas de libros antiguos de Internet Archive (dominio público) como material de collage.

Usa la API de búsqueda de archive.org y su servidor IIIF (iiif.archive.org), que entrega
cada página escaneada al tamaño o recorte que se pida. Para buscar libros también sirve el
CLI oficial `ia` (pip install internetarchive; github.com/jjjake/internetarchive):
    ia search 'title:(tiahuanaco) AND mediatype:texts' -f title,year

Uso:
  python3 tools/libros_ia.py buscar "tiahuanaco AND year:[1500 TO 1928]"
  python3 tools/libros_ia.py escanear <id> [<id> ...]    # detecta páginas ilustradas -> hojas
  python3 tools/libros_ia.py escanear --lista               # todos los libros de LIBROS
  python3 tools/libros_ia.py bajar <collage>/<elemento> <id> <página> [x0,y0,x1,y1]
      página = número de la hoja de contacto (índice 0 del escaneo); el recorte opcional va
      en fracciones de la página (0-1), p. ej. 0.1,0.2,0.9,0.7.
      Registra el candidato en candidatos/libros.json con n = 101, 102... (úsalo en seleccion.json).

Salida: candidatos/_libros/<id>/indice.json, hojas_contacto/libros/<id>_N.jpg
"""
import io, json, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "candidatos" / "_libros"
HOJAS = ROOT / "hojas_contacto" / "libros"
DB = ROOT / "candidatos" / "libros.json"
UA = "CollageResearch/0.1 (educational art project; python-urllib)"
UMBRAL = 0.06   # fracción de píxeles oscuros en la miniatura desenfocada => página ilustrada

# Libros anteriores a 1929 (dominio público) elegidos para las retóricas
LIBROS = {
    "peruincidentsoft00squi": "Squier 1877, Peru: incidents of travel... (Tiahuanaco, grabados)",
    "prouetbolivierci00unse": "Wiener 1880, Pérou et Bolivie (grabados)",
    "islandsoftiticac00band": "Bandelier 1910, The islands of Titicaca and Koati (fotos)",
    "b31366028": "Posnansky 1914, Una metrópoli prehistórica en la América del Sud",
    "tiahuanacuestud00romegoog": "Díaz Romero 1906, Tiahuanacu",
    "bolivianandesrec1901conw": "Conway 1901, The Bolivian Andes (fotos de montaña)",
    "boliviacentralhi00wrig": "Wright 1907, Bolivia, the central highway (fotos La Paz, Potosí)",
    "boliviaitspeople00walluoft": "Walle 1914, Bolivia, its people and its resources (fotos)",
    "travelsinvarious01tempuoft": "Temple 1830, Travels in various parts of Peru... Potosí",
    "reisendurchsdam02tschgoog": "Tschudi 1867, Reisen durch Südamerika",
}

def get(url, binary=True, tries=6):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                b = r.read()
                return b if binary else json.loads(b)
        except Exception as ex:
            code = getattr(ex, "code", None)
            if code in (404, 403) or t == tries - 1: raise
            ra = getattr(ex, "headers", None) and ex.headers.get("Retry-After")
            time.sleep(int(ra) + 1 if ra and ra.isdigit() else 5 * (t + 1))

def buscar(q, filas=25):
    u = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": f"({q}) AND mediatype:texts", "fl[]": ["identifier", "title", "year", "creator", "imagecount"],
         "rows": filas, "output": "json", "sort[]": "downloads desc"}, doseq=True)
    r = get(u, binary=False)
    print(r["response"]["numFound"], "resultados")
    for d in r["response"]["docs"]:
        print(f'{d.get("year")!s:5} {d["identifier"]:32} {str(d.get("creator"))[:25]:25} {str(d.get("title"))[:70]}')

def manifiesto(ident):
    CACHE.joinpath(ident).mkdir(parents=True, exist_ok=True)
    fn = CACHE / ident / "manifest.json"
    if not fn.exists():
        fn.write_bytes(get(f"https://iiif.archive.org/iiif/{ident}/manifest.json"))
    m = json.loads(fn.read_text())
    paginas = []
    for c in m["items"]:
        b = c["items"][0]["items"][0]["body"]
        paginas.append({"servicio": b["service"][0]["id"], "ancho": c.get("width"), "alto": c.get("height")})
    meta = {x["label"]["none"][0] if isinstance(x["label"], dict) else x["label"]:
            (x["value"]["none"] if isinstance(x["value"], dict) else x["value"]) for x in m.get("metadata", [])}
    titulo = m["label"]["none"][0] if isinstance(m["label"], dict) else m["label"]
    return titulo, meta, paginas

def puntaje(servicio):
    im = Image.open(io.BytesIO(get(servicio + "/full/100,/0/default.jpg"))).convert("L")
    im = im.filter(ImageFilter.GaussianBlur(2))
    h = im.histogram()
    return sum(h[:150]) / (im.width * im.height)

def escanear(ident):
    titulo, meta, paginas = manifiesto(ident)
    idx_fn = CACHE / ident / "indice.json"
    idx = json.loads(idx_fn.read_text()) if idx_fn.exists() else {}
    if "puntajes" not in idx:
        print(f"{ident}: {len(paginas)} páginas ...", flush=True)
        with ThreadPoolExecutor(3) as ex:
            pts = list(ex.map(lambda p: _seguro(puntaje, p["servicio"]), paginas))
        idx = {"titulo": titulo, "autor": meta.get("Author") or meta.get("creator") or meta.get("Creator"),
               "año": meta.get("Publication date") or meta.get("date"), "puntajes": pts}
        idx_fn.write_text(json.dumps(idx, ensure_ascii=False))
    # páginas ilustradas, sin tapas (las 2 primeras y 2 últimas)
    n = len(paginas)
    ilus = [i for i, s in enumerate(idx["puntajes"]) if s and s > UMBRAL and 2 <= i < n - 2]
    print(f"{ident}: {len(ilus)} páginas ilustradas — {titulo[:60]}", flush=True)
    hoja_contacto(ident, titulo, paginas, ilus)

def _seguro(f, *a):
    try: return f(*a)
    except Exception as ex:
        print("  !", ex, flush=True); return None

def hoja_contacto(ident, titulo, paginas, ilus, por_hoja=24, W=300, H=400):
    HOJAS.mkdir(parents=True, exist_ok=True)
    for old in HOJAS.glob(f"{ident}_*.jpg"): old.unlink()
    try: f = ImageFont.truetype("DejaVuSans-Bold.ttf", 22); fs = ImageFont.truetype("DejaVuSans.ttf", 18)
    except Exception: f = fs = ImageFont.load_default()
    cols = 6
    for h, ini in enumerate(range(0, len(ilus), por_hoja), 1):
        grupo = ilus[ini:ini + por_hoja]
        filas = (len(grupo) + cols - 1) // cols
        hoja = Image.new("RGB", (cols * W, filas * (H + 30) + 40), "white")
        d = ImageDraw.Draw(hoja)
        d.text((10, 8), f"{ident} — {titulo[:90]}", fill="black", font=fs)
        def mini(i):
            fn = CACHE / ident / f"p{i:04d}.jpg"
            if not fn.exists(): fn.write_bytes(get(paginas[i]["servicio"] + f"/full/{W},/0/default.jpg"))
            return fn
        with ThreadPoolExecutor(3) as ex:
            fns = list(ex.map(lambda i: _seguro(mini, i), grupo))
        for k, (i, fn) in enumerate(zip(grupo, fns)):
            x, y = (k % cols) * W, 40 + (k // cols) * (H + 30)
            if fn:
                im = Image.open(fn); im.thumbnail((W - 8, H)); hoja.paste(im, (x + 4, y))
            d.text((x + 6, y + H + 2), f"p. {i}", fill="red", font=f)
        hoja.save(HOJAS / f"{ident}_{h}.jpg", quality=85)

def bajar(clave, ident, pag, recorte=None):
    titulo, meta, paginas = manifiesto(ident)
    p = paginas[int(pag)]
    region = "full"
    if recorte:
        x0, y0, x1, y1 = [float(v) for v in recorte.split(",")]
        region = f"pct:{x0*100:.2f},{y0*100:.2f},{(x1-x0)*100:.2f},{(y1-y0)*100:.2f}"
    db = json.loads(DB.read_text()) if DB.exists() else {}
    lst = db.setdefault(clave, [])
    n = 101 + len(lst)
    d = ROOT / "candidatos" / clave; d.mkdir(parents=True, exist_ok=True)
    fn = d / f"{n}_archive.jpg"
    prev = p["servicio"] + f"/{region}/600,/0/default.jpg"
    fn.write_bytes(get(prev))
    w, h = Image.open(fn).size
    idx = json.loads((CACHE / ident / "indice.json").read_text()) if (CACHE / ident / "indice.json").exists() else {}
    autor = idx.get("autor") or meta.get("Author") or ""
    if isinstance(autor, list): autor = "; ".join(autor)
    ancho = int((p["ancho"] or 0) * ((x1 - x0) if recorte else 1))
    lst.append({"fuente": "archive", "titulo": f"{titulo} (p. {pag})", "n": n,
                "preview": prev, "original": p["servicio"] + f"/{region}/max/0/default.jpg",
                "ancho": ancho, "alto": int(ancho * h / w) if w else None,
                "licencia": "Dominio público (libro anterior a 1929, Internet Archive)",
                "autor": autor, "pagina": f"https://archive.org/details/{ident}/page/n{pag}",
                "query": f"libro {ident}", "archivo": str(fn.relative_to(ROOT))})
    DB.write_text(json.dumps(db, ensure_ascii=False, indent=1))
    print(f"{clave}: candidato {n} <- {ident} p.{pag} {region} ({ancho} px de ancho)")

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit()
    if a[0] == "buscar": buscar(" ".join(a[1:]))
    elif a[0] == "escanear":
        for ident in (LIBROS if a[1:] == ["--lista"] else a[1:]):
            try: escanear(ident)
            except Exception as ex: print(f"! {ident}: {ex}", flush=True)
    elif a[0] == "bajar": bajar(*a[1:])
    else: print(__doc__)
