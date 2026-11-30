"""Jayri, prototipo de taller (revisión en parametros.REVISION). CadQuery 2.7.

Piezas impresas:
  A  núcleo: cámara oscura, marco del papel, insertos, nivel, líneas de mira
  B  frente redondeado con cajeras para tornillos Allen
  C  corredera con el cráter-bocina y el estenopo
  D  plancha: óvalo que gira 90° sobre un poste de B; cerrada tapa la bocina (P3: tapa)
  E  respaldo con lengüeta y estrías
  K  soporte doblado, separado del núcleo por una ranura de sombra (P1/P2: costilla de A)
  P  pomo moleteado del pasador        Q  pomo hexagonal de los tornillos del respaldo (×2)
  F  portamáscaras del banco digital
"""
from math import sqrt, tan, radians, degrees, atan2, cos, sin, hypot
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import cadquery as cq
import ezdxf

ROOT = Path(__file__).resolve().parent
from parametros import (PAPEL_Z, AREA, ESTENOPO, RECORRIDO, GIRO, BOCA_RADIO, BOCA_Z, GARGANTA_RADIO,
                        JUNTA_FRONTAL, JUNTA_TRASERA, REVISION, LENGUETA, RANURA_JUEGO, NIVEL, MUESCAS,
                        SURCO, CRATER_RADIO, PLANCHA,
                        RADIO_FRENTE, CHAFLAN_FRENTE, RADIO_CUERPO, AVELLANADO, ESTRIAS, SOPORTE)

# Insertos M3. Delante bajan a ±47 para dejar pared a la cajera del tornillo Allen en B.
# Detrás quedan en ±48,8 para no tocar la junta trasera.
ANCLAJES_FRENTE = [(x, y) for x in (-32.5, 32.5) for y in (-47.0, 47.0)]
ANCLAJES_FONDO = [(x, y) for x in (-32.5, 32.5) for y in (-48.8, 48.8)]
TORNILLOS_SOPORTE = [(-25.0, 12.0), (25.0, 12.0), (0.0, 48.0)]   # (x, z) en la cara inferior de A


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(
        ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def cilindro(x, y, radio, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x,y).circle(radio).extrude(z1-z0)


def cilindro_y(x, z, radio, y0, y1):
    """Cilindro con eje vertical (Y)."""
    return cq.Workplane("XY").newObject([cq.Solid.makeCylinder(radio, y1-y0, cq.Vector(x,y0,z), cq.Vector(0,1,0))])


def ventana(x, y, radio, recorrido, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).center(x,y+recorrido/2)
            .slot2D(recorrido+2*radio, 2*radio, 90).extrude(z1-z0))


def rectangulo(ancho, alto, z0, z1):
    return caja(-ancho/2,ancho/2,-alto/2,alto/2,z0,z1)


def estriado(pieza, radio, cantidad, ancho, hondo, z0, z1):
    """Estrías longitudinales en un cilindro de eje Z centrado en el origen."""
    for i in range(cantidad):
        surco = (cq.Workplane("XY").newObject([cq.Solid.makeBox(2*hondo, ancho, z1-z0,
                 cq.Vector(radio-hondo, -ancho/2, z0))])
                 .rotate((0,0,0), (0,0,1), i*360/cantidad))
        pieza = pieza.cut(surco)
    return pieza


