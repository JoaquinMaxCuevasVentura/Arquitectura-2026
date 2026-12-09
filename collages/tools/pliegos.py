"""Genera el PDF de impresión de cada collage, a escala real, en hojas A4.

Uso: python3 tools/pliegos.py [collage_id ...]
Lee manifest.json y seleccion.json ({"<collage>/<elemento>": n_candidato}).
Salida: imprimir/<collage>.pdf con:
  1. Guía de montaje: el original IA al tamaño final, con cada pieza numerada.
  2. Plantilla: solo los contornos numerados, para usar como base y trazar.
  3. Pliegos de recorte: cada imagen elegida a su tamaño exacto, con sangrado
     extra alrededor (línea punteada = tamaño exacto del recuadro).
  4. Materiales: piezas a fabricar a mano con sus medidas.
  5. Fuentes y licencias.
Imprimir siempre al 100 % ("tamaño real", sin "ajustar a página").
"""
import io, json, sys, time, urllib.request, urllib.parse
from pathlib import Path
from PIL import Image, ImageOps
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "candidatos" / "_alta"
OUT = ROOT / "imprimir"
UA = "CollageResearch/0.1 (educational art project; python-urllib)"
DPI = 300
SANGRADO = 0.12      # 12 % extra por lado, para tener margen al recortar
MARGEN = 8 * mm
GAP = 6 * mm


def cargar_candidatos():
    """candidatos.json (buscar.py) + libros.json (libros_ia.py, candidatos n >= 101)."""
    db = json.loads((ROOT / "candidatos" / "candidatos.json").read_text())
    lib = ROOT / "candidatos" / "libros.json"
    if lib.exists():
        for k, v in json.loads(lib.read_text()).items():
            db.setdefault(k, []).extend(v)
    return db

