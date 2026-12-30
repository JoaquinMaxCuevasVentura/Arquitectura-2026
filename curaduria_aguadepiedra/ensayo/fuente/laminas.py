#!/usr/bin/env python3
"""Láminas nuevas del ensayo. Siguen la numeración del cuaderno (33 en adelante).

  python3 laminas.py            comprueba la licencia de cada lámina en su fuente, la descarga y escribe laminas.json
  python3 laminas.py 33,40      solo esas

Si la fuente no confirma los derechos, la lámina no entra.
"""
import html, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import curaduria as c

DEST = AQUI.parent / "laminas"
c.IMG = DEST


def lic_loc_editor(ident):
    """Library of Congress: «No known restrictions on publication», sin declaración de dominio público."""
    d = c.get(f"https://www.loc.gov/item/{ident}/", {"fo": "json", "at": "item"}).json()["item"]
    t = json.dumps([d.get(k) for k in ("rights_advisory", "rights", "rights_information")] + [d.get("item", {}).get("rights_advisory")], ensure_ascii=False)
    assert "No known restrictions on publication" in t, t[:300]
    return ("B", "Sin restricciones de publicación conocidas (Library of Congress)", f"https://www.loc.gov/item/{ident}/",
            "La ficha dice «No known restrictions on publication» (JSON del ítem en loc.gov)")


def lic_bhl(ident):
    e = c.get(f"https://archive.org/metadata/{ident}/metadata").json()["result"].get("possible-copyright-status") or ""
    assert e.startswith(("Not in copyright", "Public domain")), e
    return "B", "Sin copyright vigente (Biodiversity Heritage Library)", f"https://archive.org/details/{ident}", f"possible-copyright-status = «{e}» (metadatos de Internet Archive)"


def lic_poma(_):
    t = c.get("https://poma.kb.dk/permalink/2006/poma/info/es/project/project.htm").text
    assert "creativecommons.org/publicdomain/mark/1.0" in t, "sin marca de dominio público"
    return "A", *c.PDM, "La página del proyecto en poma.kb.dk declara Public Domain Mark 1.0"


c.LIC.update(loc_editor=lic_loc_editor, bhl=lic_bhl, poma=lic_poma)

PAN = "https://tile.loc.gov/storage-services/master/pnp/pan/6a24000/"
SMVK = "https://collections.smvk.se/carlotta-vkm/web/image/zoom/{}/image.jpg"
ORB = "https://archive.org/download/voyagedanslamriq81847orbi/page/n{}.jpg"
POMA = "http://img.kb.dk/ha/manus/POMA/poma550/POMA{}v.jpg"
KB = "Det Kongelige Bibliotek, Copenhague, GKS 2232 4º"
VKM = "Världskulturmuseet, Gotemburgo (SMVK), por medio de Europeana"
ORBL = "Biodiversity Heritage Library, por medio de Internet Archive"


def L(n, slug, titulo, autoria, fecha, tecnica, repo, url, archivo, verif, **k):
    return dict(n=n, slug=slug, titulo=titulo, autoria=autoria, fecha=fecha, tecnica=tecnica, repositorio=repo, url=url,
                archivos={"": archivo}, verificacion=verif, verso="", nota="", **k)


LAMINAS = [
    L(33, "isla-de-la-luna", "Island of the Moon, Lake Titicaca, Bolivia", "I. F. Scheeler", "c. 1915", "Panorámica fotográfica", "Library of Congress",
      "https://www.loc.gov/item/2007663105/", PAN + "6a24200/6a24285u.tif", ("loc_editor", "2007663105")),
    L(34, "desde-la-isla-de-la-luna", "Lake Titicaca from the Island of the Moon", "I. F. Scheeler", "c. 1915", "Panorámica fotográfica", "Library of Congress",
      "https://www.loc.gov/item/2007663103/", PAN + "6a24200/6a24257u.tif", ("loc_editor", "2007663103")),
    L(35, "la-paz-ciudad", "La Paz, Bolivia", "I. F. Scheeler", "c. 1915", "Panorámica fotográfica", "Library of Congress",
      "https://www.loc.gov/item/2007663110/", PAN + "6a24300/6a24383u.tif", ("loc_editor", "2007663110")),
    L(36, "la-paz-desde-el-borde", "La Paz, Bolivia", "I. F. Scheeler", "c. 1915", "Panorámica fotográfica", "Library of Congress",
      "https://www.loc.gov/item/2007663107/", PAN + "6a24000/6a24013u.tif", ("loc_editor", "2007663107")),
    L(37, "medias-lunas-de-cahuapi", "Medias lunas de arenisca, Cahuapi", "Expedición de Erland Nordenskiöld", "1913–1914", "Fotografía de objeto", VKM,
      "https://www.europeana.eu/item/91609/SMVK_VKM_fotografi_1978877", SMVK.format(1979029), ("europeana", "91609/SMVK_VKM_fotografi_1978877")),
    L(38, "balsa-en-el-titicaca", "Balsa en el Titicaca", "Luis D. Gismondi", "antes de 1928", "Fotografía", VKM,
      "https://www.europeana.eu/item/91609/SMVK_VKM_fotografi_1302752", SMVK.format(1304336), ("europeana", "91609/SMVK_VKM_fotografi_1302752")),
    L(39, "lloro-sangre-la-piedra", "El noveno capitán, Inga Urcon", "Felipe Guaman Poma de Ayala", "1615", "Dibujo a tinta", KB,
      "https://poma.kb.dk/permalink/2006/poma/161/es/text/", POMA.format("0161"), ("poma", None)),
    L(40, "astrologo-poeta", "Astrólogo, poeta que sabe", "Felipe Guaman Poma de Ayala", "1615", "Dibujo a tinta", KB,
      "https://poma.kb.dk/permalink/2006/poma/897/es/text/", POMA.format("0897"), ("poma", None)),
    L(41, "paso-del-san-mateo", "Vue d'un passage sur le Rio St. Mateo", "Alcide d'Orbigny", "1835–1847", "Litografía", ORBL,
      "https://archive.org/details/voyagedanslamriq81847orbi", ORB.format(46), ("bhl", "voyagedanslamriq81847orbi")),
    L(42, "estrecho-de-tiquina", "Vue du détroit de Tiquina, sur le Lac de Titicaca", "Alcide d'Orbigny", "1835–1847", "Litografía", ORBL,
      "https://archive.org/details/voyagedanslamriq81847orbi", ORB.format(52), ("bhl", "voyagedanslamriq81847orbi")),
]


def main():
    solo = {int(x) for x in sys.argv[1].split(",")} if len(sys.argv) > 1 else None
    DEST.mkdir(exist_ok=True)
    pedidas = [p for p in LAMINAS if not solo or p["n"] in solo]
    with ThreadPoolExecutor(5) as ex:
        filas = {f["n"]: f for f in ex.map(c.procesar, pedidas) if f}
    for f in filas.values():
        for a in f["archivos"]:
            a["archivo"] = a["archivo"].replace("imagenes/", "ensayo/laminas/")
        for k in ("verso", "nota", "bolivia"):
            f.pop(k, None)
    sal = AQUI.parent / "laminas.json"
    if solo and sal.exists():
        filas = {**{f["n"]: f for f in json.loads(sal.read_text(encoding="utf-8"))}, **filas}
    sal.write_text(json.dumps(sorted(filas.values(), key=lambda f: f["n"]), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(filas), "láminas en laminas.json")


if __name__ == "__main__":
    main()
