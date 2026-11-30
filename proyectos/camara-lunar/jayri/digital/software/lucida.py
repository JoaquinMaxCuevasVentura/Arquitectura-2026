"""Salida de taller: sólo coordenadas de la propuesta, en mm. Sin acceso a lo hallado."""

from math import ceil, hypot
from html import escape
import vpype as vp
import capas


def escribir(ruta, placa, elementos, origen, nombre):
    puntos, rayas = capas._segmentos(placa, elementos)
    tinta = [p for p, _ in puntos]
    for (x, y), (u, v) in rayas:
        distancia = hypot(u - x, v - y)
        n = max(1, ceil(distancia / 0.9))
        tinta.extend((x + (u - x) * i / n, y + (v - y) * i / n) for i in range(n))
    for x, y, texto, tam in capas.textos_en_hoja(placa, elementos):
        letras = vp.text_line(capas._ascii(texto), "futural", size=tam * 0.95, align="center")
        letras.translate(x, y)
        for linea in letras:
            nodos = [(z.real, z.imag) for z in linea]
            tinta.extend(p for p, _ in capas.discontinuar(nodos, 0.48, 0))
    grafico = []
    for x, y in tinta:
        x += 36 - placa.mx - placa.w / 2
        y += 4 - placa.my
        if 6 <= x <= 66 and 4 <= y <= 84:
            grafico.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r=".23"/>')
    ruta.write_text(
        """<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Jayri · mesa de calco</title><style>
*{box-sizing:border-box}body{margin:0;background:#060508;color:#eee;font:16px system-ui}
svg{display:block;margin:auto;background:black}form{padding:.5rem}
</style><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 72 88" width="72mm" height="88mm">
<g id="trazo" fill="#bf74ff">"""
        + "".join(grafico)
        + """
<g fill="none" stroke="#b4b4b4" stroke-width=".22">
<rect x="6" y="4" width="60" height="80" stroke-dasharray=".4 1"/>
<path d="M6 7 L9 4 M11 86 h50 m-50 -1 v2 m50 -2 v2"/>
<circle cx="3" cy="44" r="1.5"/><circle cx="69" cy="44" r="1.5"/>
</g></g></svg><form>Toma """
        + escape(nombre)
        + """ · """
        + escape(origen)
        + """<br>Regla de 50 mm · medir sobre la placa.
<label>Escala (%) <input id="escala" type="number" value="100" min="40" max="220" step=".1"></label>
<label><input id="espejo" type="checkbox">Invertir X</label>
<label><input id="vertical" type="checkbox">Invertir Y</label></form>
<script>
const svg=document.querySelector('svg'), trazo=document.querySelector('#trazo');
function ajustar(){const k=document.querySelector('#escala').valueAsNumber/100;
if(k>0){svg.style.width=72*k+'mm';svg.style.height=88*k+'mm';}
const x=document.querySelector('#espejo').checked,y=document.querySelector('#vertical').checked;
trazo.setAttribute('transform','translate('+(x?72:0)+' '+(y?88:0)+') scale('+(x?-1:1)+' '+(y?-1:1)+')');}
document.querySelector('form').oninput=ajustar;
</script></html>""",
        encoding="utf-8",
    )
