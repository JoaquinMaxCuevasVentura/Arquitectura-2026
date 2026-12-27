"""El manual de uso, A5, 16 páginas: seis acciones, cada una en una doble página."""
import html
import math
from pathlib import Path

import p6
from lienzo import GRIS, JUNTA, TINTA, VIOLETA, Lienzo, leer, num, punto

MUESTRA = Path(__file__).resolve().parent.parent/"jayri"/"litio"/"muestras"/"illimani"
REL = "../jayri/litio/muestras/illimani"
CARTON = "var(--carton)"                                # la tapa y la contratapa


def pagina(cuerpo, n, clase="", fondo=""):
    lado = "left:10mm" if n % 2 == 0 else "right:10mm"
    folio = f'<div class="folio" style="bottom:6mm;{lado}">{n}</div>' if 1 < n < 16 else ""
    return f'<section class="pagina a5 m {clase}" style="{fondo}">{cuerpo}{folio}</section>'


def celda(n, dib, ancho, alto, pie=""):
    return f'<div class="casilla" style="width:{ancho}mm;height:{alto}mm"><i>{n}</i>{dib}{f"<em>{pie}</em>" if pie else ""}</div>'


def accion(n, titulo, bajada, pasos, color=""):
    lista = "".join(f'<div class="paso"><i>{i+1}</i>{p}</div>' for i, p in enumerate(pasos))
    return (f'<div class="titular" style="{color}"><span>({n})</span><br>{titulo}</div><p class="bajada">{bajada}</p>'
            f'<div class="pasos" style="position:absolute;left:10mm;right:10mm;bottom:15mm">{lista}</div>')


def dib(nombre, w, h, k=None, dx=0, dy=0, foco=None, fino=.11, grueso=.3):
    s = Lienzo(w, h)
    x0, y0, x1, y1 = leer(nombre)["caja"]
    k = k or min((w-9)/(x1-x0), (h-9)/(y1-y0))           # entero, con aire
    P = s.dibujo(nombre, w/2+dx, h/2+dy, k, foco=foco and punto(nombre, *foco), fino=fino, grueso=grueso, ventana=(0, 0, w, h))
    s.c = lambda x, y, z: P(*punto(nombre, x, y, z))
    return s


# --- Páginas ---------------------------------------------------------------------------------------
def tapa():
    s = Lienzo(148, 210)
    P = s.dibujo("frente", 74+3, 112, 1.0, relleno=CARTON, fino=.16, grueso=.45)
    s.texto(10, 203, "Jayri P6.1, a tamaño real", 2.6)
    return pagina(f'<div style="position:absolute;left:0;top:0">{s}</div><div class="titular" style="font-size:62pt">Manual</div>', 1, fondo=f"background:{CARTON}")


def indice():
    filas = "".join(f'<div style="display:flex;justify-content:space-between;border-top:.2mm solid var(--tinta);padding:1.1mm 0 1.9mm"><span style="font-size:19pt;letter-spacing:-.035em;font-weight:520;line-height:1.05">'
                    f'<span style="font-weight:360">({i})</span> {t}</span><span class="mono" style="font-size:7pt;padding-top:1mm">{p}</span></div>'
                    for i, t, p in ((1, "Cargar", 4), (2, "Encuadrar", 6), (3, "Exponer", 8), (4, "Revelar", 10), (5, "Calcular", 12), (6, "Raspar", 14)))
    lleva = [("A la calle", "La cámara cargada. Trípode. Brújula o teléfono. Reloj. La hoja de toma y un lápiz."),
             ("Al laboratorio", "Luz roja. Papel RC de 63 × 84. Revelador, paro y fijador. Cuatro cubetas. Un vidrio."),
             ("A la mesa", "Una computadora. Papel para la copia. Algo que tape: cera, pastel o témpera. Carbónico violeta. Una punta.")]
    cols = "".join(f'<div class="paso"><i>{a}</i>{b}</div>' for a, b in lleva)
    return pagina(f'''<p class="bajada" style="margin:0;font-size:12.4pt;line-height:1.28;max-width:none">Jayri no muestra lo que va a salir. Tampoco lo muestra después, hasta que alguien revela. Este manual sigue una hoja desde que se corta hasta que se raspa.</p>
<div style="margin-top:14mm">{filas}</div><div style="position:absolute;left:10mm;right:10mm;bottom:15mm;display:grid;grid-template-columns:repeat(3,1fr);gap:5mm">{cols}</div>''', 2)