def cuerpo():
    envolvente = caja(-40,46,-52,52,.15,58).edges("|Z").fillet(RADIO_CUERPO)
    pieza = envolvente
    pieza = pieza.cut(caja(-13,13,-11,21,-1,4))
    junta_frontal = rectangulo(*JUNTA_FRONTAL[0],0,.85).cut(rectangulo(*JUNTA_FRONTAL[1],-1,1))
    pieza = pieza.cut(junta_frontal.translate((0,5,0)))
    pieza = pieza.cut(rectangulo(69,90,3.15,53.5))
    pieza = pieza.cut(rectangulo(*AREA,53,59)).cut(rectangulo(64.6,84.6,PAPEL_Z,59))
    # Muescas de borde: extienden la ventana y marcan el margen de cada negativo.
    for x0,x1,y0,y1 in MUESCAS:
        pieza = pieza.cut(caja(x0,x1,y0,y1,53,55.2))
    # Macizos de los insertos, recortados a la envolvente.
    for x,y in ANCLAJES_FRENTE:
        pieza = pieza.union(cilindro(x,y,5.25,.15,8).intersect(envolvente))
    for x,y in ANCLAJES_FONDO:
        pieza = pieza.union(cilindro(x,y,5.25,49,58).intersect(envolvente))
    junta = rectangulo(*JUNTA_TRASERA[0],57.3,59).cut(rectangulo(*JUNTA_TRASERA[1],57,60))
    pieza = pieza.cut(junta)
    for x,y in ANCLAJES_FRENTE:
        pieza = pieza.cut(cilindro(x,y,2.2,-1,6.8))
    for x,y in ANCLAJES_FONDO:
        if y > 0:  # atrás, solo los dos de arriba: abajo engancha la lengüeta de E
            pieza = pieza.cut(cilindro(x,y,2.2,50,60))
    # Insertos para fijar A sobre el soporte K, desde abajo.
    for x,z in TORNILLOS_SOPORTE:
        pieza = pieza.cut(cilindro_y(x,z,2.2,-53,-46))
    # Nivel de burbuja y líneas de mira.
    diametro, hondo, xn, zn = NIVEL
    pieza = pieza.cut(cq.Workplane("XZ").workplane(offset=-52).center(xn, zn).circle(diametro/2)
                      .extrude(hondo))
    for surco in lineas_de_mira():
        pieza = pieza.cut(surco)
    return pieza


def surco_recto(p0, p1, cara):
    """Surco de sección SURCO entre dos puntos de una cara plana ('arriba' o 'izquierda')."""
    ancho, hondo = SURCO
    p0, p1 = cq.Vector(*p0), cq.Vector(*p1)
    largo = (p1 - p0).Length
    if cara == 'arriba':
        bloque = cq.Solid.makeBox(ancho, 2*hondo, largo, cq.Vector(-ancho/2, -hondo, 0))
        bloque = bloque.rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), degrees(atan2(p1.x-p0.x, p1.z-p0.z)))
    else:
        bloque = cq.Solid.makeBox(2*hondo, ancho, largo, cq.Vector(-hondo, -ancho/2, 0))
        bloque = bloque.rotate(cq.Vector(0,0,0), cq.Vector(1,0,0), degrees(atan2(-(p1.y-p0.y), p1.z-p0.z)))
    return cq.Workplane("XY").newObject([bloque.translate(p0)])


def lineas_de_mira():
    """Arriba: el campo horizontal. A la izquierda: el vertical en las dos alturas.

    Cada surco va desde la proyección del estenopo en la cara hasta el fondo, con
    la inclinación del rayo que llega al borde del papel. Se mira desde atrás,
    a lo largo del surco, y su prolongación marca el borde del encuadre.
    """
    ancho_papel, alto_papel = AREA
    fondo = 58.0
    t = (ancho_papel/2)/PAPEL_Z
    surcos = [surco_recto((0,52,.15),(s*fondo*t,52,fondo),'arriba') for s in (-1,1)]
    for h in (0.0, RECORRIDO):
        for borde in (alto_papel/2 - h, -(alto_papel/2 + h)):   # rayo al borde inferior y al superior
            y1 = h + fondo*borde/PAPEL_Z
            surcos.append(surco_recto((-40,h,.15),(-40,y1,fondo),'izquierda'))
    return surcos


def perfil_soporte():
    s = SOPORTE
    x_in = 46 + s['ranura']
    x_out = x_in + s['espesor']
    dx = (52 - s['quiebre_y'])*tan(radians(s['angulo']))
    return [(-40,-60),(x_out,-60),(x_out,s['quiebre_y']),(x_out+dx,52),(x_in+dx,52),
            (x_in,s['quiebre_y']),(x_in,-52),(-40,-52)]


