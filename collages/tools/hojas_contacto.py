"""Hojas de contacto para elegir candidatos.
Por cada elemento: a la izquierda el recorte del collage original (referencia),
a la derecha los candidatos numerados con fuente y licencia.
Salida: hojas_contacto/<collage>_<n>.jpg (6 elementos por hoja)
"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "hojas_contacto"; OUT.mkdir(exist_ok=True)
CELDA, ALTO_TXT, FILAS_POR_HOJA, MAX_CAND = 300, 44, 6, 8
f_big = ImageFont.load_default(size=22)
f_small = ImageFont.load_default(size=15)


def cargar_candidatos():
    """candidatos.json (buscar.py) + libros.json (libros_ia.py, candidatos n >= 101)."""
    db = json.loads((ROOT / "candidatos" / "candidatos.json").read_text())
    lib = ROOT / "candidatos" / "libros.json"
    if lib.exists():
        for k, v in json.loads(lib.read_text()).items():
            db.setdefault(k, []).extend(v)
    return db

def miniatura(path_or_img, size=CELDA):
    im = path_or_img if isinstance(path_or_img, Image.Image) else Image.open(path_or_img)
    im = ImageOps.exif_transpose(im).convert("RGB")
    im.thumbnail((size, size))
    lienzo = Image.new("RGB", (size, size), (235, 235, 235))
    lienzo.paste(im, ((size - im.width) // 2, (size - im.height) // 2))
    return lienzo

def main():
    m = json.loads((ROOT / "manifest.json").read_text())
    db = cargar_candidatos()
    filtro = set(sys.argv[1:])
    for c in m["collages"]:
        if filtro and c["id"] not in filtro: continue
        orig = Image.open(ROOT / c["archivo"]).convert("RGB")
        filas = [e for e in c["elementos"] if e["accion"] == "buscar"]
        for h in range(0, len(filas), FILAS_POR_HOJA):
            grupo = filas[h:h + FILAS_POR_HOJA]
            W = 20 + (CELDA + 12) * (MAX_CAND + 1)
            H = 20 + len(grupo) * (CELDA + ALTO_TXT + 30)
            hoja = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(hoja)
            y = 20
            for e in grupo:
                d.text((20, y), f'{e["id"]}  {e["nombre"]}', fill="black", font=f_big)
                y += 28
                ref = miniatura(orig.crop(e["bbox"]))
                hoja.paste(ref, (20, y)); d.rectangle([20, y, 20 + CELDA, y + CELDA], outline=(255, 120, 0), width=4)
                d.text((24, y + CELDA + 4), "ORIGINAL IA", fill=(255, 120, 0), font=f_small)
                for i, r in enumerate(db.get(f'{c["id"]}/{e["id"]}', [])[:MAX_CAND]):
                    x = 20 + (CELDA + 12) * (i + 1)
                    try:
                        hoja.paste(miniatura(ROOT / r["archivo"]), (x, y))
                    except Exception:
                        continue
                    d.rectangle([x, y, x + 34, y + 26], fill="black")
                    d.text((x + 5, y + 2), str(r["n"]), fill="white", font=f_big)
                    lic = r["licencia"][:22]
                    tam = f'{r["ancho"]}x{r["alto"]}' if r.get("ancho") else ""
                    d.text((x, y + CELDA + 4), f'{r["fuente"][:22]}', fill="black", font=f_small)
                    d.text((x, y + CELDA + 20), f'{lic} {tam}', fill=(90, 90, 90), font=f_small)
                y += CELDA + ALTO_TXT
            fn = OUT / f'{c["id"]}_{h // FILAS_POR_HOJA + 1}.jpg'
            hoja.save(fn, quality=85); print(fn)

if __name__ == "__main__":
    main()
