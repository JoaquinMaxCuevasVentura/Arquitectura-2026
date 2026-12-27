"""Variante P5-C de la P5. CadQuery 2.7, mm; mismo origen que unica.py."""

import json
from math import sqrt
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import sys

import cadquery as cq
import unica as u
from alternativas import caja, cil, cil_y, pomo_y, redondeada, poligono
from capas import TIRA

EJE = (35.0, 17.0)  # X, Z del husillo. A la derecha del cono; por delante del ojo.
REG = TIRA["registro_x"]
PASO = 0.7
BISAGRA = (-49.5, 63.0)  # Y, Z


def hex_y(x, z, caras, y0, y1):
    return cq.Workplane("XZ", origin=(x, y1, z)).polygon(6, caras * 2 / sqrt(3)).extrude(y1 - y0)


def nucleo():
    a = u.nucleo()
    # Blindajes ciegos añadidos a la cámara antes de abrir los canales hacia fuera.
    a = a.union(caja(15.6, 43, -11, 52, 0.0, 23)).union(caja(24, 43, 28, 49, 0.0, 14))
    a = a.cut(caja(26, 40, 30, 46, -1, 12)).cut(caja(17.5, 41, -7.3, 16.3, -4, 21.5))
    for x, y in ((-37, -47), (-37, 47), (43, -47), (43, 47)):
        a = a.cut(cil(x, y, 2.1, -0.1, 6.2))  # piloto nominal del inserto M3 corto, calibrar por marca
    a = a.cut(cil_y(*EJE, 2.35, -10, 53))
    # Registro a Z=55 y acceso real desde atrás.
    a = a.cut(caja(-20.4, 20.4, -30.4, 40.4, -0.1, 0.30))
    a = a.cut(caja(31, 48.1, 46.4, 49.2, 12.7, 21.3))  # acceso para el collar partido del husillo
    a = a.union(caja(-3, 3, 50.5, 54, 57, 61.3))
    anillo = caja(-37, 37, -46, 46, 57.3, 58.1).cut(caja(-34, 34, -43, 43, 57, 59))
    a = a.cut(anillo)
    marco = caja(-34.5, 34.5, -45, 45, 52, 55).cut(caja(-30, 30, -40, 40, 51, 56))
    a = a.union(marco).cut(caja(-32.35, 32.35, -42.35, 42.35, 55, 60))
    a = a.cut(cil(-29, 0, 6, 55, 60))  # media luna para la yema
    return a.cut(cil(0, 52.5, 1.0, 57.4, 63))


def frente():
    return (
        u.frente()
        .cut(caja(17.5, 41, -7.3, 16.3, -3.3, 0.1))
        .cut(caja(-20.4, 20.4, -30.4, 40.4, -3.35, 0.1))
    )


def carro(h):
    x, z = EJE
    c = u.corredera(h).cut(cq.Solid.makeCone(15.6, 2, 14.01, cq.Vector(0, h, -14), cq.Vector(0, 0, 1)))
    c = c.union(cil(0, h, 3.25, -0.3, -0.05).cut(cil(0, h, 2, -1, 1)))
    # Horquilla del Hall al lado del faldón; viaja con el estenopo.
    c = c.union(caja(15.8, 23.5, h - 2.5, h + 2.5, -6.3, -3.5))
    c = c.union(caja(20.25, 23.5, h - 2.5, h + 2.5, -13, -5.8))
    c = c.cut(caja(20.15, 21.6, h - 1.8, h + 1.8, -12.4, -9.5))
    for signo in (-1, 1):
        c = c.union(caja(19.65, 21.5, h + signo * 1.8 - 0.35, h + signo * 1.8 + 0.35, -15.2, -12.9))
        c = c.union(caja(20.25, 23, h + signo * 1.8 - 0.35, h + signo * 1.8 + 0.35, -14, -12))
    brazo = caja(19, 40.5, h - 7, h + 6, -2.95, 21)
    c = c.union(brazo).cut(cil_y(x, z, 2.35, h - 8, h + 7))
    # Tuerca insertada de costado: ventana y asiento hexagonal antirotación.
    asiento = hex_y(x, z, 7.6, h - 2.0, h + 2.0)
    c = c.cut(asiento).cut(caja(x, x + 7, h - 2, h + 2, z - 3.8, z + 3.8))
    return c