def soporte():
    """K: placa doblada que recibe al núcleo, como el soporte de la referencia 3."""
    z0, z1 = SOPORTE['z']
    b0, b1 = SOPORTE['brazo_z']
    # Base de toda la profundidad y brazo más angosto: el núcleo negro asoma delante y detrás.
    base = caja(-40, 46+SOPORTE['ranura']+SOPORTE['espesor'], -60, -52, z0, z1)
    brazo = cq.Workplane("XY").workplane(offset=b0).polyline(perfil_soporte()).close().extrude(b1-b0)
    pieza = base.union(brazo).edges("|Z").fillet(1.0)
    # Tuerca 1/4-20 de 7/16" entre caras, que entra de costado; paso del tornillo del trípode.
    tuerca = (cq.Workplane("XZ").center(0,26).polygon(6,11.45*2/sqrt(3))
              .extrude(6).translate((0,-52.6,0)))
    entrada = caja(-42,0,-58.6,-52.6,20.275,31.725)
    paso = cq.Workplane("XZ").center(0,26).circle(3.5).extrude(7.8).translate((0,-52.2,0))
    pieza = pieza.cut(tuerca).cut(entrada).cut(paso)
    # Ranura para la lengüeta del respaldo E.
    ancho, espesor, largo = LENGUETA
    zc = 58 + 1.5
    pieza = pieza.cut(caja(-ancho/2-RANURA_JUEGO, ancho/2+RANURA_JUEGO, -52-largo-RANURA_JUEGO, -51.9,
                           zc-espesor/2-RANURA_JUEGO, zc+espesor/2+RANURA_JUEGO))
    # Tres M3 × 10 desde abajo, con cajera.
    for x,z in TORNILLOS_SOPORTE:
        pieza = pieza.cut(cilindro_y(x,z,1.7,-61,-51)).cut(cilindro_y(x,z,AVELLANADO[0]/2,-61,-60+AVELLANADO[1]))
    # Paso del cordón que ata el pasador al soporte, cerca del extremo del quiebre.
    s = SOPORTE
    y_cordon = 46.0
    x_cordon = 46 + s['ranura'] + (y_cordon - s['quiebre_y'])*tan(radians(s['angulo'])) + s['espesor']/2
    pieza = pieza.cut(cq.Workplane("XY").newObject([cq.Solid.makeCylinder(1.5, 30,
                      cq.Vector(x_cordon-15, y_cordon, SOPORTE['brazo_z'][0]+5), cq.Vector(1,0,0))]))
    return pieza


def bisel():
    """B: placa frontal redondeada (referencia 1) con cuatro Allen a ras (referencia 2)."""
    pieza = (caja(-42,48,-52,52,-5,.15).edges("|Z").fillet(RADIO_FRENTE)
             .faces("<Z").chamfer(CHAFLAN_FRENTE))
    pieza = pieza.cut(caja(-22.25,22.25,-34.6,44.6,-3.15,1))
    pieza = pieza.cut(ventana(0,0,CRATER_RADIO+1.5,RECORRIDO,-6,1))
    for y in (27,27+RECORRIDO):
        pieza = pieza.cut(cilindro(-15,y,1.12,-6,1))
    for x,y in ANCLAJES_FRENTE:
        pieza = pieza.cut(cilindro(x,y,1.7,-6,1)).cut(cilindro(x,y,AVELLANADO[0]/2,-6,-5+AVELLANADO[1]))
    # P4: el lugar de la plancha, grabado: contorno de la posición estacionada y arco del recorrido.
    for surco in dibujo_plancha():
        pieza = pieza.cut(surco)
    # Poste de la plancha (inserto M3 desde adelante) y perno de tope.
    px, py = PLANCHA['pivote']
    atras = BOCA_Z - PLANCHA['juego']
    pieza = pieza.union(cilindro(px,py,4.0,atras+.05,-4.9)).cut(cilindro(px,py,2.2,atras-1,atras+6))
    pieza = pieza.union(cilindro(px-PLANCHA['tope'],py,1.0,atras-PLANCHA['espesor']+.2,-4.9))
    return pieza


def plancha_cerrada_estadio(z0, z1, extra=0.0):
    cx, cy = PLANCHA['cerrada']
    r = PLANCHA['radio'] + extra
    return (cq.Workplane("XY").workplane(offset=z0).center(cx, cy)
            .slot2D(PLANCHA['largo']+2*r, 2*r, 90).extrude(z1-z0))


def girar_en_pivote(pieza, grados):
    px, py = PLANCHA['pivote']
    return pieza.rotate((px,py,0), (px,py,1), grados)


