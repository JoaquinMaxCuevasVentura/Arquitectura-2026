"""Busca candidatos con licencia abierta para cada elemento 'buscar' del manifest.
Uso: python3 tools/buscar.py [collage_id ...] [--faltantes]  (--faltantes: solo elementos con < 3 candidatos)
Salida: candidatos/<collage>/<elemento>/*.jpg (vistas previas) + candidatos/candidatos.json
Fuentes: Library of Congress (HABS/HAER), Wikimedia Commons, Openverse, Art Institute of Chicago, Cleveland Museum of Art.
"""
import json, sys, time, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "candidatos"
UA = "CollageResearch/0.1 (educational art project; python-urllib)"
POR_FUENTE = 6
MINIMO = 6
LICENCIAS_OK = ("cc0", "pdm", "public domain", "by", "cc by", "cc-by", "by-sa", "cc by-sa")

_ultimo = {}

def _espera_429(e):
    """Segundos a esperar según el servidor (Retry-After o el texto de Openverse)."""
    import re
    ra = e.headers.get("Retry-After") if e.headers else None
    if ra and ra.isdigit():
        return int(ra) + 1
    try:
        m = re.search(r"available in (\d+) seconds", e.read().decode("utf8", "ignore"))
        if m: return int(m.group(1)) + 1
    except Exception:
        pass
    return 30

def get(url, binary=False, tries=10):
    host = urllib.parse.urlparse(url).netloc
    for i in range(tries):
        espera = 1.5 - (time.time() - _ultimo.get(host, 0))   # ritmo mínimo por servidor
        if espera > 0: time.sleep(espera)
        _ultimo[host] = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=40) as r:
                data = r.read()
            return data if binary else json.loads(data)
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < tries - 1:
                t = min(_espera_429(e), 180)
                print(f"   (esperando {t}s: {host} pide pausa)", flush=True)
                time.sleep(t); continue
            raise
        except Exception:
            if i < tries - 1: time.sleep(3); continue
            raise

def wikimedia(q, n):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
         "gsrsearch": f"{q} filetype:bitmap", "gsrlimit": n, "prop": "imageinfo",
         "iiprop": "url|size|extmetadata", "iiurlwidth": 500}
    d = get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p))
    res = []
    for pg in sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 0)):
        ii = pg["imageinfo"][0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        res.append({"fuente": "wikimedia", "titulo": pg["title"], "preview": ii["thumburl"], "original": ii["url"],
                    "ancho": ii["width"], "alto": ii["height"], "licencia": lic,
                    "autor": md.get("Artist", {}).get("value", ""), "pagina": ii["descriptionurl"]})
    return res

def openverse(q, n):
    p = {"q": q, "license": "cc0,pdm,by,by-sa", "page_size": n, "mature": "false"}
    d = get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(p))
    return [{"fuente": "openverse/" + r.get("source", ""), "titulo": r.get("title", ""),
             "preview": f'https://api.openverse.org/v1/images/{r["id"]}/thumb/', "original": r["url"],
             "ancho": r.get("width"), "alto": r.get("height"),
             "licencia": f'{r["license"]} {r.get("license_version") or ""}'.strip(),
             "autor": r.get("creator") or "", "pagina": r.get("foreign_landing_url")} for r in d["results"]]

def aic(q, n):
    p = {"q": q, "limit": n, "fields": "id,title,artist_display,image_id,is_public_domain,thumbnail",
         "query[term][is_public_domain]": "true"}
    d = get("https://api.artic.edu/api/v1/artworks/search?" + urllib.parse.urlencode(p))
    res = []
    for r in d["data"]:
        if not r.get("image_id"): continue
        base = f'https://www.artic.edu/iiif/2/{r["image_id"]}/full'
        t = r.get("thumbnail") or {}
        res.append({"fuente": "aic", "titulo": r["title"], "preview": f"{base}/600,/0/default.jpg",
                    "original": f"{base}/3000,/0/default.jpg", "ancho": t.get("width"), "alto": t.get("height"),
                    "licencia": "CC0 (dominio público)", "autor": r.get("artist_display", ""),
                    "pagina": f'https://www.artic.edu/artworks/{r["id"]}'})
    return res