def frontal():
    # La ventana del sensor móvil cruza B; el propio carro opaco la cubre por atrás.
    b = frente().cut(caja(15.4, 23.85, -2.85, 12.85, -6, 0.1))
    for x, y in ((-37, -47), (-37, 47), (43, -47), (43, 47)):
        b = b.cut(cil(x, y, 1.7, -6, 1))
    for y0, y1 in ((-31, -30), (40, 41)):
        b = b.union(caja(9, 15, y0, y1, -3, -0.4))
    # Regla fija, en milímetros: marcas de 0, 5 y 10 que coinciden con la pestaña del carro.
    for h in range(11):
        b = b.cut(caja(23.9, 27.5 if h % 5 == 0 else 25.4, h - 0.18, h + 0.18, -5.1, -4.6))
    return b


def husillo():
    x, z = EJE
    # Envolvente del diámetro mayor M4; filetes comerciales omitidos.
    return (
        cil_y(x, z, 2, -10, 58)
        .union(pomo_y(x, z, 8, 53, 62, n=12))
        .union(cil_y(x, z, 3.3, 52.30, 53))
        .union(cil_y(x, z, 3.3, 46.8, 48.9))
    )


def tuerca(h):
    return hex_y(*EJE, 7, h - 1.6, h + 1.6).cut(cil_y(*EJE, 2, h - 2, h + 2))


def puerta(angulo):
    y, z = BISAGRA
    e = redondeada(-39, 44, -47, 50, 58, 61, 3)
    for x in range(-29, 35, 8):
        e = e.union(caja(x, x + 1.4, -39, 38, 60.9, 62))
    e = e.union(caja(-14, 14, y, -44, 59.5, 62.5)).union(u.cil_x(y, z, 3, -14, 14))
    e = e.cut(u.cil_x(y, z, 1.35, -15, 15))
    # Presor desmontable sobre el resalto, espuma y papel se ajustan en taller.
    e = e.union(caja(-30.6, 30.6, -40.6, 40.6, 56.4, 58.1))
    return e.rotate((0, y, z), (1, y, z), angulo)


def bisagra():
    y, z = BISAGRA
    orejas = []
    for x0, x1 in ((-28, -14.35), (14.35, 28)):
        ala = caja(x0, x1, y - 0.4, y + 2, 58, 63).union(u.cil_x(y, z, 3, x0, x1))
        orejas.append(ala.cut(u.cil_x(y, z, 1.35, x0 - 1, x1 + 1)))
    return orejas[0].union(orejas[1])


def tapa(h):
    cap = cil(0, h, 19.3, -17, -9.5).cut(cil(0, h, 16.85, -14.45, -9))
    cap = u.moleteado(cap, 0, h, 19.3, -17, -14.6, n=24)
    cap = cap.cut(caja(17.25, 20, h - 1.6, h + 1.6, -12.4, -9.5))
    # Lengüeta que orienta el imán por tacto entre dos mejillas del carro.
    return cap.union(caja(18, 20, h - 1.0, h + 1.0, -14.5, -12.5))


def componentes(imprenta=True):
    c = dict(
        celda1=u.cil_x(-75.4, 4.5, 9.3, -39, 26),
        celda2=u.cil_x(-75.4, 25, 9.3, -39, 26),
        alimentacion=caja(30, 46, -84, -68, -5, 34),
        pi=caja(-34, 31, -63.5, -58.5, -11, 19),
        ambiente=caja(34, 46, -64, -57, -9, 17),
        gnss=u.componentes()["gnss"],
        mlx=caja(27, 39, 32, 44, 0, 9),
    )
    if imprenta:
        c.update(
            cabezal=caja(-46.2, 46.2, -101, -85.5, -8, 25),
            controlador=caja(-33.6, 33.6, -102.8, -91.6, 30, 62),
            rollo=u.cil_x(-73, 50, 15, -40, 40),
        )
    return c