def partes():
    s = Lienzo(148, 210)
    P = s.dibujo("axo", 52, 52, .6, fino=.11, grueso=.3)
    a = lambda *q: P(*punto("axo", *q))
    Q = s.dibujo("atras_abierta", 91, 125, .5, fino=.11, grueso=.3)
    b = lambda *q: Q(*punto("atras_abierta", *q))
    for n, (x, y), (tx, ty) in ((1, a(0, -11, -14), (20, 92)), (2, a(35, 62.5, 17), (80, 11)), (3, a(27, 5, -5), (86, 84)), (4, a(62, 50, 32), (101, 24)),
                                (5, a(-15, 52, 30), (24, 14)), (6, a(8, 52, 40), (56, 8)), (7, b(-42, -10, 30), (137, 112)), (8, b(20, -52, 110), (28, 148))):
        s.linea((x, y), (tx, ty), ancho=.12)
        s.circulo(x, y, .4, relleno=TINTA, ancho=0)
        s.numero(tx, ty, n)
    nombres = [("1", "Bocina, con el estenopo al fondo"), ("2", "Pomo del shift"), ("3", "Regla, de 0 a 10 mm"), ("4", "Ojal y tuerca de trípode"), ("5", "Rayas del ancho"), ("6", "Nivel"),
               ("7", "Rayas del alto"), ("8", "Puerta, con el presor")]
    lista = "".join(f'<div style="display:flex;gap:2mm;border-top:.15mm solid var(--filete);padding:1mm 0"><span style="width:4mm">{i}</span><span>{t}</span></div>' for i, t in nombres)
    return pagina(f'<div style="position:absolute;left:0;top:0">{s}</div><div class="mono" style="position:absolute;left:10mm;right:10mm;bottom:13mm;font-size:6.9pt;line-height:1.3;display:grid;grid-template-columns:1fr 1fr;column-gap:6mm">{lista}</div>', 3)


def cargar():
    izq = accion(1, "Cargar", "A oscuras o con luz roja. Una hoja por toma.", [
        "<b>Corta.</b> 63 × 84 mm. De una hoja de 5 × 7″ salen cuatro.", "<b>Abre.</b> Corre el pestillo a la izquierda y acompaña la puerta hasta abajo.",
        "<b>Mete la hoja.</b> Parada, con la cara brillante hacia el estenopo. Tiene que quedar plana en su marco.", "<b>Cierra.</b> Sube la puerta y corre el pestillo a la derecha. Tira un poco: no se mueve.",
        "<b>Pon la tapa</b> antes de encender la luz.", "<b>Numera.</b> La hoja, atrás y con lápiz. El mismo número va en la hoja de toma."])
    w, h = 62, 58.5
    c1 = Lienzo(w, h)
    k = .27
    a, b = p6.HOJA[1]*k, p6.HOJA[0]*k
    x0, y0 = (w-177.8*k)/2, (h-127*k)/2+1
    c1.caja(x0, y0, 177.8*k, 127*k, relleno="var(--papel)", ancho=.3)
    for i in range(2):
        for j in range(2):
            c1.caja(x0+i*a, y0+j*b, a, b, relleno="var(--blanco)", ancho=.18)
    c1.texto(x0+a/2, y0-1.4, "84", 2.3, "middle"); c1.texto(x0-1, y0+b/2+.8, "63", 2.3, "end")
    c2 = dib("atras_abierta", w, h, dy=1)
    c3 = dib("atras_hoja", w, h, dy=1)
    x, y = c3.c(0, 0, 106)
    c3.flecha(x+2, y-3, x+11, y-8.2)
    c4 = dib("atras_cerrada", w, h, .95, foco=(0, 38, 62))
    p, q = c4.c(8, 40, 62.5), c4.c(-14, 40, 62.5)
    c4.flecha(p[0], p[1]+3, q[0], q[1]+3, ancho=.55, punta=3)
    c5 = dib("axo_tapada", w, h, dy=1)
    c6 = Lienzo(w, h)
    c6.caja(w/2-17, h/2-22, 34, 45, relleno="var(--blanco)", ancho=.3)
    c6.texto(w/2+13, h/2+19, "001", 4.2, "end")
    der = "".join(celda(i+1, c, w, h) for i, c in enumerate((c1, c2, c3, c4, c5, c6)))
    return [pagina(izq, 4), pagina(f'<div class="casillas" style="grid-template-columns:{w}mm {w}mm;gap:4mm">{der}</div>', 5)]


