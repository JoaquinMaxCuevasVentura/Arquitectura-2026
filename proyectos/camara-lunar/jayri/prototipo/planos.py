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
    A,B,C,D,E,F = cad.cuerpo(),cad.bisel(),cad.corredera(),cad.obturador(),cad.tapa(),cad.portamascara()
    c,d = cad.movil(dict(C=C,D=D),cad.RECORRIDO,cad.GIRO)
    conjunto = cq.Compound.makeCompound([p.val() for p in (A,B,c,d,E)]).BoundingBox()
    envolvente = " × ".join(f"{v:.2f}".rstrip('0').rstrip('.').replace('.',',') for v in (conjunto.xlen,conjunto.ylen,conjunto.zlen))
    hoja(1,'Conjunto y montaje','Vista de las piezas modeladas con el obturador abierto y la corredera elevada.')
    PDF.drawImage(str(cad.ROOT/f'{R}.jpg'),12,47,162,120,preserveAspectRatio=True)
    notas(182,164,99,[
        ('Envolvente nominal',f'{envolvente} (ancho × alto × fondo). Añadir las cabezas de tornillo y del pasador.'),
        ('Orden de montaje','Instalar seis insertos en A (cuatro delante, dos detrás arriba), la tuerca de trípode y el nivel de burbuja Ø12. Fijar el estenopo a C. Introducir C en B desde atrás, atornillar B a A y montar D desde el exterior. Cargar papel a oscuras, enganchar la lengüeta de E en la base, cerrar y apretar a mano los dos tornillos moleteados.'),
        ('Orientación y datums','X horizontal, Y arriba y Z desde la abertura hacia el papel. Origen en el estenopo centrado. El eje óptico nominal pasa por X=0.'),
        ('Proceso','A–E en PETG opaco. Acabado satinado exterior opcional. Mantener negro mate el interior del cráter. F es una pieza independiente de banco.'),
        ('Cambios respecto de P1','Respaldo sin herramientas (lengüeta y dos tornillos moleteados en vez de cuatro tornillos). Hoja D con 0,6 de juego y reborde de laberinto en C (P1: 0,05). Macizos de insertos recortados a la caja. Nivel de burbuja, líneas de mira grabadas y muescas de borde en el marco del papel.'),
        ('Intercambio','STEP en mm y STL de cada pieza en fabricacion.zip. Tornillería, juntas y pasador se especifican en el listado de compras.')])
    texto(12,32,'A  núcleo y costilla      B  frente      C  corredera y cráter      D  obturador      E  tapa',3.2,TINTA,True)
    PDF.showPage()

    hoja(2,'Sección óptica y apoyos','Corte paralelo a YZ por X=0,01. Distancias referidas al plano de la lámina.')
    ox,oy,k=46,105,1.15
    distancia, alto = cad.PAPEL_Z, cad.AREA[1]
    for pieza,col in [(A,TINTA),(B,TINTA),(C.translate((0,cad.RECORRIDO,0)),VERDE),(E,TINTA)]:
        seccion(pieza,'YZ',.01,ox,oy,k,col)
    for h,col in [(0,'#8c9691'),(cad.RECORRIDO,VERDE)]:
        for y in (-alto/2,alto/2): linea(ox,oy+k*h,ox+distancia*k,oy+y*k,col,.15)
    linea(ox+distancia*k,oy-alto*k/2,ox+distancia*k,oy+alto*k/2,COBRE,.38)
    horizontal(ox,ox+distancia*k,26,medida(distancia)); vertical(130,oy-alto*k/2,oy+alto*k/2,medida(alto))
    texto(16,166,'Luz',3); texto(72,166,'Núcleo',3); texto(112,166,'Tapa',3)
    notas(151,168,130,[
        ('Distancia funcional',f'Lámina en Z=0. Emulsión en Z={medida(distancia)}. Objetivo {medida(distancia)} ±0,35 montado. Medir en ambas alturas usando hoja testigo.'),
        ('Apoyo posterior','Ventana 60 × 80. El marco termina en Z=55. Caja de papel 64,6 × 84,6 desde Z=55 a 58. Hoja 64 × 84.'),
        ('Presor','Almohadilla negra sobre el resalto de E. Medir el espesor de la hoja. Para papel de 0,24, el hueco bajo el resalto es 1,01. Ajustar la espuma para contacto parejo.'),
        ('Guía frontal','Cara de A en Z=+0,15. C abarca -3 a 0. El rebaje de B llega a -3,15. Juego axial nominal total 0,30 antes de lámina, cinta y sellos.'),
        ('Abertura intercambiable',f'Aluminio 10 × 10, espesor inicial 0,02–0,04. Orificio Ø{medida(cad.ESTENOPO)} ±0,02. Inspeccionar rebaba y diámetro con escala. Sujetar por los bordes en la cara posterior de C.')])
    PDF.showPage()

    hoja(3,'A · Núcleo, costilla y fijación','Secciones transversales. Misma orientación X/Y en ambas vistas, sin espejar el respaldo.')
    seccion(A,'XY',.5,51,118,.77); seccion(A,'XY',57.7,148,118,.77)
    centro(51,118); centro(148,118)
    texto(17,171,'Frontal   Z=0,5',3,VERDE,True);texto(116,171,'Posterior   Z=57,7',3,VERDE,True)
    horizontal(51-40*.77,51+65*.77,64,'105')
    notas(202,168,82,[
        ('Caja central','X=-40…46; Y=-52…52; Z=0,15…58. Boca 26 × 32 centrada en (0,5). Cámara interior 69 × 90 desde Z=3,15.'),
        ('Insertos M3','Cuatro delante y dos detrás arriba, centros (±32,5; ±48,8). Piloto Ø4,4 nominal. Macizos Ø10,5 recortados a la caja. Profundidad 6,65 delante y 8 detrás. Ajustar al inserto real con probeta.'),
        ('Respaldo y código','Ranura en la base para la lengüeta de E: 38,6 × 2,4, 3,3 de hondo. Muescas de borde en la ventana de 60 × 80: dos en el lado −Y (X −24…−22 y −19…−17) y una en el lado −X (Y 30…32), 1,2 hacia el margen. En el positivo quedan dos arriba y una a la derecha. Nivel Ø12,3 × 4 en la cara superior, centro X=0, Z=42. Surcos de mira 0,8 × 0,5.'),
        ('Costilla','X=57…65. Unión por la base y el puente posterior. Hueco lateral 11. Perfil poligonal acotado abajo.'),
        ('Trípode','Rosca metálica 1/4–20 UNC. Centro X=0, Z=26. Hueco hexagonal 11,45 entre caras × 6 de alto. Paso Ø7. Retener la tuerca en su canal lateral.')])
    texto(13,51,'Perfil de la costilla (Z,Y), en orden de contorno',3.1,TINTA,True)
    texto(13,44,'(-2,-60)  (62,-60)  (62,8)  (36,52)  (29,48)  (54,6)  (54,-52)  (-2,-52)',2.9)
    texto(13,32,'Junta anterior 34 × 39 / 30 × 35, centro (0,5), profundidad 0,70.',3)
    texto(13,25,'Junta posterior 74 × 91 / 68 × 87, centro (0,0), profundidad 0,70.',3)
    PDF.showPage()

    hoja(4,'B y C · Guía y posicionamiento','Secciones en posición centrada. El estenopo y el obturador suben juntos.')
    seccion(B,'XY',-4,62,114,.98); seccion(C,'XY',-1.5,155,114,1.05)
    seccion(C,'XY',-7.3,155,114,1.05,VERDE);centro(62,114);centro(155,114)
    horizontal(62-42*.98,62+48*.98,56,'90');horizontal(155-22*1.05,155+22*1.05,68,'44')
    texto(25,172,'B   ·   cara anterior',3,VERDE,True);texto(128,163,'C   ·   corredera',3,VERDE,True)
    notas(197,169,86,[
        ('Bisel B','Espesor 5,15. Cuatro Ø3,4 en patrón de A. Alojamiento trasero 44,50 × 79,20 centrado en (0,5), profundidad 3,30.'),
        ('Corredera C',f'44 × 69 × 3. Desplazamiento vertical {medida(cad.RECORRIDO)}. Holgura lateral 0,25 por lado. Cráter exterior Ø38,5, boca útil Ø{medida(2*cad.BOCA_RADIO)} en Z={medida(cad.BOCA_Z)}, garganta Ø{medida(2*cad.GARGANTA_RADIO)} en Z=0.'),
        ('Enclavamiento','Pasador liso Ø2; salida bajo cabeza 4,7. En B, dos Ø2,24 en X=-15, Y=27 y 37. En C, un Ø2,24 en (-15,27). Atar el pasador a la costilla.'),
        ('Pivote y tope','En C, pivote (14,20), apoyo Ø6 y piloto Ø1,62 hasta Z=-0,6. Tope fijo (8,20), Ø2, hasta Z=-9,35.')])
    texto(13,40,'Contorno B (X,Y) desde el vértice inferior izquierdo',3.1,TINTA,True)
    texto(13,33,'(-42,-52)  (39,-52)  (48,-42)  (48,41)  (40,52)  (-35,52)  (-42,45)',3)
    PDF.showPage()

    hoja(5,'D y E · Obturador y respaldo','Dos posiciones límite del obturador. La tapa comprime el papel contra el plano de registro.')
    for giro,ox in [(0,41),(90,110)]:
        pieza=D.rotate((14,20,0),(14,20,1),giro)
        seccion(pieza,'XY',-9,ox,123,.85)
        centro(ox,123)
        texto(ox-13,153,'Cerrado' if not giro else 'Abierto 90°',3,VERDE,True)
    seccion(E,'XY',59,63,60,.72);seccion(E,'XY',57,63,60,.72,VERDE)
    horizontal(63-40*.72,63+46*.72,18,'86')
    notas(170,167,113,[
        ('Hoja D','Disco Ø41 y pestaña de accionamiento, espesor 2. Centro en (0,0) al cerrar. Pivote Ø2,3 en (14,20), cubo Ø18.'),
        ('Sector limitado','Ranura arqueada R6, ancho 2,4 con extremos redondos. Abarca 90° entre los ejes +Y y -X alrededor del pivote. Ajustar M2 × 6 y arandela para giro libre y contacto ligero.'),
        ('Sello del cráter','Boca útil Ø35 y reborde de laberinto Ø35–36,6 × 0,4 en C. Juego hoja-corona 0,6 y hoja-reborde 0,2: la luz rasante sube el reborde y vuelve a bajar. Medir el giro y el cierre con luz oblicua.'),
        ('Tapa E','86 × 104 × 3. Dos orificios Ø3,4 arriba en el patrón de A y lengüeta inferior 38 × 1,8 × 3 que engancha en la base. Resalto centrado en el eje óptico 62 × 82 × 1,75. Añadir presor de espuma cortado a 59 × 79.'),
        ('Cierre','Enganchar la lengüeta, girar E hasta asentar y apretar a mano los dos tornillos moleteados M3 × 10. Ensayar fuga con una hoja testigo y otra sin exponer.')])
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
        ('Calibración','Etiquetar placa, cara, orientación y distancia. Registrar RAW oscuro, PSF de punto y escena sin mover el cartucho. Repetir tras tres desmontajes. Comparar con la PSF del dibujo y con la PSF propia de cada montaje.'),
        ('Criterios de taller',f'En {R}, tolerancia general propuesta ±0,25; dimensiones ópticas y ajustes según hoja. Desbarbar, medir la impresión y ensayar guías y pilotos antes de imprimir todos los cuerpos.')])
    PDF.showPage();PDF.save()


if __name__=='__main__':
    planos()