def base(imprenta):
    fondo = 67 if imprenta else 39
    piso = -106 if imprenta else -93
    b = redondeada(-49, 50, piso, -54, -13, fondo, 3)
    b = b.cut(caja(-47, 48, piso + 2, -56, -11.6, fondo + 1))  # mantenimiento desde atrás
    if imprenta:
        b = b.cut(caja(-41, 41, -94.4, -92.8, -14, -10))
    # Puentes que fijan la base a A sin invadir la cavidad de plata.
    for x in (-38, 42):
        b = b.union(caja(x - 2, x + 2, -54.1, -52, 14, 44))
    # La tuerca 1/4-20 UNC entra por la cara interior antes de montar el mecanismo.
    x, z = (-41.9, 40) if imprenta else (0, 15)
    b = b.union(caja(x - 7.5, x + 7.5, piso, piso + 7, z - 7, z + 7))
    b = b.cut(hex_y(x, z, 11.7, piso + 1.2, piso + 7.1))
    b = b.cut(cil_y(x, z, 3.5, piso - 1, piso + 7.1))
    return b


def fijas(imprenta=True):
    fondo = 67 if imprenta else 39
    piso = -106 if imprenta else -93
    soporte = poligono([(51, -70), (57, -70), (57, 19), (64, 40), (58, 42), (51, 20)], 12, 33)
    soporte = soporte.union(caja(50, 55, -70, -65, 12, 33))
    est, grapas = u.punta()
    xp = u.NUCLEO["x"][0] - 4.5
    grapas = grapas.union(caja(xp - 3, -42, -43.8, -39.7, 26.5, 33.5))
    grapas = grapas.cut(cil_y(xp, 30, 2.7, -40.3, 38))
    y, z = BISAGRA
    # El ojo y el cable del Hall salen por el lado seco. Pasamuros a sellar.
    return dict(
        nucleo=nucleo(),
        frente=frontal(),
        base=base(imprenta),
        brazo=soporte,
        registro_base=redondeada(-48, 49, piso + 1, -55, fondo, fondo + 2, 2),
        bisagra=bisagra(),
        pasador=u.cil_x(y, z, 1, -29, 29),
        husillo=husillo(),
        alcance=pomo_y(-22, 22, 9, 52, 61, n=16),
        pulsador=cil_y(2, 22, 3.5, 52, 55),
        pivote_cierre=cil(0, 52.5, 1, 57.5, 64),
        ojo=u.ojo_termico(),
        punta=est,
        grapas=grapas,
    )


def moviles(h, angulo=0, cerrada=False):
    if not 0 <= h <= 10:
        raise ValueError("shift fuera de los topes")
    lam = cil(0, h, 3, -0.05, 0).cut(cil(0, h, 0.165, -1, 1))
    partes = dict(
        carro=carro(h),
        lamina=lam,
        tuerca=tuerca(h),
        puerta=puerta(angulo),
        hall=caja(20.4, 21.4, h - 1.5, h + 1.5, -12.1, -9.8),
    )
    pest = caja(-3, 3, 45, 54, 61.3, 63.5).cut(cil(0, 52.5, 1.35, 60, 65))
    partes["pestillo"] = pest.rotate((0, 52.5, 0), (0, 52.5, 1), 180 if angulo else 0)
    if cerrada:
        partes.update(tapa=tapa(h), iman=caja(17.4, 19.1, h - 1.4, h + 1.4, -12.2, -10))
    return partes


