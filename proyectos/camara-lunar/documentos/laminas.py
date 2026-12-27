"""Láminas de taller de la P6.1, A4 apaisado. Las cotas se leen del CAD."""
import math

import p6
from lienzo import GRIS, JUNTA, TINTA, Lienzo, leer, num, punto

TOTAL = 6
# pieza: (número, nombre, cantidad, material, nota)
LISTA = [
    ("nucleo", "Núcleo", 1, "PETG negro", "se imprime"), ("frente", "Frente", 1, "PETG hueso", "se imprime"),
    ("carro", "Carro", 1, "PETG negro", "se imprime"), ("bocina", "Bocina", 1, "PETG negro", "se imprime, va pegada al carro"),
    ("tapa", "Tapa", 1, "PETG negro", "se imprime"), ("puerta", "Puerta", 1, "PETG negro", "se imprime"),
    ("presor", "Presor", 1, "PETG negro", "se imprime, va pegado a la puerta"), ("pestillo", "Pestillo", 1, "PETG", "se imprime"),
    ("tope", "Tope", 1, "PETG negro", "se imprime, va pegado"), ("soporte", "Soporte", 1, "PETG gris", "se imprime"),
    ("pomo", "Pomo", 1, "PETG o aluminio", "Ø16 × 9, para eje de 4"), ("husillo", "Husillo", 1, "Varilla M4 × 71", "con contratuerca fina y arandela"),
    ("tuerca", "Tuerca del carro", 1, "Latón M4", "entra de costado en el carro"), ("lamina", "Estenopo", 1, "Chapa de lata, Ø8", "agujero de 0,30"),
    ("aro", "Aro", 1, "Cartulina negra 0,2", "Ø8, agujero de 4"), ("junta_frontal", "Junta del frente", 1, "Terciopelo adhesivo", "plantilla en la lámina 5"),
    ("junta_trasera", "Junta del fondo", 1, "Terciopelo adhesivo", "plantilla en la lámina 5"), ("hoja", "Hoja", 1, "Papel RC", "63 × 84"),
    ("pasador", "Pasador", 1, "Acero Ø2 × 56", "rayo de bicicleta"), ("nivel", "Nivel", 1, "Burbuja Ø12 × 4", ""),
]
NUM = {n[0]: i+1 for i, n in enumerate(LISTA)}


def lamina(n, titulo, escala, nota, dibujo):
    return f'''<section class="pagina a4h lam"><div style="position:absolute;left:0;top:0">{dibujo}</div>
<div class="cab"><div class="titular">{titulo}</div><p>{nota}</p></div>
<div class="pie"><span>Jayri P6.1</span><span>Lámina {n} de {TOTAL}</span><span>{escala}</span><span>Cotas nominales en mm, leídas del modelo. Ninguna se midió en un ejemplar.</span></div></section>'''


class Vista:
    """Un dibujo puesto en la página que sabe acotarse con las cajas de sus piezas."""

    def __init__(self, s, nombre, cx, cy, k=1.0, **kw):
        self.s, self.n, self.k, self.d = s, nombre, k, leer(nombre)
        self.P = s.dibujo(nombre, cx, cy, k, **kw)
        x0, y0, x1, y1 = self.d["caja"]
        (self.x0, self.y1), (self.x1, self.y0) = self.P(x0, y0), self.P(x1, y1)

    def c(self, x, y, z):
        return self.P(*punto(self.n, x, y, z))

    def h(self, a, b, desde, **kw):
        self.s.cota(self.c(*a), self.c(*b), desde, escala=self.k, **kw)

    def v(self, a, b, desde, **kw):
        self.s.cota(self.c(*a), self.c(*b), desde, vertical=True, escala=self.k, **kw)


F0, F1 = p6.FRENTE_Z, p6.NUCLEO["z"][1]
YB, YS = p6.SOPORTE["base_y"][0], p6.SOPORTE["alto"]