def dibujo_plancha():
    """Surcos en la cara de B: dónde descansa la plancha abierta y por dónde pasa su centro."""
    ancho, hondo = PLANCHA['surco']
    r = PLANCHA['radio'] + 1.2
    anillo = plancha_cerrada_estadio(-5-hondo, -4.9, r+ancho/2-PLANCHA['radio']).cut(
             plancha_cerrada_estadio(-6, -4, r-ancho/2-PLANCHA['radio']))
    surcos = [girar_en_pivote(anillo, 90)]
    px, py = PLANCHA['pivote']
    cx, cy = PLANCHA['cerrada']
    radio = hypot(cx-px, cy-py)
    a0 = atan2(cy-py, cx-px)
    for i in range(18):                       # arco del centro, en tramos cortos
        a = a0 + radians(90)*i/18
        b = a0 + radians(90)*(i+1)/18
        p0 = (px+radio*cos(a), py+radio*sin(a))
        p1 = (px+radio*cos(b), py+radio*sin(b))
        largo = hypot(p1[0]-p0[0], p1[1]-p0[1]) + ancho
        ang = degrees(atan2(p1[1]-p0[1], p1[0]-p0[0]))
        surcos.append(cq.Workplane("XY").workplane(offset=-5-hondo).center((p0[0]+p1[0])/2, (p0[1]+p1[1])/2)
                      .slot2D(largo, ancho, ang).extrude(hondo+.1))
    return surcos


def corredera():
    """C: placa deslizante con el cráter-bocina (referencia 4). El estenopo va en su dorso."""
    pieza = rectangulo(44,69,-3,0).union(cilindro(0,0,CRATER_RADIO,BOCA_Z,-2.9))
    embudo = cq.Solid.makeCone(BOCA_RADIO,GARGANTA_RADIO,-BOCA_Z,cq.Vector(0,0,BOCA_Z),cq.Vector(0,0,1))
    pieza = pieza.cut(embudo)
    return pieza.cut(cilindro(-15,27,1.12,-4,1))


def obturador():
    """D: plancha. Óvalo que tapa la bocina en las dos alturas, brazo y cubo sobre el poste de B.

    Lleva un terciopelo de 1 mm pegado en el dorso del óvalo: sella contra la boca y da fricción.
    El tope es un perno de B que corre por una ranura de 90° del cubo.
    """
    atras = BOCA_Z - PLANCHA['juego']
    frente = atras - PLANCHA['espesor']
    px, py = PLANCHA['pivote']
    cx, cy = PLANCHA['cerrada']
    pieza = plancha_cerrada_estadio(frente, atras)
    largo = hypot(px-cx, py-cy)
    angulo = degrees(atan2(py-cy, px-cx))
    brazo = (cq.Workplane("XY").workplane(offset=frente).center((px+cx)/2, (py+cy)/2)
             .slot2D(largo, PLANCHA['brazo'], angulo).extrude(PLANCHA['espesor']))
    pieza = pieza.union(brazo).union(cilindro(px,py,PLANCHA['cubo'],frente,atras))
    # Pestaña para el dedo, del lado opuesto al pivote.
    pieza = pieza.union(cilindro(cx-PLANCHA['radio'],cy,5.0,frente,atras))
    pieza = pieza.cut(cilindro(px,py,1.7,frente-1,atras+1))
    t = PLANCHA['tope']
    ranura = (cq.Workplane("XY").workplane(offset=frente-1).center(px,py)
              .moveTo(0,t+1.2).radiusArc((-t-1.2,0),-(t+1.2)).lineTo(-t+1.2,0)
              .radiusArc((0,t-1.2),t-1.2).close().extrude(PLANCHA['espesor']+2))
    pieza = pieza.cut(ranura).cut(cilindro(px-t,py,1.2,frente-1,atras+1)).cut(cilindro(px,py+t,1.2,frente-1,atras+1))
    return pieza


def tapa():
    """E: respaldo con lengüeta abajo, dos tornillos arriba y estrías para encontrarlo a oscuras."""
    pieza = caja(-40,46,-52,52,58,61).edges("|Z").fillet(RADIO_CUERPO).union(rectangulo(62,82,56.25,58))
    ancho, espesor, largo = LENGUETA
    zc = 58 + 1.5
    pieza = pieza.union(caja(-ancho/2, ancho/2, -52-largo, -51.99, zc-espesor/2, zc+espesor/2))
    a, alto, paso = ESTRIAS
    x = -34.0
    while x <= 40.0:
        pieza = pieza.union(caja(x-a/2, x+a/2, -42, 32, 60.99, 61+alto))
        x += paso
    for x,y in ANCLAJES_FONDO:
        if y > 0:
            pieza = pieza.cut(cilindro(x,y,1.7,57,62.5))
    return pieza


def pomo_pasador():
    """P: pomo moleteado para el pasador Ø2 (referencia 2). Se pega en la cabeza del pasador."""
    pieza = cilindro(0,0,4.5,0,6)
    pieza = estriado(pieza, 4.5, 18, .7, .4, -1, 7)
    return pieza.cut(cilindro(0,0,1.05,2,7))