def mesa_lucida():
    # Y=Z refleja el plano vertical Z=0 en la placa horizontal Y=0.
    base_m = caja(-54, 54, -5, 0, -12, 119)
    # Portacopia desmontable; las espigas atraviesan las alas fuera de la hoja.
    base_m = base_m.cut(caja(-40.4, 40.4, -2, 1, 8.6, 101.4))
    portacopia = caja(-40, 40, -2, 0, 9, 101)
    portacopia = portacopia.cut(caja(-30.35, 30.35, -0.35, 1, 14.65, 95.35))
    for x in (-REG, REG):
        portacopia = portacopia.cut(cil_y(x, 55, 1.75, -3, 1))
    portacopia = portacopia.cut(caja(-40, -36, -3, 1, 9, 13))
    soporte = caja(-54, 54, 0, 112, -9, -7)
    for x in (-52, 50):
        soporte = soporte.union(poligono([(x, 0), (x + 2, 0), (x + 2, 112), (x, 112)], -7, 0))
    espejo = caja(-48, 48, 0, 1.5, 0, 146).rotate((0, 0, 0), (1, 0, 0), -45).translate((0, 4, 4))
    # Cantos laterales paralelos al vidrio, atornillados a los laterales de la cuna.
    for x in (-50, 48):
        ala = (
            cq.Workplane("YZ", origin=(x, 0, 0))
            .polyline([(0, 0), (0, 5), (109, 114), (109, 109)])
            .close()
            .extrude(2)
        )
        soporte = soporte.union(ala)
    pernos = u.cil_y(-REG, 55, 1.4, -2, 3).union(u.cil_y(REG, 55, 1.4, -2, 3))
    return dict(
        cuna=base_m,
        portacopia=portacopia,
        soporte_mesa=soporte,
        vidrio=espejo,
        pernos=pernos,
        pantalla=caja(-37, 37, 4, 108, -7, 0),
    )


def exportar(destino):
    destino = Path(destino)
    destino.mkdir(parents=True, exist_ok=True)
    f = fijas()
    c = componentes()
    vistas = [
        ("P5-C", dict(f, **moviles(0, cerrada=True)), (0.38, -0.85, 0.42)),
        ("P5-C-puerta", dict(f, **moviles(10, 90)), (-0.54, 0.76, 0.48)),
        ("P5-C-calco", dict(fijas(False), **moviles(5, cerrada=False)), (0.38, -0.85, 0.42)),
        ("P5-C-lucida", mesa_lucida(), (0.54, 0.75, 0.54)),
    ]
    materiales = {
        "frente": "blanco",
        "base": "gris",
        "brazo": "gris",
        "registro_base": "gris",
        "husillo": "aluminio",
        "tuerca": "laton",
        "alcance": "aluminio",
        "punta": "aluminio",
        "lamina": "laton",
        "vidrio": "vidrio",
        "pantalla": "violeta",
        "pernos": "aluminio",
        "soporte_mesa": "aluminio",
    }
    indice = []
    for nombre, partes, direccion in vistas:
        lista = []
        for n, p in partes.items():
            archivo = f"{nombre}_{n}.stl"
            cq.exporters.export(p, str(destino / archivo), tolerance=0.08, angularTolerance=0.17)
            lista.append(dict(archivo=archivo, material=materiales.get(n, "negro")))
        indice.append(dict(letra=nombre, piezas=lista, direccion=direccion))
    for nombre, conjunto in [
        ("P5-C", dict(f, **moviles(0, cerrada=True), **c)),
        ("P5-C-calco", dict(fijas(False), **moviles(0, cerrada=True), **componentes(False))),
        ("Mesa-lucida", mesa_lucida()),
    ]:
        ens = cq.Assembly(name=nombre)
        for n, p in conjunto.items():
            ens.add(p, name=n)
        ens.export(str(destino / f"{nombre}.step"))
    with ZipFile(destino / "P5-C-STEP.zip", "w", compression=ZIP_DEFLATED) as archivo:
        for nombre in ("P5-C", "P5-C-calco", "Mesa-lucida"):
            archivo.write(destino / f"{nombre}.step", f"{nombre}.step")
    (destino / "indice.json").write_text(json.dumps(indice, indent=1))


if __name__ == "__main__":
    exportar(sys.argv[1])