def l1():
    s = Lienzo(297, 210)
    a = Vista(s, "frente", 134, 96)
    xe = p6.SOPORTE["ranura"]+p6.SOPORTE["espesor"]+p6.NUCLEO["x"][1]
    dx = (YS-p6.SOPORTE["quiebre_y"])*math.tan(math.radians(p6.SOPORTE["angulo"]))
    a.h((-44, -54, 0), (xe+dx, 56, 0), a.y1+17, texto=num(44+xe+dx, 1))
    a.h((-44, -54, 0), (50, -54, 0), a.y1+11)
    a.h((-37.5, -47.5, 0), (43.5, -47.5, 0), a.y1+5)
    a.v((-44, 62.5, 0), (-44, YB, 0), a.x0-17)
    a.v((-44, 54, 0), (-44, -54, 0), a.x0-11)
    a.v((-37.5, 47.5, 0), (-37.5, -47.5, 0), a.x0-5)
    a.h((-16.5, 0, 0), (16.5, 0, 0), a.c(0, -31, 0)[1], texto="Ø33")
    s.circulo(*a.c(0, 0, 0), .5, relleno=TINTA)
    x, y = a.c(26, 4, F0)
    s.texto(x-1.2, a.c(0, 0, 0)[1]+.8, "0", 2.1)
    s.texto(x-1.2, a.c(0, 10, 0)[1]+.8, "10", 2.1)
    b = Vista(s, "costado", 243, 96)
    b.v((0, 0, -17), (0, YB, -17), b.x1+3)
    b.h((0, YB, -17), (0, YB, 67), b.y1+17, texto="84")
    b.h((0, YB, F0), (0, YB, F1), b.y1+5)
    b.h((0, YB, -17), (0, YB, 62), b.y1+11)
    x, y = b.c(-42, 0, 55)
    s.texto(x, y-.5, "raya continua:\nshift en 0", 2.3)
    s.texto(x, y+7.5, "a trazos:\nshift en 10", 2.3)
    nota = "El centro es el estenopo, con el shift en 0.<br><br>Queda a 60 mm de la base y sobre la tuerca del trípode.<br><br>El soporte va a la derecha."
    return lamina(1, "Frente y<br>costado", "1:1", nota, s)


def l2():
    s = Lienzo(297, 210)
    a = Vista(s, "arriba", 84, 136)
    a.h((-44, 0, F0), (50, 0, F0), a.y0-5)
    a.h((-42, 0, F1), (48, 0, F1), a.y1+7)
    a.v((-42, 0, 0), (-42, 0, F1), a.x1+6)
    a.v((-42, 0, F0), (-42, 0, F1), a.x1+13)
    a.v((63, 0, 11), (63, 0, 53), a.x0-5)
    x, y = a.c(p6.NIVEL[0], 0, p6.NIVEL[1])
    s.texto(x, y+.8, "nivel", 2.3, "middle")
    x, y = a.c(35, 0, 17)
    s.llamada(x, y, 24, 82, "pomo: 0,7 mm por vuelta")
    s.texto(*a.c(0, 0, 21), "57,2°", 2.6, "middle")
    b = Vista(s, "atras", 218, 98)
    b.h((-40.5, YB, 0), (46.5, YB, 0), b.y1+6)
    b.h((-42, YB, 0), (57, YB, 0), b.y1+12)
    b.v((-40.5, 49, 0), (-40.5, -47, 0), b.x1+6)
    x, y = b.c(p6.PESTILLO["x"], 46, 62)
    s.llamada(x, y, 228, 24, "pestillo: 10 mm hacia\nla izquierda y abre")
    s.llamada(*b.c(-20, -49.5, 64), 262, 184, "pasador Ø2")
    nota = "Las dos rayas de arriba salen del estenopo. Marcan los bordes izquierdo y derecho del cuadro.<br><br>Por atrás, el pomo queda a la izquierda."
    return lamina(2, "Arriba<br>y atrás", "1:1", nota, s)


