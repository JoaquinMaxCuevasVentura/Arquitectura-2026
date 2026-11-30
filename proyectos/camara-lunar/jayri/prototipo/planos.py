"""Láminas A4 horizontales a partir de secciones del CAD de Jayri (revisión en parametros.REVISION)."""
from math import radians, cos, sin
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
import cadquery as cq
import cad

R = cad.REVISION
PDF = Canvas(str(cad.ROOT / f'planos-{R}.pdf'), pagesize=(297*mm,210*mm))
PDF.setTitle(f'Jayri {R} | Planos del prototipo')
TINTA = '#202c2b'
VERDE = '#256852'
COBRE = '#9a4b2d'


def linea(x,y,X,Y,color=TINTA,ancho=.22):
    PDF.setStrokeColor(HexColor(color)); PDF.setLineWidth(ancho); PDF.line(x,y,X,Y)


def texto(x,y,s,t=3,color=TINTA,negrita=False):
    PDF.setFillColor(HexColor(color)); PDF.setFont('Helvetica-Bold' if negrita else 'Helvetica', t)
    PDF.drawString(x,y,s)


def medida(v):
    return f"{v:g}".replace(".",",")


def notas(x,y,ancho,entradas):
    for titulo,detalle in entradas:
        texto(x,y,titulo,3.25,VERDE,True); y-=5.2
        for frase in simpleSplit(detalle,'Helvetica',3,ancho):
            texto(x,y,frase); y-=4.4
        y-=3.3
    assert y>9, 'Notas fuera del margen'


def hoja(n,titulo,sub):
    PDF.scale(mm,mm); texto(12,193,'Jayri',8,TINTA,True)
    texto(39,194,titulo,5,TINTA,True); texto(39,186,sub,3.1)
    linea(12,181,285,181,'#9aada5')
    linea(12,13,285,13,'#9aada5')
    texto(12,7,f'{R}   /   Desarrollo para prototipo   /   mm   /   Prevalecen las cotas nominales',2.7)
    texto(258,7,f'JY-{R}  ·  {n}/6',2.7)


def seccion(pieza,plano,corte,ox,oy,k=1,color=TINTA):
    objeto=cq.Workplane(plano).newObject([pieza.val()]).section(corte)
    for e in objeto.edges().vals():
        puntos=e.sample(.055)[0]
        if e.IsClosed(): puntos.append(puntos[0])
        trayecto=PDF.beginPath()
        for i,v in enumerate(puntos):
            u,w=(v.x,v.y) if plano=='XY' else (v.z,v.y)
            if i==0: trayecto.moveTo(ox+k*u,oy+k*w)
            else: trayecto.lineTo(ox+k*u,oy+k*w)
        PDF.setStrokeColor(HexColor(color)); PDF.setLineWidth(.27)
        PDF.drawPath(trayecto)


def horizontal(a,b,y,rotulo):
    linea(a,y,b,y,VERDE,.16)
    for x in (a,b): linea(x-1,y-1,x+1,y+1,VERDE)
    texto((a+b)/2-4,y+1.7,rotulo,2.9,VERDE,True)


def vertical(x,a,b,rotulo):
    linea(x,a,x,b,VERDE,.16)
    for y in (a,b): linea(x-1,y-1,x+1,y+1,VERDE)
    PDF.saveState(); PDF.translate(x-1,(a+b)/2-4); PDF.rotate(90)
    texto(0,0,rotulo,2.9,VERDE,True); PDF.restoreState()


def centro(x,y):
    linea(x-2,y,x+2,y,COBRE); linea(x,y-2,x,y+2,COBRE)