def encuadrar():
    izq = accion(2, "Encuadrar", "Jayri no tiene visor. Tiene rayas grabadas, y se mira a lo largo de ellas.", [
        "<b>Nivela.</b> En el trípode, hasta que la burbuja quede al centro.", "<b>El ancho.</b> Con el ojo atrás, sigue cada raya de arriba. Entre las dos está el cuadro.",
        "<b>El alto.</b> Lo mismo con las del costado. La raya continua es para el shift en 0. La de trazos, para 10.",
        "<b>Sube el estenopo</b> con el pomo si falta cielo. No inclines la cámara: las paredes se juntarían arriba.",
        "<b>Lee la brújula</b> a un metro de la cámara y de los autos. El acero la desvía.", "<b>Anota</b> hora, lugar, rumbo y shift. Sin eso la máquina no puede suponer nada."])
    # Página derecha: planta y alzado del campo, a la misma escala
    s = Lienzo(128, 72)
    s.caja(0, 0, 128, 72, relleno="var(--casilla)", ancho=0)
    P = s.dibujo("arriba", 64, 41, .33, foco=punto("arriba", 0, 0, 0), fino=.1, grueso=.28)
    o = P(*punto("arriba", 0, 0, -.55))
    m = math.atan(30/55)
    for sg in (1, -1):
        s.linea(o, (o[0]+sg*41*math.tan(m), 0), ancho=.18, guion="1.4 1")
    s.texto(o[0], 17, "57°", 7, "middle", tipo="Hanken", peso=500)
    s.texto(1.8, 3.6, "2", 2.2)
    t = Lienzo(128, 82)
    t.caja(0, 0, 128, 82, relleno="var(--casilla)", ancho=0)
    P = t.dibujo("costado", 30, 44, .36, foco=punto("costado", 0, 0, 0), fino=.1, grueso=.28)
    for h, g in ((0, None), (10, "1.4 1")):
        o = P(*punto("costado", 0, h, -.55))
        for y in (40, -40):
            m = (y+h)/55
            r = min((o[1]-7)/m if m > 0 else (80-o[1])/-m, 60)
            t.linea(o, (o[0]+r, o[1]-r*m), ancho=.18, guion=g)
            if y > 0:
                t.texto(o[0]+r+(-2.5 if h else 1.5), o[1]-r*m+(1.6 if h else 3), f"{num(round(math.degrees(math.atan(m))))}°, shift en {h}", 2.4, "end" if h else "start")
    o = P(0, 0)
    t.linea((o[0]+22, o[1]), (122, o[1]), ancho=.12, color=GRIS)
    t.texto(122, o[1]-1.2, "horizonte", 2.4, "end", color=GRIS)
    t.texto(1.8, 3.6, "3", 2.2)
    dist = "".join(f"<td style='color:var(--tinta)'>{d} m</td>" for d in (5, 10, 20, 50))
    medida = lambda lado: "".join(f"<td style='color:var(--tinta)'>{num(round(d*lado/55, 1 if d < 20 else 0))} m</td>" for d in (5, 10, 20, 50))
    tabla = f'<table class="datos" style="margin-top:3mm"><tr class="barra"><td style="color:var(--papel)">A esta distancia</td>{dist.replace("var(--tinta)", "var(--papel)")}</tr><tr><td>entra de ancho</td>{medida(60)}</tr><tr><td>y de alto</td>{medida(80)}</tr></table>'
    return [pagina(izq, 6), pagina(f'<div style="display:grid;gap:3mm">{s}{t}</div>{tabla}', 7)]