def l3():
    s = Lienzo(297, 210)
    tonos = {"nucleo": "#4a4742", "carro": "#77726a", "bocina": "#77726a", "puerta": "#6a665e", "presor": "#8d887d", "frente": "#d9d3c5",
             "soporte": "#a7a298", "tapa": "#5d5953", "lamina": TINTA, "aro": TINTA, "junta_frontal": JUNTA, "junta_trasera": JUNTA,
             "pestillo": "#d9d3c5", "tope": "#8d887d", "hoja": TINTA}
    corte = tonos.get
    a = Vista(s, "corte", 116, 96, corte=corte)
    o = a.c(0, 0, p6.ESTENOPO_Z)
    for y in (40, -40):
        q = a.c(0, y, p6.PAPEL_Z)
        s.linea(q, (o[0]+(o[0]-q[0])*30/55, o[1]+(o[1]-q[1])*30/55), ancho=.16, guion="1.2 .8", color=GRIS)
    a.h((0, YB, p6.ESTENOPO_Z), (0, YB, p6.PAPEL_Z), a.y1+6)
    a.h((0, YB, 0), (0, YB, F1), a.y1+12)
    a.v((0, 40, p6.PAPEL_Z), (0, -40, p6.PAPEL_Z), a.x0-6)
    a.v((0, 0, -17), (0, YB, -17), a.x1+6)
    s.llamada(*a.c(0, -58, p6.TRIPODE[1]), 66, 182, "tuerca 1/4-20")
    for cx, cy, w, h, foco, titulo in ((236, 52, 104, 84, (0, -5, -5.5), "El estenopo, 4:1"), (236, 146, 104, 84, (0, 46, 60), "El pestillo, 4:1")):
        s.caja(cx-w/2, cy-h/2, w, h, relleno="var(--casilla)", ancho=0)
        P = s.dibujo("corte", cx, cy, 4, foco=punto("corte", *foco), corte=corte, ventana=(cx-w/2, cy-h/2, w, h), fino=.13, grueso=.3)
        q = lambda x, y, z: P(*punto("corte", x, y, z))
        s.texto(cx-w/2, cy+h/2+3.6, titulo, 2.4)
        izq = cx-w/2-3
        if "estenopo" in titulo:
            s.llamada(*q(0, -2.5, -.55), izq, cy-24, "lámina", ancla="end")
            s.llamada(*q(0, -12, .2), izq, cy+30, "junta", ancla="end")
            s.texto(*q(0, -4.6, -11), "bocina", 2.4, "middle")
        else:
            s.llamada(*q(0, 50.4, 62.6), izq, cy-30, "diente:\n0,8 mm", ancla="end")
            s.llamada(*q(0, 46.2, 60.4), izq, cy+2, "pie en T", ancla="end")
            s.llamada(*q(0, 43.6, 58.2), izq, cy+20, "junta", ancla="end")
    return lamina(3, "Corte", "1:1 y 4:1", "Por el eje del estenopo.<br><br>Lo rojo es terciopelo. Sin esas dos juntas entra luz.<br><br>A trazos, los rayos que llegan a los bordes de la imagen.", s)


def l4():
    s = Lienzo(297, 210)
    a = Vista(s, "despiece", 184, 101, .67, fino=.1, grueso=.24)
    pos = {"tapa": (4, 20), "bocina": (-4, -18), "frente": (-14, -22), "carro": (-3, -15), "lamina": (-6, -46), "aro": (2, -46), "junta_frontal": (8, -50),
           "tuerca": (3, 34), "nucleo": (-16, -26), "husillo": (-12, -4), "pomo": (13, 0), "nivel": (13, -6), "soporte": (24, 10), "junta_trasera": (2, -30), "hoja": (6, -28),
           "presor": (8, -28), "puerta": (10, 26), "pestillo": (-6, -14), "tope": (8, -12), "pasador": (12, 6)}
    ancla = {"tapa": (-6, 10, -175), "bocina": (0, 16, -136), "frente": (-30, 44, -97), "carro": (-12, 28, -49), "lamina": (0, 3, -21.6), "aro": (0, 3, -14.5),
             "junta_frontal": (0, 23, -7), "tuerca": (38, 0, -31), "nucleo": (-30, 52, 40), "husillo": (35, 110, 17), "pomo": (35, 150, 17), "nivel": (8, 74, 40),
             "soporte": (57, -70, 40), "junta_trasera": (-37, 30, 84), "hoja": (-28, 38, 100), "presor": (-28, 38, 138), "puerta": (44, -30, 168), "pestillo": (-2, 47, 195),
             "tope": (18, 47, 195), "pasador": (-20, -49.5, 210)}
    for n, (x, y, z) in ancla.items():
        px, py = a.c(x, y, z)
        dx, dy = pos[n]
        s.linea((px, py), (px+dx, py+dy), ancho=.12)
        s.circulo(px, py, .4, relleno=TINTA, ancho=0)
        s.numero(px+dx, py+dy, NUM[n])
    fila = lambda i, n, m: f"<tr><td style='padding-right:2mm;text-align:right;color:var(--tinta)'>{i}</td><td>{n}</td><td style='color:var(--gris)'>{m}</td></tr>"
    filas = "".join(fila(i+1, n, m) for i, (_, n, c, m, t) in enumerate(LISTA))
    filas += "".join(fila("", n, m) for n, m in (("Allen", "4 M3 × 8, 2 M3 × 10"), ("Insertos", "6 M3 en caliente"), ("Tuerca", "1/4-20, trípode"), ("Espuma", "62 × 82 × 3")))
    tabla = f'''<table class="datos apretada" style="position:absolute;left:9mm;top:48mm;width:62mm"><tr class="barra"><td colspan="3" style="color:var(--papel)">Piezas</td></tr>{filas}</table>'''
    return lamina(4, "Despiece", "Sin escala", "Veinte piezas, once impresas. Los números van con la lista.", str(s)+tabla)