def planos():
    P = cad.piezas_impresas()
    A,B,C,D,E,F,K = (P[k] for k in 'ABCDEFK')
    c,d = cad.movil(P,cad.RECORRIDO,cad.GIRO)
    conjunto = cq.Compound.makeCompound([q.val() for q in (A,B,c,E,K)]).BoundingBox()
    envolvente = " × ".join(f"{v:.0f}" for v in (conjunto.xlen,conjunto.ylen,conjunto.zlen))
    hoja(1,'Conjunto y montaje','Vista de las piezas modeladas con la plancha abierta y la corredera elevada.')
    PDF.drawImage(str(cad.ROOT/f'{R}.jpg'),12,47,162,120,preserveAspectRatio=True)
    notas(182,164,99,[
        ('Envolvente nominal',f'{envolvente} (ancho × alto × fondo), sin pomos.'),
        ('Orden de montaje','Insertos M3 en A: cuatro delante, dos detrás arriba y tres abajo. Tuerca 1/4-20 en K por su canal lateral. Atornillar K bajo A (tres Allen M3 × 10). Fijar el estenopo a C, meter C en B desde atrás y atornillar B a A con cuatro Allen M3 × 8 a ras. Pegar el nivel, el pomo P en el pasador y los pomos Q en los tornillos del respaldo. Pegar terciopelo de 1 mm en el dorso del óvalo de la plancha D y montarla en su poste con un M3 × 8 y una arandela ondulada.'),
        ('Uso','Cargar el papel a oscuras, enganchar E en la base y apretar los pomos Q a mano. Nivelar con la burbuja y encuadrar con las líneas de mira. Elegir la altura con el pasador con la plancha cerrada. Para exponer, girar la plancha hasta su lugar grabado y volver a cerrarla.'),
        ('Proceso','A, C, D, E, P y Q en PETG negro mate; B en PETG claro; K en PETG gris. Interior del cráter negro mate.'),
        ('Cambios respecto de P3','Vuelve la plancha D: un óvalo que gira 90° sobre un poste fijo en B, tapa la bocina en las dos alturas y se estaciona sobre su contorno grabado. Reemplaza a la tapa del P3. El resto sigue igual: bocina, soporte K, frente redondeado, estrías y pomos.')])
    texto(12,32,'A núcleo   B frente   C corredera y bocina   D plancha   E respaldo   K soporte   P, Q pomos',3.2,TINTA,True)
    PDF.showPage()

    hoja(2,'Sección óptica y apoyos','Corte paralelo a YZ por X=0,01. Distancias referidas al plano de la lámina.')
    ox,oy,k=50,105,1.1
    distancia, alto = cad.PAPEL_Z, cad.AREA[1]
    for pieza,col in [(A,TINTA),(B,TINTA),(C.translate((0,cad.RECORRIDO,0)),VERDE),(E,TINTA),(K,'#8c9691')]:
        seccion(pieza,'YZ',.01,ox,oy,k,col)
    for h,col in [(0,'#8c9691'),(cad.RECORRIDO,VERDE)]:
        for y in (-alto/2,alto/2): linea(ox,oy+k*h,ox+distancia*k,oy+y*k,col,.15)
    linea(ox+distancia*k,oy-alto*k/2,ox+distancia*k,oy+alto*k/2,COBRE,.38)
    horizontal(ox,ox+distancia*k,26,medida(distancia)); vertical(132,oy-alto*k/2,oy+alto*k/2,medida(alto))
    texto(16,166,'Luz',3); texto(76,166,'Núcleo',3); texto(116,166,'Respaldo',3)
    notas(151,168,130,[
        ('Distancia funcional',f'Lámina en Z=0. Emulsión en Z={medida(distancia)}. Objetivo {medida(distancia)} ±0,35 montado. Medir en ambas alturas usando hoja testigo.'),
        ('Apoyo posterior','Ventana 60 × 80 con tres muescas de borde. El marco termina en Z=55. Caja de papel 64,6 × 84,6 desde Z=55 a 58. Hoja 64 × 84.'),
        ('Presor','Almohadilla negra sobre el resalto de E. Para papel de 0,24, el hueco bajo el resalto es 1,01. Ajustar la espuma para contacto parejo.'),
        ('Guía frontal','Cara de A en Z=+0,15. C abarca -3 a 0. El rebaje de B llega a -3,15. Juego axial nominal total 0,30 antes de lámina, cinta y sellos.'),
        ('Bocina',f'Boca Ø{medida(2*cad.BOCA_RADIO)} en Z={medida(cad.BOCA_Z)}, garganta Ø{medida(2*cad.GARGANTA_RADIO)} en Z=0, exterior Ø{medida(2*cad.CRATER_RADIO)}. El rayo a la esquina más lejana (+10) pasa con 2,1 de margen en la boca y 1,8 en la garganta.')])
    PDF.showPage()

    hoja(3,'A y K · Núcleo y soporte','Secciones transversales vistas desde el frente. K se atornilla bajo A y deja 3 mm de ranura de sombra.')
    seccion(A,'XY',.5,46,120,.72); seccion(K,'XY',40,138,120,.72,'#5c6b66')
    centro(46,120); texto(17,171,'A frontal   Z=0,5',3,VERDE,True); texto(104,171,'K   Z=40',3,VERDE,True)
    horizontal(46-40*.72,46+46*.72,72,'86'); horizontal(138-40*.72,138+cad.perfil_soporte()[3][0]*.72,72,medida(round(40+cad.perfil_soporte()[3][0],1)))
    s = cad.SOPORTE
    notas(200,168,84,[
        ('Caja central',f'X=-40…46; Y=-52…52; Z=0,15…58. Aristas a lo largo de Z con radio {medida(cad.RADIO_CUERPO)}. Boca 26 × 32 centrada en (0,5). Cámara interior 69 × 90 desde Z=3,15.'),
        ('Insertos M3','Delante en (±32,5; ±47), detrás arriba en (±32,5; 48,8), piloto Ø4,4. Tres más en la cara inferior para K, en (X,Z) = (±25; 12) y (0; 48).'),
        ('Soporte K',f'Base 95 × 8 de toda la profundidad (Z −2…61). Brazo de {medida(s["espesor"])} a {medida(s["ranura"])} del núcleo, Z {medida(s["brazo_z"][0])}…{medida(s["brazo_z"][1])}, quebrado a {medida(s["angulo"])}° desde Y={medida(s["quiebre_y"])}. Paso Ø3 para el cordón de la tapa.'),
        ('Trípode','Tuerca 1/4–20 UNC en K. Centro X=0, Z=26. Hueco hexagonal 11,45 entre caras × 6. Paso Ø7. Ranura de la lengüeta de E: 38,6 × 2,4 × 3,3.'),
        ('Código y nivel','Muescas de borde: dos en el lado −Y y una en el −X; en el positivo quedan dos arriba y una a la derecha. Nivel Ø12,3 × 4 arriba, centro X=0, Z=42. Surcos de mira 0,8 × 0,5.')])
    texto(13,44,'Perfil del soporte K (X,Y), en orden de contorno',3.1,TINTA,True)
    texto(13,37,'  '.join(f'({medida(round(x,1))},{medida(round(y,1))})' for x,y in cad.perfil_soporte()),2.9)
    texto(13,27,'Junta anterior 34 × 39 / 30 × 35, centro (0,5), profundidad 0,70.   Junta posterior 74 × 91 / 68 × 87, centro (0,0), profundidad 0,70.',3)
    PDF.showPage()

    hoja(4,'B y C · Frente y corredera','Secciones en posición centrada. La bocina y el estenopo suben juntos.')
    seccion(B,'XY',-4,62,114,.98); seccion(C,'XY',-1.5,155,114,1.05)
    seccion(C,'XY',-7.3,155,114,1.05,VERDE);centro(62,114);centro(155,114)
    horizontal(62-42*.98,62+48*.98,56,'90');horizontal(155-22*1.05,155+22*1.05,68,'44')
    texto(25,172,'B   ·   cara anterior',3,VERDE,True);texto(128,163,'C   ·   corredera y bocina',3,VERDE,True)
    notas(197,169,86,[
        ('Frente B',f'90 × 104 × 5,15, esquinas R{medida(cad.RADIO_FRENTE)} y chaflán {medida(cad.CHAFLAN_FRENTE)} en la cara anterior. Cuatro Ø3,4 con cajera Ø{medida(cad.AVELLANADO[0])} × {medida(cad.AVELLANADO[1])} para Allen M3 × 8 a ras. Alojamiento trasero 44,50 × 79,20, profundidad 3,30. Ventana de la bocina R{medida(cad.CRATER_RADIO+1.5)} con carrera {medida(cad.RECORRIDO)}.'),
        ('Poste y lugar de la plancha',f'Poste Ø8 en ({medida(cad.PLANCHA["pivote"][0])}; {medida(cad.PLANCHA["pivote"][1])}) hasta Z={medida(cad.BOCA_Z-cad.PLANCHA["juego"]+.05)}, con inserto M3. Perno de tope Ø2 a {medida(cad.PLANCHA["tope"])} del pivote. Grabados de {medida(cad.PLANCHA["surco"][0])} × {medida(cad.PLANCHA["surco"][1])}: contorno de la plancha estacionada y arco que recorre su centro.'),
        ('Corredera C',f'44 × 69 × 3. Bocina exterior Ø{medida(2*cad.CRATER_RADIO)} de Z={medida(cad.BOCA_Z)} a −2,9, boca Ø{medida(2*cad.BOCA_RADIO)}, garganta Ø{medida(2*cad.GARGANTA_RADIO)}. Holgura lateral 0,25 por lado.'),
        ('Enclavamiento','Pasador liso Ø2, salida bajo cabeza 4,7, con el pomo moleteado P (Ø9 × 6) pegado. En B, dos Ø2,24 en X=-15, Y=27 y 37. En C, un Ø2,24 en (-15,27). Atar el pasador al soporte.')])
    PDF.showPage()

    hoja(5,'D y E · Plancha y respaldo','La plancha gira 90° sobre un poste de B. Cerrada tapa la bocina en las dos alturas; abierta descansa sobre su lugar grabado.')
    zp = cad.BOCA_Z - cad.PLANCHA['juego'] - cad.PLANCHA['espesor']/2
    seccion(B,'XY',-5.2,60,112,.72,'#8c9691')
    seccion(cad.movil(P,0,0)[1],'XY',zp,60,112,.72,VERDE)
    seccion(cad.movil(P,0,cad.GIRO)[1],'XY',zp,60,112,.72,TINTA)
    centro(60,112); horizontal(60-42*.72,60+48*.72,62,'90')
    texto(16,172,'B con la plancha cerrada (verde) y abierta (negro)',3,VERDE,True)
    bocina = C.translate((0,cad.RECORRIDO,0)).intersect(cad.caja(-25,25,-11,31,-20,1))
    seccion(bocina,'YZ',.01,150,104,1.6,TINTA); seccion(cad.movil(P,cad.RECORRIDO,0)[1],'YZ',.01,150,104,1.6,VERDE)
    texto(118,172,'Bocina y plancha cerrada, corte por X=0, 1,6:1',3,VERDE,True)
    pl = cad.PLANCHA
    notas(196,168,88,[
        ('Plancha D',f'Óvalo de {medida(2*pl["radio"])} × {medida(2*pl["radio"]+pl["largo"])}, espesor {medida(pl["espesor"])}, con brazo de {medida(pl["brazo"])} y cubo R{medida(pl["cubo"])}. Gira 90° sobre el poste de B; ranura de tope de 90° en el cubo. Pestaña R5 para el dedo.'),
        ('Sello',f'Juego de {medida(pl["juego"])} con la boca de la bocina en las dos alturas, lleno con terciopelo negro de 1 mm pegado en el dorso del óvalo. El terciopelo sella y frena: la plancha queda donde se la deja.'),
        ('Fuera del haz','Abierta, el óvalo queda horizontal abajo a la derecha, a 2,3 mm del haz más cercano (esquina inferior, altura 0). Verificado con 24 rayos por altura.'),
        ('Respaldo E','Sin cambios desde P3: 86 × 104 × 3, lengüeta inferior que engancha en K, quince estrías y dos pomos hexagonales Q sobre M3 × 10.')])
    PDF.showPage()

    hoja(6,'F · Portamáscaras de banco','Exploración digital independiente de la cámara de papel. Plano de interfaz para una bancada de calibración.')
    seccion(F,'XY',.7,58,108,3);centro(58,108)
    horizontal(22,94,63,'24');vertical(17,72,144,'24')
    texto(16,48,'Cara posterior de F hacia el sensor.',3,TINTA,True)
    texto(16,40,'Escala gráfica ampliada. Mecanizar según cotas.',2.8)
    notas(121,166,161,[
        ('Portador indexado','Placa 24 × 24 × 1,5. Chaflán 4 × 4 en esquina superior derecha. Ventana centrada 9 × 8. Un taladro Ø2,1 en (-9,-8) y una ranura horizontal 3,1 × 2,1 en (+9,-8).'),
        ('Registro en banco','Dos espigas Ø2 a 18 entre ejes. El taladro fija la posición y la ranura absorbe el error de separación. Apoyar la placa sobre tres puntos coplanares y precargarla al mismo lado antes de cada captura.'),
        ('Distancia al sensor','Objetivo de ensayo 2,00 mm entre máscara y fotositos. Medir la distancia real incluida la ventana protectora. Diseñar el soporte para la variante HQ y su montura medida; F es el portador intercambiable.'),
        ('Calibración','Etiquetar placa, cara, orientación y distancia. Registrar RAW oscuro, PSF de punto y escena sin mover el cartucho. Calibrar con la luna llena. Comparar con la PSF del dibujo y con la PSF propia de cada montaje.'),
        ('Criterios de taller',f'En {R}, tolerancia general propuesta ±0,25; dimensiones ópticas y ajustes según hoja. Desbarbar, medir la impresión y ensayar guías y pilotos antes de imprimir todos los cuerpos.')])
    PDF.showPage();PDF.save()


if __name__=='__main__':
    planos()
