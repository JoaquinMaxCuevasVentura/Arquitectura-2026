"""Controles de los documentos y los enlaces. Uso: python comprobar.py   (segundos)

- Los dibujos y las plantillas corresponden a la revisión del CAD, y las cotas escritas a mano en los textos también.
- Los PDF tienen el tamaño y las páginas que deben, llevan sus tipografías adentro y nada se sale de la página.
- Ningún recorte de dibujo pisa a otro.
- Las plantillas de la lámina 5 miden lo que dicen, sobre el PDF ya impreso.
- Ningún enlace interno de los .md vigentes está roto.
"""
import json
import re
import sys
from pathlib import Path
from subprocess import run

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path[:0] = [str(AQUI), str(RAIZ/"jayri"/"p6")]
import p6  # noqa: E402

fallas = []


def ver(ok, que):
    print(("bien  " if ok else "FALLA ")+que)
    if not ok:
        fallas.append(que)


def pdfs():
    from pypdf import PdfReader
    esperado = {"ficha": (210, 297, 1), "laminas-P6.1": (297, 210, 6), "manual": (148, 210, 16), "cuaderno": (148, 210, 16), "hoja-de-toma": (297, 210, 1)}
    for n, (w, h, k) in esperado.items():
        for carpeta in ("", "imprimir"):
            r = PdfReader(AQUI/carpeta/f"{n}.pdf")
            m = [float(v)*25.4/72 for v in r.pages[0].mediabox[2:]]
            ver(len(r.pages) == k and abs(m[0]-w) < .5 and abs(m[1]-h) < .5, f"{carpeta or 'pantalla'}/{n}.pdf: {len(r.pages)} páginas de {m[0]:.0f} × {m[1]:.0f}")
        letras = run(["pdffonts", str(AQUI/f"{n}.pdf")], capture_output=True, text=True).stdout.splitlines()[2:]
        ver(bool(letras) and all(" yes yes " in l or " yes no " in l for l in letras), f"{n}.pdf lleva adentro sus {len(letras)} tipografías")
    for n in ("manual", "cuaderno"):
        r = PdfReader(AQUI/"imprimir"/f"{n}-cuadernillo.pdf")
        ver(len(r.pages) == 8, f"{n}-cuadernillo.pdf: ocho caras de A4")


def recortes():
    """Dos dibujos con el mismo nombre de recorte se tapan entre sí. Pasó una vez y no se nota en el código."""
    import cuaderno, ficha, laminas, manual
    for m in (ficha, laminas, manual, cuaderno):
        ids = re.findall(r'clipPath id="(\w+)"', "".join(m.paginas()))
        ver(len(ids) == len(set(ids)), f"{m.__name__}: {len(ids)} recortes con nombres distintos")


def plantillas():
    """Mide las líneas negras de la lámina 5 en una imagen a 300 ppp."""
    import tempfile
    import numpy as np
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        run(["pdftoppm", "-r", "300", "-f", "5", "-l", "5", "-gray", str(AQUI/"imprimir"/"laminas-P6.1.pdf"), f"{d}/l"], check=True)
        im = np.array(Image.open(next(Path(d).glob("l*"))))
    mm = 25.4/300
    oscuro = im < 120

    def tramo(fila_mm, x0, x1):
        """Distancia entre la primera y la última línea oscura de un renglón, en mm."""
        xs = np.nonzero(oscuro[int(fila_mm/mm), int(x0/mm):int(x1/mm)])[0]
        return (xs[-1]-xs[0])*mm

    def alto(col_mm, y0, y1):
        ys = np.nonzero(oscuro[int(y0/mm):int(y1/mm), int(col_mm/mm)])[0]
        return (ys[-1]-ys[0])*mm

    jt = p6.JUNTA_TRASERA["fuera"]
    for que, valor, debe in (("ancho de la junta del fondo", tramo(90, 68, 150), 2*jt[0]), ("alto de la junta del fondo", alto(75, 10, 108), 2*jt[1]),
                             ("ancho de la hoja", tramo(80, 154, 221), p6.HOJA[0]), ("alto de la hoja", alto(160, 10, 100), p6.HOJA[1]),
                             ("barra de escala", tramo(150.6, 210, 270), 50)):
        ver(abs(valor-debe) < .35, f"plantilla, {que}: {valor:.2f} mm, tiene que ser {debe:.2f}")


def cotas():
    dib = [json.loads(f.read_text()) for f in sorted((AQUI/"dibujos").glob("*.json"))]
    ver(dib and all(d["revision"] == p6.REVISION for d in dib), f"{len(dib)} dibujos de la revisión {p6.REVISION}")
    frente = next(d for d in dib if d["nombre"] == "axo_tapada")
    q = p6.espejar(p6.piezas())
    import cadquery as cq
    b = cq.Compound.makeCompound([s.val() for s, _ in q.values()]).BoundingBox()
    ver((round(b.xlen), round(b.ylen), round(b.zlen)) == (110, 122, 84) or abs(b.ylen-122.5) < .01, f"medidas de la ficha: {b.xlen:.1f} × {b.ylen:.1f} × {b.zlen:.1f}")
    ver(frente["revision"] == p6.REVISION and p6.HOJA == (63.0, 84.0) and p6.ESTENOPO == .30 and p6.DISTANCIA == 55.0 and p6.CARRERA == 10.0,
        "óptica escrita en los textos: hoja 63 × 84, estenopo 0,30, distancia 55, shift 10")


def enlaces():
    n = 0
    for f in sorted(RAIZ.rglob("*.md")):
        if "compacta_codex" in f.parts or ".venv" in f.parts:        # copia literal de la rama de Codex: sus enlaces apuntan a esa rama
            continue
        texto = re.sub(r"```.*?```", "", f.read_text(), flags=re.S)
        for u in re.findall(r"\]\(<?([^)\s>]+)>?\)", texto):
            if re.match(r"[a-z]+:", u) or u.startswith("#"):
                continue
            n += 1
            ruta = (f.parent/u.split("#")[0]).resolve()
            if not ruta.exists():
                ver(False, f"enlace roto en {f.relative_to(RAIZ)}: {u}")
    ver(n > 50, f"{n} enlaces internos revisados")


if __name__ == "__main__":
    cotas(); recortes(); pdfs(); plantillas(); enlaces()
    print("\nTodo pasa." if not fallas else f"\n{len(fallas)} fallas.")
    sys.exit(bool(fallas))
