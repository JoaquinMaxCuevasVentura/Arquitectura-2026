"""El cuaderno: por qué la cámara es así y qué puede recibir la imagen. Sale de los mismos .md del repositorio,
así que no hay dos versiones del texto. Los enlaces de la web pasan a notas numeradas."""
import re
from pathlib import Path

from lienzo import JUNTA, TINTA, Lienzo

RAIZ = Path(__file__).resolve().parent.parent
CARTON = "var(--carton)"
FUENTES = [("concepto/marco.md", None), ("investigacion/soportes.md", "Otra piel para la hoja")]


def _cuerpo():
    import markdown
    notas, partes = [], []

    def enlace(m):
        texto, url = m.group(1), m.group(2)
        if not url.startswith("http"):
            return texto
        if url not in notas:
            notas.append(url)
        return f"{texto}<sup>{notas.index(url)+1}</sup>"

    for ruta, titulo in FUENTES:
        t = (RAIZ/ruta).read_text()
        t = re.sub(r"\[([^\]]+)\]\((<?[^)\s]+>?)\)", enlace, t)
        t = re.sub(r"\n(?=(?:- |\d+\. |\|))(?<!\n\n)", "\n", t)
        h = markdown.markdown(t, extensions=["tables", "sane_lists"])
        if titulo:
            h = re.sub(r"<h1>.*?</h1>", f"<h1>{titulo}</h1>", h, count=1)
        h = re.sub(r"<h3>(\d)\. (.*?)</h3>", r"<h3><span>(\1)</span> \2</h3>", h)
        h = re.sub(r"<p><em>((?:De|Contra|Del) .*?)</em></p>", r'<p class="origen"><em>\1</em></p>', h)
        h = re.sub(r"<p><em>((?:De|Del)\b.*?)</p>", r'<p class="origen"><em>\1</p>', h)
        partes.append(h)
    lista = "".join(f"<li>{u}</li>" for u in notas)
    return "".join(partes)+f'<h2>Notas</h2><ol class="notas">{lista}</ol>'


def texto():
    return f'<div class="cu">{_cuerpo()}</div>'


def portada():
    s = Lienzo(148, 210)
    tonos = dict(nucleo="#4a4742", carro="#77726a", bocina="#77726a", puerta="#6a665e", presor="#8d887d", frente="#e6e0d2", soporte="#8d8172", lamina=TINTA,
                 aro=TINTA, junta_frontal=JUNTA, junta_trasera=JUNTA, pestillo="#e6e0d2", tope="#8d887d", hoja=TINTA, tapa="#5d5953")
    s.dibujo("corte", 72, 128, 1.12, corte=tonos.get, relleno=CARTON, fino=.14, grueso=.4)
    return f'''<section class="pagina a5" style="background:{CARTON}"><div style="position:absolute;left:0;top:0">{s}</div>
<div class="titular" style="position:absolute;left:10mm;top:10mm;font-size:38pt">Jayri no es<br>una ventana</div>
<div class="mono" style="position:absolute;left:10mm;right:10mm;bottom:8mm;font-size:7pt;display:flex;justify-content:space-between"><span>Cuaderno</span><span>La Paz, 27-12-2026</span></div></section>'''


def fotos():
    img = lambda f, y, h, t: (f'<img src="../jayri/p6/img/{f}" style="position:absolute;left:0;top:{y}mm;width:148mm;height:{h}mm;object-fit:cover">'
                              f'<div class="mono" style="position:absolute;left:10mm;top:{y+h-6}mm;font-size:6.6pt;color:#fff">{t}</div>')
    return (f'<section class="pagina a5" style="background:#1b1a18">{img("P6-frente.jpg", 0, 105, "De frente. Imagen de computadora")}{img("P6-atras.jpg", 105, 105, "Por atrás, con la hoja puesta. Imagen de computadora")}</section>')


def cierre():
    return f'''<section class="pagina a5" style="background:{CARTON}"><div style="position:absolute;left:10mm;right:10mm;bottom:9mm;font-size:9pt;line-height:1.4">
<p>El texto está en el repositorio, en <span class="mono" style="font-size:7.4pt">concepto/marco.md</span> e <span class="mono" style="font-size:7.4pt">investigacion/soportes.md</span>. Este cuaderno se arma con esos archivos.</p>
<p class="mono" style="font-size:6.6pt;margin-top:3mm">Compuesto en Hanken Grotesk y DM Mono, las dos de licencia libre.</p></div></section>'''


def paginas():
    return [portada(), fotos(), "TEXTO", cierre()]
