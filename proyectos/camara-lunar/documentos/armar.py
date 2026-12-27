"""Arma los PDF de Jayri: HTML y CSS, impresos con Chromium. Uso: python armar.py [ficha laminas manual cuaderno hoja]

Deja en esta carpeta la versión de pantalla, con fondo hueso, y en `imprimir/` la de fondo blanco. El manual y
el cuaderno salen además como cuadernillo A4 para doblar.
"""
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI), str(AQUI.parent/"jayri"/"p6")]
import cuaderno  # noqa: E402
import ficha  # noqa: E402
import hoja  # noqa: E402
import laminas  # noqa: E402
import manual  # noqa: E402

DOCUMENTOS = {   # nombre: (función que da las páginas, tamaño de página, título, ¿cuadernillo?)
    "ficha": (ficha.paginas, "210mm 297mm", "Jayri · ficha", False),
    "laminas-P6.1": (laminas.paginas, "297mm 210mm", "Jayri P6.1 · láminas de taller", False),
    "manual": (manual.paginas, "148mm 210mm", "Jayri · manual", True),
    "cuaderno": (cuaderno.paginas, "148mm 210mm", "Jayri no es una ventana", True),
    "hoja-de-toma": (hoja.paginas, "297mm 210mm", "Jayri · hoja de toma", False),
}


def chromium():
    for c in (os.environ.get("CHROMIUM"), "google-chrome", "chromium", "chromium-browser", "chrome"):
        if c and (shutil.which(c) or Path(c).exists()):
            return shutil.which(c) or c
    sys.exit("Falta Chromium o Chrome. Se puede indicar con la variable CHROMIUM.")


def _pdf(clave, cuerpo, medida, titulo, imprenta, destino, extra=""):
    html = (f'<!doctype html><html lang="es" class="{"imprenta" if imprenta else ""}"><head><meta charset="utf-8"><title>{titulo}</title>'
            f'<link rel="stylesheet" href="estilo.css"><style>@page{{size:{medida};margin:0}}{extra}</style></head><body>{cuerpo}</body></html>')
    fuente, perfil = AQUI/f"_{clave}.html", AQUI/f"_perfil_{clave}"
    fuente.write_text(html)
    destino.unlink(missing_ok=True)
    try:
        r = subprocess.run([chromium(), "--headless", "--no-sandbox", "--disable-gpu", "--disable-background-networking", "--disable-component-update",
                            f"--user-data-dir={perfil}", "--no-pdf-header-footer", "--virtual-time-budget=8000", f"--print-to-pdf={destino}",
                            fuente.as_uri()], capture_output=True, text=True, timeout=110)
        if r.returncode or not destino.exists():
            raise RuntimeError(r.stderr[-800:])
    finally:
        shutil.rmtree(perfil, ignore_errors=True)
        if not os.environ.get("DEJAR_HTML"):
            fuente.unlink()


def imprimir(nombre, imprenta):
    f, medida, titulo, _ = DOCUMENTOS[nombre]
    destino = AQUI/("imprimir" if imprenta else "")/f"{nombre}.pdf"
    destino.parent.mkdir(exist_ok=True)
    clave = nombre+("_imprenta" if imprenta else "")
    paginas = f()
    if "TEXTO" not in paginas:
        _pdf(clave, "".join(paginas), medida, titulo, imprenta, destino)
        return destino
    _con_texto(clave, paginas, medida, titulo, imprenta, destino)
    return destino


def _con_texto(clave, paginas, medida, titulo, imprenta, destino):
    """El texto corrido se pagina solo, sin fondo; el fondo se pone debajo. Se completa a múltiplo de cuatro páginas."""
    from pypdf import PdfReader, PdfWriter
    i = paginas.index("TEXTO")
    p1, p2, p3 = (AQUI/f"_{clave}_{n}.pdf" for n in "abc")
    _pdf(clave+"a", "".join(paginas[:i]+paginas[i+1:]), medida, titulo, imprenta, p1)
    margen = (f"@page{{size:{medida};margin:17mm 0 17mm 0;@bottom-center{{content:counter(page);font:400 6.8pt Mono;color:#6d6961;padding-bottom:4mm}}}}"
              f"html,body{{background:none;counter-reset:page {i}}}")
    _pdf(clave+"b", cuaderno.texto(), medida, titulo, imprenta, p2, margen)
    _pdf(clave+"c", '<section class="pagina a5"></section>', medida, titulo, imprenta, p3)
    marcos, cuerpo, w = PdfReader(p1), PdfReader(p2), PdfWriter()
    todas = [marcos.pages[k] for k in range(i)]
    for q in cuerpo.pages:
        fondo = PdfReader(p3).pages[0]
        fondo.merge_page(q)
        todas.append(fondo)
    finales = [marcos.pages[k] for k in range(i, len(marcos.pages))]
    while (len(todas)+len(finales)) % 4:
        todas.append(PdfReader(p3).pages[0])
    for q in todas+finales:
        w.add_page(q)
    w.add_metadata({"/Title": titulo})
    w.compress_identical_objects()
    w.write(destino)
    for p in (p1, p2, p3):
        p.unlink()


def cuadernillo(origen):
    """Dos páginas A5 por cara de A4, en el orden que piden al doblar y engrapar por el medio."""
    from pypdf import PageObject, PdfReader, PdfWriter, Transformation
    r, w = PdfReader(origen), PdfWriter()
    n, (a, h) = len(r.pages), (float(r.pages[0].mediabox.width), float(r.pages[0].mediabox.height))
    total = -(-n//4)*4
    for i in range(total//2):
        par = (total-1-i, i) if i % 2 == 0 else (i, total-1-i)
        cara = PageObject.create_blank_page(width=2*a, height=h)
        for lado, k in enumerate(par):
            if k < n:
                cara.merge_transformed_page(r.pages[k], Transformation().translate(lado*a, 0))
        w.add_page(cara)
    destino = origen.with_name(origen.stem+"-cuadernillo.pdf")
    w.write(destino)
    return destino


def main():
    pedidos = [n for n in DOCUMENTOS if not sys.argv[1:] or any(n.startswith(a) for a in sys.argv[1:])]
    with ThreadPoolExecutor(3) as ex:
        for d in ex.map(lambda t: imprimir(*t), [(n, i) for n in pedidos for i in (False, True)]):
            print(d.relative_to(AQUI))
    for n in pedidos:
        if DOCUMENTOS[n][3]:
            print(cuadernillo(AQUI/"imprimir"/f"{n}.pdf").relative_to(AQUI))


if __name__ == "__main__":
    main()