def pomo_hexagonal():
    """Q: pomo hexagonal para los tornillos M3 del respaldo (referencia 4). Se pega en la cabeza."""
    pieza = cq.Workplane("XY").polygon(6, 11/(sqrt(3)/2)).extrude(8).edges(">Z").chamfer(.6)
    return pieza.cut(cilindro(0,0,2.85,-1,3.2))


def portamascara():
    perfil = [(-12,-12),(12,-12),(12,8),(8,12),(-12,12)]
    pieza = cq.Workplane("XY").polyline(perfil).close().extrude(1.5)
    pieza = pieza.cut(rectangulo(9,8,-1,3))
    return pieza.cut(cilindro(-9,-8,1.05,-1,3)).cut(
        cq.Workplane("XY").workplane(offset=-1).center(9,-8).slot2D(3.1,2.1).extrude(4))


def movil(piezas, desplazamiento, giro):
    """C sube con el estenopo. La plancha D gira sobre su poste fijo en B: 0° cerrada, 90° abierta."""
    return piezas['C'].translate((0,desplazamiento,0)), girar_en_pivote(piezas['D'], giro)


def piezas_impresas():
    return dict(A=cuerpo(), B=bisel(), C=corredera(), D=obturador(), E=tapa(), K=soporte(),
                P=pomo_pasador(), Q=pomo_hexagonal(), F=portamascara())


def exportar():
    piezas = piezas_impresas()
    colores = dict(A='#1d2224', B='#c9cdca', C='#16191a', D='#1b1d1e', E='#2b3134', K='#7c8486')
    conjunto = cq.Assembly(name=f"Jayri_{REVISION}")
    c,d = movil(piezas,RECORRIDO,GIRO)
    for nombre, pieza in dict(A=piezas['A'],B=piezas['B'],C=c,D=d,E=piezas['E'],K=piezas['K']).items():
        conjunto.add(pieza,name=nombre,color=cq.Color(colores[nombre]))
    lamina = rectangulo(10,10,0,.04).cut(cilindro(0,0,ESTENOPO/2,-1,1))
    conjunto.add(lamina.translate((0,RECORRIDO,0)),name="G-estenopo",color=cq.Color("#292b29"))
    conjunto.add(rectangulo(64,84,PAPEL_Z,PAPEL_Z+.24),name="H-papel",color=cq.Color("#ebe9df"))
    # Pomos en posición: el del pasador sobre B (posición elevada), los hexagonales sobre E.
    conjunto.add(piezas['P'].rotate((0,0,0),(1,0,0),180).translate((-15,27+RECORRIDO,-5)),
                 name="P-pomo",color=cq.Color('#1b1d1e'))
    for i,(x,y) in enumerate([a for a in ANCLAJES_FONDO if a[1] > 0]):
        conjunto.add(piezas['Q'].translate((x,y,61)),name=f"Q-pomo-{i+1}",color=cq.Color('#1b1d1e'))
    with TemporaryDirectory() as carpeta, ZipFile(ROOT/'fabricacion.zip','w',ZIP_DEFLATED) as z:
        ruta = Path(carpeta)
        conjunto.export(str(ruta/f'Jayri-{REVISION}.step'))
        z.write(ruta/f'Jayri-{REVISION}.step',f'Jayri-{REVISION}.step')
        for nombre,pieza in piezas.items():
            assert pieza.val().isValid() and len(pieza.solids().vals()) == 1, nombre
            cq.exporters.export(pieza,str(ruta/(nombre+'.stl')),tolerance=.04,angularTolerance=.12)
            z.write(ruta/(nombre+'.stl'),nombre+'.stl')
        for nombre, (exterior, interior) in [('frontal', JUNTA_FRONTAL), ('trasera', JUNTA_TRASERA)]:
            plano = ezdxf.new()
            plano.units = ezdxf.units.MM
            for ancho,alto in (exterior,interior):
                x,y = ancho/2,alto/2
                plano.modelspace().add_lwpolyline([(-x,-y),(x,-y),(x,y),(-x,y)],close=True)
            archivo = ruta / f'junta-{nombre}.dxf'
            plano.saveas(archivo)
            z.write(archivo,archivo.name)
        cq.exporters.export(piezas['F'],str(ruta/'F-portamascara.step'))
        z.write(ruta/'F-portamascara.step','F-portamascara.step')
    return piezas


if __name__ == '__main__':
    exportar()