def exponer():
    izq = accion(3, "Exponer", "La tapa es el obturador. Quitarla y volver a ponerla es todo.", [
        "<b>Quita la tapa</b> hacia adelante, sin girarla. Cuenta desde ahí.", "<b>No toques</b> la cámara. Lo que se mueve casi no se graba: la gente que pasa desaparece.",
        "<b>Pon la tapa</b> y anota cuánto duró.", "<b>La primera vez,</b> haz cinco hojas del mismo lugar: 30 s, 1, 2, 4 y 8 min. Elige la que tenga detalle en la pared y negro en el borde."])
    s = dib("tapa_afuera", 128, 104)
    s.caja(0, 0, 128, 104, relleno="var(--casilla)", ancho=0)
    s.o.insert(0, s.o.pop())
    filas = (("Pleno sol", "17 a 34 s"), ("Sol velado, o fachada clara en sombra", "1 a 2 min"), ("Sombra cerrada", "5 a 9 min"))
    tabla = '<table class="datos" style="margin-top:3.5mm;font-size:8pt"><tr class="barra"><td style="color:var(--papel)">Para empezar, con papel RC</td><td style="text-align:right">Tiempo</td></tr>'+"".join(
        f'<tr><td style="color:var(--tinta)">{a}</td><td style="text-align:right">{b}</td></tr>' for a, b in filas)+"</table>"
    nota = '''<div style="display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:4mm"><p class="nota"><b style="color:var(--tinta)">¿Salió muy negra?</b> La mitad del tiempo. <b style="color:var(--tinta)">¿Muy blanca?</b> El doble. En un negativo de papel, más luz es más negro.</p>
<p class="nota">Son cuentas, no tomas. Más allá del minuto el papel suele pedir algo más de lo que dice la cuenta. Tu primera serie vale más que esta tabla.</p></div>'''
    return [pagina(izq, 8), pagina(f'{s}{tabla}{nota}', 9)]


def positivo(w, h):
    """Cómo se ve un positivo bien orientado: margen negro con tres marcas blancas."""
    s = Lienzo(w, h)
    k = .58
    cx, cy = w/2, h/2+1
    s.caja(cx-31.5*k, cy-42*k, 63*k, 84*k, relleno=TINTA, ancho=0)
    s.o.append(f'<svg x="{cx-30*k}" y="{cy-40*k}" width="{60*k}" height="{80*k}" viewBox="12 12 60 80" preserveAspectRatio="none" style="overflow:hidden"><image href="{REL}/abajo.jpg" width="84" height="118" preserveAspectRatio="none"/></svg>')
    for x0, x1, y0, y1 in p6.MUESCAS:                       # el estenopo da vuelta la imagen: arriba en la foto es abajo en la cámara
        s.caja(cx+x0*k, cy+y0*k, (x1-x0)*k, (y1-y0)*k, relleno="var(--blanco)", ancho=0)
    s.circulo(cx+20.5*k, cy-40.6*k, 3.6, color=JUNTA, ancho=.25)
    s.circulo(cx+30.5*k, cy+31*k, 2.6, color=JUNTA, ancho=.25)
    return s


def revelar():
    izq = accion(4, "Revelar", "Con luz roja. El agua de la llave en La Paz sale fría: entibia el revelador a 20 °C.", [
        "<b>Revela</b> entero y sin sacar antes, aunque ya se vea.", "<b>Para, fija y lava.</b> Después del fijador se puede encender la luz.",
        "<b>Mira las marcas</b> del borde. Con dos arriba y una abajo a la derecha, el positivo está al derecho.",
        "<b>Copia por contacto.</b> El negativo sobre una hoja nueva, emulsión con emulsión, bajo un vidrio. Unos segundos de lámpara. Prueba con tiras."])
    baños = [("Revelador", "1 min"), ("Paro", "10 s"), ("Fijador", "30 s"), ("Agua", "2 min")]
    s = Lienzo(128, 62)
    s.caja(0, 0, 128, 62, relleno="var(--casilla)", ancho=0)
    for i, (a, b) in enumerate(baños):
        x = 5+i*30.2
        s.caja(x, 9, 27.4, 38, relleno="var(--blanco)", ancho=.3, r=2)
        s.caja(x+2, 11, 23.4, 34, ancho=.11, r=1.2)
        s.linea((x, 9), (x+2, 11), ancho=.11); s.linea((x+27.4, 47), (x+25.4, 45), ancho=.11)
        s.linea((x+27.4, 9), (x+25.4, 11), ancho=.11); s.linea((x, 47), (x+2, 45), ancho=.11)
        s.texto(x+13.7, 30, b, 5, "middle", tipo="Hanken", peso=500)
        s.texto(x, 52.5, a, 2.4)
    s.texto(5, 5.6, "1 y 2", 2.2)
    w = 62
    c1 = positivo(w, 66)
    c2 = Lienzo(w, 66)
    x, y, a = 9, 22, 44
    for i, (t, col, alto) in enumerate((("vidrio", "var(--blanco)", 3), ("negativo, imagen abajo", TINTA, 1.2), ("papel nuevo, imagen arriba", "var(--blanco)", 1.2), ("mesa", GRIS, 4))):
        yy = (24, 33, 39, 46)[i]
        c2.caja(x, yy, a, alto, relleno=col, ancho=.2)
        c2.texto(x, yy-1.2, t, 2.3)
    for i in range(4):
        c2.flecha(x+7+i*10, 9, x+7+i*10, 17, ancho=.25, punta=1.6)
    der = f'{s}<div class="casillas" style="grid-template-columns:{w}mm {w}mm;gap:4mm;margin-top:4mm">{celda(3, c1, w, 66)}{celda(4, c2, w, 66)}</div>'
    nota = '<p class="nota" style="margin-top:4mm">Son los tiempos usuales de un papel RC a 20 °C, con revelador 1 + 9 y fijador rápido 1 + 4. Si el envase dice otra cosa, vale el envase. Guantes, ventana abierta y los químicos usados en un bidón, no en el desagüe.</p>'
    return [pagina(izq, 10), pagina(der+nota, 11)]


