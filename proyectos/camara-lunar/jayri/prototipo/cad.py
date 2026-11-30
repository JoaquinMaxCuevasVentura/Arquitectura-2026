"""Jayri, prototipo de taller (revisión en parametros.REVISION). CadQuery 2.7."""
from math import sqrt
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED
import cadquery as cq
import ezdxf

ROOT = Path(__file__).resolve().parent
from parametros import (PAPEL_Z, AREA, ESTENOPO, RECORRIDO, GIRO, PIVOTE, BOCA_RADIO,
                        BOCA_Z, GARGANTA_RADIO, JUNTA_FRONTAL, JUNTA_TRASERA, REVISION,
                        JUEGO_HOJA, REBORDE, LENGUETA, RANURA_JUEGO, NIVEL, MUESCAS, SURCO)
ANCLAJES = [(x, y) for x in (-32.5, 32.5) for y in (-48.8, 48.8)]


def caja(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(
        ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def cilindro(x, y, radio, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x,y).circle(radio).extrude(z1-z0)


def ventana(x, y, radio, recorrido, z0, z1):
    return (cq.Workplane("XY").workplane(offset=z0).center(x,y+recorrido/2)
            .slot2D(recorrido+2*radio, 2*radio, 90).extrude(z1-z0))


def rectangulo(ancho, alto, z0, z1):
    return caja(-ancho/2,ancho/2,-alto/2,alto/2,z0,z1)


def cuerpo():
    pieza = caja(-40,46,-52,52,.15,58)
    pieza = pieza.cut(caja(-13,13,-11,21,-1,4))
    junta_frontal = rectangulo(*JUNTA_FRONTAL[0],0,.85).cut(rectangulo(*JUNTA_FRONTAL[1],-1,1))
    pieza = pieza.cut(junta_frontal.translate((0,5,0)))
    pieza = pieza.cut(rectangulo(69,90,3.15,53.5))
    pieza = pieza.cut(rectangulo(*AREA,53,59)).cut(rectangulo(64.6,84.6,PAPEL_Z,59))
    # P2: muescas de borde. Extienden la ventana y marcan el margen de cada negativo.
    for x0,x1,y0,y1 in MUESCAS:
        pieza = pieza.cut(caja(x0,x1,y0,y1,53,55.2))
    # Dos macizos por columna protegen los insertos en las paredes delgadas.
    # P2: se recortan a la envolvente; en P1 asomaban 2,05 mm por arriba.
    envolvente = caja(-40,46,-52,52,.15,58)
    for x,y in ANCLAJES:
        pieza = pieza.union(cilindro(x,y,5.25,.15,8).intersect(envolvente))
        pieza = pieza.union(cilindro(x,y,5.25,49,58).intersect(envolvente))
    junta = rectangulo(*JUNTA_TRASERA[0],57.3,59).cut(rectangulo(*JUNTA_TRASERA[1],57,60))
    pieza = pieza.cut(junta)
    for x,y in ANCLAJES:
        pieza = pieza.cut(cilindro(x,y,2.2,-1,6.8))
        if y > 0:  # P2: atrás solo los dos de arriba; abajo engancha la lengüeta de E.
            pieza = pieza.cut(cilindro(x,y,2.2,50,60))
    # Perfil local en Y,Z. La costilla cierra sobre la base y un puente posterior.
    perfil = [(-60,-2),(-60,62),(8,62),(52,36),(48,29),(6,54),(-52,54),(-52,-2)]
    costilla = cq.Workplane("YZ").workplane(offset=57).polyline(perfil).close().extrude(8)
    base = caja(-40,65,-60,-52,-2,62)
    pieza = pieza.union(base).union(costilla).union(caja(45,60,24,29,46,50))
    # Bolsillo lateral para tuerca 1/4-20 de 7/16 pulgadas entre caras.
    tuerca = (cq.Workplane("XZ").center(0,26).polygon(6,11.45*2/sqrt(3))
              .extrude(6).translate((0,-52.6,0)))
    entrada = caja(-42,0,-58.6,-52.6,20.275,31.725)
    paso = cq.Workplane("XZ").center(0,26).circle(3.5).extrude(7.8).translate((0,-52.2,0))
    pieza = pieza.cut(tuerca).cut(entrada).cut(paso)
    # P2: ranura en la base para la lengüeta del respaldo.
    ancho, espesor, largo = LENGUETA
    zc = 58 + 1.5
    pieza = pieza.cut(caja(-ancho/2-RANURA_JUEGO, ancho/2+RANURA_JUEGO, -52-largo-RANURA_JUEGO, -51.9,
                           zc-espesor/2-RANURA_JUEGO, zc+espesor/2+RANURA_JUEGO))
    # P2: alojamiento del nivel de burbuja y líneas de mira grabadas.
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
    medio = (p0 + p1) * .5
    if cara == 'arriba':
        bloque = cq.Solid.makeBox(ancho, 2*hondo, largo, cq.Vector(-ancho/2, -hondo, 0))
        angulo = __import__('math').degrees(__import__('math').atan2(p1.x-p0.x, p1.z-p0.z))
        bloque = bloque.rotate(cq.Vector(0,0,0), cq.Vector(0,1,0), angulo)
    else:
        bloque = cq.Solid.makeBox(2*hondo, ancho, largo, cq.Vector(-hondo, -ancho/2, 0))
        angulo = __import__('math').degrees(__import__('math').atan2(-(p1.y-p0.y), p1.z-p0.z))
        bloque = bloque.rotate(cq.Vector(0,0,0), cq.Vector(1,0,0), angulo)
    inicio = bloque.translate(p0)
    return cq.Workplane("XY").newObject([inicio])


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


def bisel():
    perfil = [(-42,-52),(39,-52),(48,-42),(48,41),(40,52),(-35,52),(-42,45)]
    pieza = cq.Workplane("XY").workplane(offset=-5).polyline(perfil).close().extrude(5.15)
    pieza = pieza.cut(caja(-22.25,22.25,-34.6,44.6,-3.15,1))
    for x,y,r in [(0,0,19.7),(14,20,3.35),(8,20,1.45)]:
        pieza = pieza.cut(ventana(x,y,r,RECORRIDO,-6,1))
    for y in (27,27+RECORRIDO):
        pieza = pieza.cut(cilindro(-15,y,1.12,-6,1))
    for x,y in ANCLAJES:
        pieza = pieza.cut(cilindro(x,y,1.7,-6,1))
    return pieza


def corredera():
    pieza = rectangulo(44,69,-3,0).union(cilindro(0,0,19.25,BOCA_Z,-2.9))
    embudo = cq.Solid.makeCone(BOCA_RADIO,GARGANTA_RADIO,-BOCA_Z,cq.Vector(0,0,BOCA_Z),cq.Vector(0,0,1))
    pieza = pieza.cut(embudo)
    extra = JUEGO_HOJA - .05
    pieza = pieza.union(cilindro(*PIVOTE,3,-7.65-extra,-2.9)).cut(cilindro(*PIVOTE,.81,-8-extra,-.6))
    pieza = pieza.union(cilindro(8,20,1,-9.35-extra,-2.9))
    # P2: reborde anular alrededor de la boca. Con la hoja 0,6 por delante deja 0,2 de paso
    # por encima: la luz rasante tiene que subir el reborde y volver a bajar.
    r0, r1, alto = REBORDE
    reborde = cilindro(0,0,r1,BOCA_Z-alto,BOCA_Z+.01).cut(cilindro(0,0,r0,BOCA_Z-alto-1,BOCA_Z+1))
    pieza = pieza.union(reborde)
    return pieza.cut(cilindro(-15,27,1.12,-4,1))


def obturador():
    x,y = PIVOTE
    pieza = cilindro(0,0,20.5,-9.7,-7.7).union(cilindro(x,y,9,-9.7,-7.7))
    pieza = pieza.union(caja(-3,6,-25,-18,-9.7,-7.7)).cut(cilindro(x,y,1.15,-11,-7))
    # Ranura anular de 90 grados. Los extremos redondos reciben el perno Ø2.
    centro = cq.Workplane("XY").workplane(offset=-11).center(x,y)
    ranura = (centro.moveTo(0,7.2).radiusArc((-7.2,0),-7.2).lineTo(-4.8,0)
              .radiusArc((0,4.8),4.8).close().extrude(5))
    pieza = pieza.cut(ranura).cut(cilindro(x-6,y,1.2,-11,-6)).cut(cilindro(x,y+6,1.2,-11,-6))
    return pieza.translate((0,0,-(JUEGO_HOJA-.05)))  # P2: 0,6 de juego con la corona


def tapa():
    pieza = caja(-40,46,-52,52,58,61).union(rectangulo(62,82,56.25,58))
    ancho, espesor, largo = LENGUETA
    zc = 58 + 1.5
    pieza = pieza.union(caja(-ancho/2, ancho/2, -52-largo, -51.99, zc-espesor/2, zc+espesor/2))
    for x,y in ANCLAJES:
        if y > 0:  # P2: dos tornillos moleteados arriba
            pieza = pieza.cut(cilindro(x,y,1.7,57,62))
    return pieza


def portamascara():
    perfil = [(-12,-12),(12,-12),(12,8),(8,12),(-12,12)]
    pieza = cq.Workplane("XY").polyline(perfil).close().extrude(1.5)
    pieza = pieza.cut(rectangulo(9,8,-1,3))
    return pieza.cut(cilindro(-9,-8,1.05,-1,3)).cut(
        cq.Workplane("XY").workplane(offset=-1).center(9,-8).slot2D(3.1,2.1).extrude(4))


def movil(piezas, desplazamiento, giro):
    eje = (*PIVOTE,0)
    hoja = piezas['D'].rotate(eje, (*PIVOTE,1), giro)
    return piezas['C'].translate((0,desplazamiento,0)), hoja.translate((0,desplazamiento,0))


def exportar():
    piezas = dict(A=cuerpo(), B=bisel(), C=corredera(), D=obturador(), E=tapa(), F=portamascara())
    colores = ['#374348','#afbab9','#343d40','#363334','#707e80']
    conjunto = cq.Assembly(name=f"Jayri_{REVISION}")
    c,d = movil(piezas,RECORRIDO,GIRO)
    for (nombre,pieza),color in zip(dict(A=piezas['A'],B=piezas['B'],C=c,D=d,E=piezas['E']).items(),colores):
        conjunto.add(pieza,name=nombre,color=cq.Color(color))
    lamina = rectangulo(10,10,0,.04).cut(cilindro(0,0,ESTENOPO/2,-1,1))
    conjunto.add(lamina.translate((0,RECORRIDO,0)),name="G-estenopo",color=cq.Color("#292b29"))
    conjunto.add(rectangulo(64,84,PAPEL_Z,PAPEL_Z+.24),name="H-papel",color=cq.Color("#ebe9df"))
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