def descargar(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for i in range(8):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            ra = e.headers.get("Retry-After") if e.headers else None
            if e.code in (403, 404) or i >= 4: raise
            time.sleep(min(int(ra) + 1 if ra and ra.isdigit() else 15 * (i + 1), 120))
        except Exception:
            time.sleep(5 * (i + 1))
    raise RuntimeError(url)

def wikimedia_ancho(url_original, ancho):
    """URL de miniatura estándar de Commons (anchos permitidos por Wikimedia)."""
    estandar = [1280, 1920, 2560, 3840]
    w = next((s for s in estandar if s >= ancho), estandar[-1])
    titulo = urllib.parse.unquote(url_original.rsplit("/", 1)[1])
    p = {"action": "query", "format": "json", "titles": "File:" + titulo, "prop": "imageinfo",
         "iiprop": "url", "iiurlwidth": w}
    d = json.loads(descargar("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    pg = next(iter(d["query"]["pages"].values()))
    return pg["imageinfo"][0].get("thumburl") or url_original

def imagen_alta(cand, px_necesarios, key, caja_px=None):
    CACHE.mkdir(parents=True, exist_ok=True)
    fn = CACHE / (key.replace("/", "_") + f'_{cand["n"]}.jpg')
    if fn.exists():
        return Image.open(fn)
    local = ROOT / cand.get("archivo", "_")
    if local.is_file():
        im = ImageOps.exif_transpose(Image.open(local)).convert("RGB")
        cw, ch = caja_px or (px_necesarios, px_necesarios)
        if min(im.width / cw, im.height / ch) * 1.5 >= 1:   # la vista previa ya da >= 200 dpi
            im.save(fn, quality=92); return im
    urls = []
    if cand["fuente"] == "wikimedia" and (cand.get("ancho") or 0) > px_necesarios:
        try: urls.append(wikimedia_ancho(cand["original"], px_necesarios))
        except Exception: pass
    urls += [cand["original"], cand["preview"]]
    for u in urls:
        try:
            im = Image.open(io.BytesIO(descargar(u)))
            im = ImageOps.exif_transpose(im).convert("RGB")
            im.save(fn, quality=92)
            return im
        except Exception as ex:
            print(f"   (no se pudo {u[:70]}: {ex})")
    if local.is_file():
        print("   (uso la vista previa local)")
        return ImageOps.exif_transpose(Image.open(local)).convert("RGB")
    raise RuntimeError(f"sin imagen para {key}")

def cubrir(im, w_px, h_px):
    """Recorta la imagen al centro para llenar exactamente w x h (como CSS cover)."""
    return ImageOps.fit(im, (max(1, int(w_px)), max(1, int(h_px))), Image.LANCZOS)

def tamano_final(w_px, h_px):
    """Orientación y escala (mm por px) que maximizan el collage dentro de un A4."""
    mejor = None
    for pag in (A4, landscape(A4)):
        aw, ah = pag[0] - 2 * MARGEN, pag[1] - 2 * MARGEN
        s = min(aw / w_px, ah / h_px)
        if not mejor or s > mejor[1]:
            mejor = (pag, s)
    return mejor

def etiqueta(c, x, y, txt, size=7):
    c.setFont("Helvetica", size); c.setFillGray(0); c.drawString(x, y, txt)

def main():
    m = json.loads((ROOT / "manifest.json").read_text())
    db = cargar_candidatos()
    sel_path = ROOT / "seleccion.json"
    sel = json.loads(sel_path.read_text()) if sel_path.exists() else {}
    OUT.mkdir(exist_ok=True)
    filtro = set(sys.argv[1:])
    for col in m["collages"]:
        if filtro and col["id"] not in filtro: continue
        orig = Image.open(ROOT / col["archivo"]).convert("RGB")
        W, H = orig.size
        pag, s = tamano_final(W, H)            # s = puntos PDF por px del original
        ox = (pag[0] - W * s) / 2; oy = (pag[1] - H * s) / 2
        ancho_mm, alto_mm = W * s / mm, H * s / mm
        pdf = canvas.Canvas(str(OUT / f'{col["id"]}.pdf'), pagesize=A4)
        pdf.setTitle(f'Collage {col["id"]} - pliegos de impresión')

        def caja(e):
            x0, y0, x1, y1 = e["bbox"]
            return ox + x0 * s, oy + (H - y1) * s, (x1 - x0) * s, (y1 - y0) * s

        # 1-2. Guía y plantilla
        for modo in ("guia", "plantilla"):
            pdf.setPageSize(pag)
            if modo == "guia":
                pdf.drawImage(ImageReader(orig), ox, oy, W * s, H * s)
            pdf.setLineWidth(0.4); pdf.setStrokeGray(0.2); pdf.rect(ox, oy, W * s, H * s)
            for e in col["elementos"]:
                x, y, w, h = caja(e)
                if modo == "plantilla" or e["accion"] == "buscar":
                    pdf.setStrokeColorRGB(*((0, .35, 1) if e["accion"] == "buscar" else (1, .5, 0)))
                    pdf.setDash(2, 2) if e["accion"] == "fabricar" else pdf.setDash()
                    pdf.rect(x, y, w, h)
                pdf.setFillColorRGB(1, 1, 1); pdf.rect(x, y + h - 9, 9, 9, fill=1, stroke=0)
                etiqueta(pdf, x + 2, y + h - 7, e["id"], 7)
            pdf.setDash()
            titulo = "GUÍA DE MONTAJE" if modo == "guia" else "PLANTILLA (contornos)"
            etiqueta(pdf, MARGEN, pag[1] - MARGEN + 2, f'{col["id"]} - {titulo} - tamaño final {ancho_mm:.0f} x {alto_mm:.0f} mm - imprimir al 100 %', 7)
            pdf.showPage()

        # 3. Pliegos de recorte (A4 vertical, empaquetado por filas)
        pdf.setPageSize(A4)
        piezas, fuentes, faltan = [], [], []
        for e in col["elementos"]:
            if e["accion"] != "buscar": continue
            key = f'{col["id"]}/{e["id"]}'
            n = sel.get(key)
            cand = next((r for r in db.get(key, []) if r["n"] == n), None)
            if n == "ref" and e.get("referencia"):
                # imagen aportada por el autor (ver nota de licencia en el manifest)
                cand = {"n": "ref", "fuente": "referencia del autor", "titulo": e["nombre"],
                        "licencia": "por confirmar", "autor": "", "pagina": e["referencia"],
                        "original": "", "preview": ""}
                (CACHE).mkdir(parents=True, exist_ok=True)
                Image.open(ROOT / e["referencia"]).convert("RGB").save(CACHE / (key.replace("/", "_") + "_ref.jpg"))
            if not cand:
                faltan.append(e); continue
            _, _, w, h = caja(e)
            bw, bh = w * (1 + 2 * SANGRADO), h * (1 + 2 * SANGRADO)
            lim_w, lim_h = A4[0] - 2 * MARGEN, A4[1] - 2 * MARGEN - 12
            k = min(1, lim_w / bw, lim_h / bh)   # si no cabe con sangrado, se reduce el sangrado
            bw, bh = max(bw * k, w), max(bh * k, h)
            px = max(bw, bh) / 72 * DPI
            print(f'  {key}: {w / mm:.0f}x{h / mm:.0f} mm, candidato {n} ({cand["fuente"]})')
            im = imagen_alta(cand, int(px), key, (bw / 72 * DPI, bh / 72 * DPI))
            res = min(im.width / (bw / 72), im.height / (bh / 72))
            img = cubrir(im, bw / 72 * DPI, bh / 72 * DPI)
            if "grises" in e.get("nota", ""):
                img = ImageOps.grayscale(img).convert("RGB")
            piezas.append((e, img, w, h, bw, bh, res))
            fuentes.append((e, cand))
        piezas.sort(key=lambda p: -p[5])
        x, y, fila_h = MARGEN, A4[1] - MARGEN, 0
        def nueva_pagina():
            pdf.showPage(); pdf.setPageSize(A4)
        hay = False
        for e, img, w, h, bw, bh, res in piezas:
            if x + bw > A4[0] - MARGEN:
                x, y, fila_h = MARGEN, y - fila_h - GAP - 10, 0
            if y - bh - 10 < MARGEN:
                nueva_pagina(); x, y, fila_h = MARGEN, A4[1] - MARGEN, 0
            hay = True
            pdf.drawImage(ImageReader(img), x, y - bh, bw, bh)
            # contorno exacto del recuadro (centrado dentro del sangrado)
            pdf.setDash(3, 2); pdf.setLineWidth(0.6); pdf.setStrokeColorRGB(1, 1, 1)
            pdf.rect(x + (bw - w) / 2, y - bh + (bh - h) / 2, w, h)
            pdf.setDash(); pdf.setStrokeGray(0); pdf.setLineWidth(0.3)
            aviso = "  ¡baja resolución!" if res < 150 else ""
            etiqueta(pdf, x, y - bh - 8, f'{col["id"][:2]}-{e["id"]}  {e["nombre"][:38]}  ({w / mm:.0f}x{h / mm:.0f} mm, {res:.0f} dpi){aviso}', 6)
            x += bw + GAP; fila_h = max(fila_h, bh)
        if hay: nueva_pagina()

        # 4. Materiales y 5. fuentes
        lineas = [f'{col["id"]} - MATERIALES A FABRICAR (tamaño final {ancho_mm:.0f} x {alto_mm:.0f} mm)', ""]
        for e in col["elementos"]:
            if e["accion"] == "fabricar":
                _, _, w, h = caja(e)
                lineas.append(f'[{e["id"]}] {e["nombre"]} - aprox. {w / mm:.0f} x {h / mm:.0f} mm - {e.get("material", "")}')
        if faltan:
            lineas += ["", "SIN IMAGEN ELEGIDA TODAVÍA (buscar a mano o fabricar):"]
            for e in faltan:
                _, _, w, h = caja(e)
                lineas.append(f'[{e["id"]}] {e["nombre"]} - {w / mm:.0f} x {h / mm:.0f} mm')
        lineas += ["", "FUENTES Y LICENCIAS"]
        for e, r in fuentes:
            import re, html
            autor = html.unescape(re.sub(r"<[^>]+>", "", r.get("autor") or "")).strip()[:60]
            lineas.append(f'[{e["id"]}] {r["titulo"][:70]} - {autor} - {r["licencia"]} - {r["fuente"]}')
            lineas.append(f'      {r.get("pagina") or r["original"]}')
        y = A4[1] - MARGEN
        for ln in lineas:
            if y < MARGEN:
                pdf.showPage(); y = A4[1] - MARGEN
            etiqueta(pdf, MARGEN, y, ln, 7.5 if ln.isupper() else 7); y -= 11
        pdf.showPage(); pdf.save()
        print(OUT / f'{col["id"]}.pdf', f"({len(piezas)} piezas, {len(faltan)} sin elegir)")

if __name__ == "__main__":
    main()
