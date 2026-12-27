"""La hoja de toma: dos por A4 apaisado, para cortar por el medio. Los campos son los de `ficha_ejemplo.txt`."""
from lienzo import GRIS, TINTA, Lienzo

A, H = 148.5, 210


def una(x0):
    s = Lienzo(A, H)
    M, W = 10, A-20
    def campo(x, y, w, nombre, nota=""):
        s.texto(x, y, nombre, 2.5)
        if nota:
            s.texto(x+w, y, nota, 2.1, "end", color=GRIS)
        s.linea((x, y+9), (x+w, y+9), ancho=.2)
    def opciones(x, y, nombre, lista):
        s.texto(x, y, nombre, 2.5)
        for o in lista:
            y += 5.6
            s.caja(x, y-2.6, 3, 3, ancho=.2)
            s.texto(x+4.6, y, o, 2.5)
    s.texto(M-1, 27, "Toma", 19, tipo="Hanken", peso=560)
    s.o[-1] = s.o[-1].replace('style="', 'style="letter-spacing:-.05em;')
    s.texto(A-M-42, 13.5, "placa número", 2.5)
    s.caja(A-M-42, 15.5, 42, 13, ancho=.3)
    g = (W-8)/3
    y = 41
    campo(M, y, g, "fecha", "día mes año"); campo(M+g+4, y, g, "hora", "al quitar la tapa"); campo(M+2*g+8, y, g, "duró", "tapa afuera")
    y += 17
    campo(M, y, W, "lugar")
    y += 17
    campo(M, y, g, "latitud", "al sur, −"); campo(M+g+4, y, g, "longitud", "al oeste, −"); campo(M+2*g+8, y, g, "rumbo", "0 a 360°")
    y += 19
    opciones(M, y, "ese norte es de", ["brújula", "mapa"])
    s.texto(M+g+4, y, "shift", 2.5)
    for i in range(11):
        x = M+g+4+i*(g/10)
        s.linea((x, y+6), (x, y+6+(4 if i % 5 == 0 else 2.6)), ancho=.2)
        if i % 5 == 0:
            s.texto(x, y+4.6, str(i), 2.2, "middle")
    s.linea((M+g+4, y+10), (M+2*g+4, y+10), ancho=.2)
    opciones(M+2*g+8, y, "la cámara", ["a nivel", "inclinada:\u00a0\u00a0\u00a0\u00a0\u00a0\u00a0°"])
    y += 24
    # El recuadro para dibujar, a tamaño real
    bx, by = M+.2, y+5
    s.texto(M, y+1, "Lo que viste, dibujado antes de revelar", 2.5)
    s.caja(bx, by, 60, 80, ancho=.3)
    s.linea((bx-2.5, by+40), (bx, by+40), ancho=.2); s.linea((bx+60, by+40), (bx+62.5, by+40), ancho=.2)
    cx = M+70
    w = A-M-cx
    opciones(cx, y+1, "luz", ["pleno sol", "sol velado", "sombra", "noche"])
    opciones(cx+w/2+2, y+1, "hoja", ["papel RC", "positivo directo", "radiográfica", "otra"])
    campo(cx, y+34, w, "revelado", "baño y tiempo")
    campo(cx, y+50, w, "batería", "con qué se calculó, cuánto gastó")
    s.texto(cx, y+66, "notas", 2.5)
    for i in range(3):
        s.linea((cx, y+72+i*6.2), (cx+w, y+72+i*6.2), ancho=.12, color=GRIS)
    return f'<div style="position:absolute;left:{x0}mm;top:0">{s}</div>'


def paginas():
    corte = Lienzo(297, 210)
    corte.linea((148.5, 0), (148.5, 5), ancho=.12, color=GRIS); corte.linea((148.5, 205), (148.5, 210), ancho=.12, color=GRIS)
    return [f'<section class="pagina a4h">{una(0)}{una(148.5)}<div style="position:absolute;left:0;top:0">{corte}</div></section>']