def calcular():
    acta = html.escape((MUESTRA/"acta.txt").read_text().strip(), quote=False).split("\n")
    acta = "".join(f"<p style='margin-bottom:1.1mm'>{r}</p>" for r in acta)
    v = "color:var(--violeta)"
    pasos = "".join(f'<div class="paso"><i>{i+1}</i>{p}</div>' for i, p in enumerate([
        "<b>Copia</b> la hoja de toma en una ficha, <span class='mono'>001.txt</span>.", "<b>Calcula.</b><br><span class='mono' style='font-size:7pt'>python jayri_litio.py 001.txt</span>",
        "<b>Lee el acta</b> antes que el dibujo. Dice qué supuso y qué no pudo.", "<b>Imprime</b> <span class='mono'>propuesta_1a1.pdf</span> al 100 %. La barra tiene que medir 50 mm."]))
    izq = f'''<div class="titular" style="{v}"><span>(5)</span><br>Calcular</div>
<p class="bajada">Esto lo hace una máquina que no estuvo ahí. Usa la hora, el lugar, el rumbo, un mapa de alturas y la posición de los astros. Todo lo que dice está en violeta.</p>
<div class="mono" style="position:absolute;left:10mm;right:10mm;top:78mm;font-size:6.5pt;line-height:1.3;{v}">{acta}</div>
<div class="pasos" style="position:absolute;left:10mm;right:10mm;bottom:15mm">{pasos}</div>'''
    der = f'''<div style="position:absolute;left:32mm;top:24mm;width:84mm;height:118mm;background:var(--blanco)"><img src="{REL}/propuesta.svg" style="width:84mm;height:118mm"></div>
<p class="nota" style="position:absolute;left:32mm;top:146mm;width:84mm">La propuesta de la placa M1, a tamaño real. En el cuadro, el perfil calculado de los cerros, el Illimani y la luna llena. En los bordes, lo que queda fuera: el sol, la plata y el litio.</p>
<p class="nota" style="position:absolute;left:32mm;top:164mm;width:84mm">Las cuatro cruces son las esquinas de la imagen. Sirven para poner la propuesta en su lugar sobre la copia.</p>'''
    return [pagina(izq, 12), pagina(der, 13)]


