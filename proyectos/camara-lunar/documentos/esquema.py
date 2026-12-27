"""El esquema del ensayo 3: la misma cámara en corte, con el estenopo abajo y arriba. Uso: python esquema.py"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/"jayri"/"p6"))
import p6  # noqa: E402
from lienzo import GRIS, JUNTA, TINTA, Lienzo, num, punto  # noqa: E402

COLORES = {"var(--tinta)": "#1b1a18", "var(--gris)": "#6d6961", "var(--papel)": "#efece4", "var(--blanco)": "#fbfaf6", "var(--casilla)": "#dedacf", "Mono": "DM Mono,monospace", "Hanken": "Hanken Grotesk,sans-serif"}
TONOS = dict(nucleo="#4a4742", carro="#77726a", bocina="#77726a", puerta="#6a665e", presor="#8d887d", frente="#d9d3c5", soporte="#a7a298", lamina=TINTA, aro=TINTA,
             junta_frontal=JUNTA, junta_trasera=JUNTA, pestillo="#d9d3c5", tope="#8d887d", hoja=TINTA)


def main():
    s = Lienzo(240, 104)
    s.caja(0, 0, 240, 104, relleno="var(--papel)", ancho=0)
    for i, (nombre, h) in enumerate((("corte", 0), ("corte_alto", 10))):
        P = s.dibujo(nombre, 30+i*118, 60, .55, foco=punto(nombre, 0, 0, 27), corte=TONOS.get)
        o = P(*punto(nombre, 0, h, p6.ESTENOPO_Z))
        for y in (40, -40):
            q, m = P(*punto(nombre, 0, y, p6.PAPEL_Z)), (y+h)/55                  # el borde de arriba del papel recibe lo de abajo
            r = min((o[1]-8)/m if m > 0 else (o[1]-100)/m, 56)
            s.linea(P(*punto(nombre, 0, -y, p6.PAPEL_Z)), o, (o[0]+r, o[1]-r*m), ancho=.2, guion="1.4 1")
            s.texto(o[0]+r+1, o[1]-r*m+(2.6 if y > 0 else 0), f"{num(round(abs(math.degrees(math.atan(m)))))}°", 3.4)
        s.linea((o[0]+8, o[1]), (o[0]+54, o[1]), ancho=.12, color=GRIS)
        s.texto(o[0]+54, o[1]-1.2, "horizonte", 2.6, "end", color=GRIS)
        s.texto(6+i*118, 9, f"shift en {h}", 3.4)
    t = str(s)
    for a, b in COLORES.items():
        t = t.replace(a, b)
    (Path(__file__).resolve().parent.parent/"ensayos"/"03_fachada_con_shift"/"esquema.svg").write_text(t.replace('width="240mm" height="104mm"', 'width="960" height="416"'))


if __name__ == "__main__":
    main()