def l5():
    s = Lienzo(297, 210)
    def anillo(x, y, w, h, uw, uh, nombre):
        s.caja(x, y, w, h, ancho=.2)
        s.caja(x+(w-uw)/2, y+(h-uh)/2, uw, uh, ancho=.2)
        s.texto(x+w/2, y+h/2, nombre, 2.3, "middle")
    jt, jf = p6.JUNTA_TRASERA, p6.JUNTA_FRONTAL
    W, H = 2*jt["fuera"][0], 2*jt["fuera"][1]
    x0, y0 = 70, 12
    anillo(x0, y0, W, H, 2*jt["dentro"][0], 2*jt["dentro"][1], "")
    w, h = 2*jf["fuera"][0], jf["fuera"][2]-jf["fuera"][1]
    fx, fy = x0+W/2-w/2, y0+H/2-h/2
    anillo(fx, fy, w, h, 2*jf["dentro"][0], jf["dentro"][2]-jf["dentro"][1], "")
    s.texto(x0+W/2, y0+8, f"Junta del fondo, terciopelo\n{num(W)} × {num(H)}, tira de 3", 2.3, "middle")
    s.texto(x0+W/2, fy+h/2-1, "Junta\ndel frente\n28 × 38", 2.1, "middle")
    lx, ly = 156, 12
    a, b = p6.HOJA
    s.caja(lx, ly, a, b, ancho=.2)
    s.texto(lx+a/2, ly+10, f"Hoja, {num(a)} × {num(b)}", 2.3, "middle")
    s.caja(lx+(a-60)/2, ly+(b-80)/2, 60, 80, ancho=.12, guion="1 .8", color=GRIS)
    s.texto(lx+a/2, ly+b/2, "imagen, 60 × 80", 2.1, "middle", color=GRIS)
    ex = 226
    s.caja(ex, ly, 62, 82, ancho=.2, r=2)
    s.texto(ex+31, ly+10, "Espuma del presor, 62 × 82", 2.3, "middle")
    largo = math.pi*2*17.1
    s.caja(x0, 116, largo, 4, ancho=.2)
    s.texto(x0, 124, f"Terciopelo de la tapa: {num(largo, 0)} × 4", 2.3)
    s.circulo(192, 118, 4, ancho=.2); s.circulo(192, 118, .3, relleno=TINTA, ancho=0)
    s.texto(198, 119, "Estenopo Ø8", 2.3)
    s.circulo(226, 118, 4, ancho=.2); s.circulo(226, 118, 2, ancho=.2)
    s.texto(232, 119, "Aro Ø8, agujero de 4", 2.3)
    # Cómo cortar una hoja de 5 × 7 pulgadas, a 1:2,5
    k = .4
    hx, hy = x0, 134
    s.caja(hx, hy, 177.8*k, 127*k, ancho=.2, relleno="var(--casilla)")
    for i in range(2):
        for j in range(2):
            s.caja(hx+i*b*k+.4, hy+j*a*k+.2, b*k, a*k, ancho=.2, relleno="var(--blanco)")
            s.texto(hx+(i+.5)*b*k+.4, hy+(j+.5)*a*k+1, str(i*2+j+1), 3.2, "middle")
    s.texto(hx, hy+127*k+4, "Una hoja de 5 × 7″ (127 × 178 mm) rinde cuatro", 2.3)
    hx = 150
    s.caja(hx, hy, 254*k*.5, 203.2*k*.5, ancho=.2, relleno="var(--casilla)")
    for i in range(3):
        for j in range(3):
            s.caja(hx+i*b*k*.5+.2, hy+j*a*k*.5+.2, b*k*.5, a*k*.5, ancho=.15, relleno="var(--blanco)")
    s.texto(hx, hy+203.2*k*.5+4, "Una de 8 × 10″ rinde nueve", 2.3)
    s.caja(214, 150, 50, 1.2, relleno=TINTA, ancho=0)
    s.texto(214, 156, "Esta barra mide 50 mm.\nSi no, la impresión salió escalada.", 2.3)
    return lamina(5, "Plantillas", "1:1, salvo los pliegos", "Imprimir al 100 %, sin ajustar a la página.<br><br>Calcar con papel carbónico o pegar sobre el terciopelo y cortar por la línea.", s)