def raspar():
    pasos = ["<b>La copia,</b> en papel o en cianotipia. La placa mide 84 × 118 mm y la imagen va a 12 mm de arriba y de los lados.",
             "<b>La capa opaca.</b> Cera con pigmento blanco, pastel al óleo claro, témpera con jabón o grafito. Prueba primero en una copia fallida.",
             "<b>El violeta.</b> Carbónico entre la propuesta y la placa, cruces sobre esquinas. Repasa punto por punto con un bolígrafo sin tinta.",
             "<b>Raspa</b> lo que no le crees a la máquina. O lo que quieras volver a ver."]
    izq = accion(6, "Raspar", "Debajo está lo que recibió la hoja. Encima, lo que supuso la máquina. Tú decides cuánto queda.", pasos)
    s = Lienzo(128, 100)
    s.caja(0, 0, 128, 100, relleno="var(--casilla)", ancho=0)
    # Corte de la placa, muy ampliado: las capas y una raspadura que baja hasta la imagen
    x0, x1, y = 14, 114, 38
    capas = [("violeta", None, 0), ("capa opaca", "var(--blanco)", 14), ("imagen", TINTA, 5), ("papel", "#cfc8b8", 24)]
    yy = y
    a, b = 62, 84                                 # la raspadura
    for t, col, alto in capas:
        if t == "violeta":
            for i in range(26):
                x = x0+2+i*3.9
                if not a-3 < x < b+3:
                    s.circulo(x, yy-1, .75, relleno=VIOLETA, ancho=0)
            s.llamada(x0+2+3.9*3, yy-1, 32, 23, "la propuesta, en puntos", color=VIOLETA)
            continue
        if t == "capa opaca":
            s.linea((x0, yy), (a-2, yy), (a+1, yy+4), (a, yy+8), (a+4, yy+alto), (x0, yy+alto), cerrar=True, relleno=col, ancho=.25)
            s.linea((b+3, yy), (x1, yy), (x1, yy+alto), (b-2, yy+alto), (b, yy+9), (b+2, yy+5), cerrar=True, relleno=col, ancho=.25)
        else:
            s.caja(x0, yy, x1-x0, alto, relleno=col, ancho=.25)
        yy += alto
    s.texto(x0+3, y+8, "capa opaca", 2.4)
    s.texto(x0+3, y+17.4, "imagen", 2.4, color="var(--papel)")
    s.texto(x0+3, y+32, "papel", 2.4)
    s.linea((88, 13), (75, 47), ancho=.5); s.linea((91, 14), (77.4, 46), ancho=.5); s.linea((75, 47), (74.6, 51.4), (77.4, 46), ancho=.4)
    s.texto(93, 15, "punta", 2.4)
    s.texto(3, 97, "La placa en corte. Los espesores están exagerados.", 2.3)
    nota = '''<div style="display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:4mm"><p class="nota"><b style="color:var(--tinta)">Dos fotos con la misma luz,</b> antes y después. Anota qué se raspó primero y qué quedó. Esa lista es la respuesta de una persona a una suposición.</p>
<p class="nota"><b style="color:var(--tinta)">Sin placa todavía:</b> abre <span class="mono" style="font-size:6.8pt">esgrafiado.html</span> y raspa en la pantalla. Guarda cada incisión con su orden y puede repetirlas.</p></div>
<p class="nota" style="margin-top:3.5mm">Sobre cianotipia no uses jabón ni nada alcalino, porque borra el azul. Tampoco ácidos fuertes ni lavandina: pueden soltar un gas venenoso.</p>'''
    return [pagina(izq, 14), pagina(f"{s}{nota}", 15)]


def contratapa():
    mal = [("La hoja sale toda negra", "Entró luz. Repite la prueba: tapa puesta, diez minutos de sol por lado. Revisa las dos juntas."),
           ("Una mancha negra en un borde", "La junta de ese lado tiene un hueco, o la puerta no trabó."),
           ("La hoja sale blanca", "Faltó tiempo, o la cara brillante miraba atrás."),
           ("Cielo negro y calle en blanco", "Demasiado contraste. Busca sol velado o sombra."),
           ("Esquinas más claras", "En el negativo es normal: reciben entre 1,7 y 2,2 pasos menos de luz."),
           ("Todo corrido o doble", "Se movió la cámara. Menos altura en el trípode, o menos viento."),
           ("Borrosa de un solo lado", "La hoja se arqueó. Cambia la espuma por una más blanda."),
           ("La marca suelta quedó a la izquierda", "La imagen está en espejo."),
           ("Los puntos no calzan con los cerros", "El rumbo. Dos grados son 2 mm. Compara con una cumbre conocida.")]
    filas = "".join(f'<tr><td style="color:var(--tinta);white-space:normal;width:50mm;font-family:Hanken;font-weight:600;font-size:8.8pt">{a}</td><td style="font-family:Hanken;font-size:8.8pt;color:var(--tinta)">{b}</td></tr>' for a, b in mal)
    borde = "border-color:#8d8172"
    return pagina(f'''<div class="titular" style="font-size:34pt">Si algo sale mal</div>
<table class="datos" style="margin-top:7mm">{filas}</table>
<div class="mono" style="position:absolute;left:10mm;right:10mm;bottom:9mm;font-size:6.6pt;line-height:1.4">Manual de la Jayri P6.1. La Paz, 27 de diciembre de 2026.<br>Escrito antes de imprimir la primera cámara. Tiempos y medidas son calculados. Corrígelo con lápiz: la próxima edición sale de ahí.</div>''',
                  16, fondo=f"background:{CARTON};--filete:#8d8172;--gris:#4a443b")


def paginas():
    return [tapa(), indice(), partes(), *cargar(), *encuadrar(), *exponer(), *revelar(), *calcular(), *raspar(), contratapa()]