def cleveland(q, n):
    p = {"q": q, "limit": n, "has_image": 1, "cc0": 1}
    d = get("https://openaccess-api.clevelandart.org/api/artworks/?" + urllib.parse.urlencode(p))
    res = []
    for r in d["data"]:
        im = r.get("images") or {}
        web, big = im.get("web") or {}, im.get("print") or im.get("full") or im.get("web") or {}
        if not web.get("url"): continue
        res.append({"fuente": "cleveland", "titulo": r["title"], "preview": web["url"], "original": big.get("url"),
                    "ancho": int(big.get("width") or 0), "alto": int(big.get("height") or 0),
                    "licencia": "CC0", "autor": "; ".join(c.get("description", "") for c in r.get("creators", [])),
                    "pagina": r.get("url")})
    return res

SOLO_FALTANTES = False
def loc(q, n):
    """Library of Congress, colección HABS/HAER/HALS: fotos y planos de arquitectura, dominio público."""
    p = {"q": q, "co": "hh", "fo": "json", "c": n}
    d = get("https://www.loc.gov/pictures/search/?" + urllib.parse.urlencode(p))
    res = []
    for r in d.get("results", []):
        im = r.get("image") or {}
        full = im.get("full")
        if not full: continue
        grande = full[:-5] + "v.jpg" if full.endswith("r.jpg") else full
        res.append({"fuente": "loc-habs", "titulo": r.get("title", ""), "preview": full, "original": grande,
                    "ancho": None, "alto": None, "licencia": "Public domain (HABS/HAER)",
                    "autor": "Historic American Buildings Survey", "pagina": (r.get("links") or {}).get("item")})
    return res

FUENTES = {"loc": loc, "wikimedia": wikimedia, "openverse": openverse, "aic": aic, "cleveland": cleveland}

def licencia_ok(lic):
    l = lic.lower()
    return any(k in l for k in LICENCIAS_OK) and "nc" not in l.split() and "-nc" not in l and "nd" not in l.split()

def main():
    m = json.loads((ROOT / "manifest.json").read_text())
    global SOLO_FALTANTES
    SOLO_FALTANTES = "--faltantes" in sys.argv
    filtro = {a for a in sys.argv[1:] if not a.startswith("--")}
    db_path = OUT / "candidatos.json"
    db = json.loads(db_path.read_text()) if db_path.exists() else {}
    for c in m["collages"]:
        if filtro and c["id"] not in filtro: continue
        for e in c["elementos"]:
            if e["accion"] != "buscar": continue
            key = f'{c["id"]}/{e["id"]}'
            if SOLO_FALTANTES and len(db.get(key, [])) >= 3: continue
            cands, vistos = [], set()
            for q in e["queries"]:
                for f in e["fuentes"]:
                    try:
                        for r in FUENTES[f](q, POR_FUENTE):
                            if r["original"] in vistos or not licencia_ok(r["licencia"]): continue
                            vistos.add(r["original"]); r["query"] = q; cands.append(r)
                    except Exception as ex:
                        print(f"  ! {f} '{q}': {ex}")
                    if len(cands) >= MINIMO: break
                if len(cands) >= MINIMO: break
            d = OUT / c["id"] / e["id"]; d.mkdir(parents=True, exist_ok=True)
            ok = []
            for i, r in enumerate(cands, 1):
                fn = d / f'{i:02d}_{r["fuente"].split("/")[0]}.jpg'
                for u in (r["preview"], r["original"]):
                    try:
                        fn.write_bytes(get(u, binary=True, tries=6)); time.sleep(0.5)
                        r["archivo"] = str(fn.relative_to(ROOT)); r["n"] = i; ok.append(r); break
                    except Exception as ex:
                        print(f"  ! preview {u[:80]}: {ex}")
            db[key] = ok
            print(flush=True, *[f"{key:28s} {e['nombre'][:45]:45s} {len(ok)} candidatos"])
            db_path.write_text(json.dumps(db, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