def l6():
    def casilla(n, titulo, texto, dib):
        return f'''<div><div class="casilla" style="height:60mm"><i>{n}</i>{dib}</div>
<div style="font-size:7.9pt;line-height:1.32;margin-top:1.8mm"><b>{titulo}</b><br>{texto}</div></div>'''

    def mini(nombre, k, dx=0, dy=0):
        m = Lienzo(66, 60)
        m.dibujo(nombre, 33+dx, 31+dy, k, fino=.11, grueso=.28)
        return m
    pasos = [
        ("Insertos y juntas", "Seis insertos M3 en caliente. Terciopelo en los dos canales, sin huecos en las esquinas.", mini("arma1", .4)),
        ("Estenopo", "Por detrás del carro: la lámina en su asiento y el aro encima. Una gota de epoxi en el borde. La tuerca entra de costado.", mini("arma2", .72)),
        ("Bocina", "Encastra por delante, con las dos rayas a los costados. Pegar.", mini("arma3", .68)),
        ("Husillo", "La varilla baja por arriba y rosca en el carro. La contratuerca se fija por la ventana del costado. Arriba, arandela y pomo.", mini("arma4", .29)),
        ("Frente", "Cuatro M3 × 8. El carro corre de tope a tope con el pomo, sin trabarse.", mini("arma5", .33)),
        ("Puerta", "El pestillo entra por la boca y el tope pegado la cierra. Adentro, presor y espuma. Abajo, el pasador.", mini("arma6", .38)),
        ("Soporte", "Tuerca de trípode adentro. Dos M3 × 10 desde abajo.", mini("arma7", .32)),
    ]
    celdas = [casilla(i+1, *q) for i, q in enumerate(pasos)]
    return celdas


def armado():
    c = l6()
    r = lambda q, alto: f'<div style="position:absolute;left:9mm;right:9mm;top:{alto}mm;display:grid;grid-template-columns:repeat(4,66mm);column-gap:5mm">{"".join(q)}</div>'
    prueba = '''<div style="font-size:8.4pt;line-height:1.36;padding:0 2mm 0 0"><b>Antes de la primera foto</b><br>Una hoja cargada, la tapa puesta y diez minutos de sol por cada lado. Tiene que revelarse blanca.</div>'''
    cab = '''<div style="height:60mm"><div class="titular" style="font-size:30pt">Armado</div><p style="font-size:8.4pt;line-height:1.36;margin-top:3mm;max-width:58mm">Siete pasos, un destornillador Allen de 2,5 mm y un soldador para los insertos.<br><br>Los juegos entre piezas son de 0,2 a 0,3 mm. Si algo roza, lijar.</p></div>'''+prueba
    return lamina(6, "", "Sin escala", "", r(["<div>"+cab+"</div>"]+c[:3], 8)+r(c[3:], 100))


def paginas():
    return [l1(), l2(), l3(), l4(), l5(), armado()]
