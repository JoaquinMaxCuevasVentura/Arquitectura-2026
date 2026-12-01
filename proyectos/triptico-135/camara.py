"""Tríptico 135 · T1. B-Rep nominal en mm. X horizontal, Y arriba, +Z hacia la película.

T1 corrige la T0 (ver revision_T0.md): engranajes en vez de ruedas de fricción, presores con
resortes, guías laterales, retén por vuelta, respaldo con bisagra y dos pomos, rebobinado dentro
de la cámara con desembrague del medidor, más margen para el largo real del cartucho y cuerpo
partido en tres piezas imprimibles.
"""

from math import atan, atan2, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
import argparse
import json
from zipfile import ZipFile, ZIP_DEFLATED

import cadquery as cq

REVISION = "T1"
F = 72.0
D = 0.37
ANCHO = 133.0
ALTO = 34.0
CENTROS = (-36.0, 0.0, 36.0)
PASO = 4.75
DIENTES = 30
AVANCE = PASO * DIENTES
RADIO_PASO = AVANCE / (2 * pi)
MEDIDOR = (85.0, F - RADIO_PASO)  # X, Z. Tangente a Z = F.
MODULO = 1.6
DIENTES_TRANSMISION = (39, 10)      # rueda del medidor y piñón del receptor
CORRIMIENTO = (-0.4, 0.4)            # suma cero: misma distancia entre ejes, sin socavado en 10 dientes
RADIOS_TRANSMISION = tuple(n * MODULO / 2 for n in DIENTES_TRANSMISION)  # 31,2 y 8: primitivos
ENTRE_EJES = sum(RADIOS_TRANSMISION)
RECEPTOR = (MEDIDOR[0] + sqrt(ENTRE_EJES**2 - (MEDIDOR[1] - 29) ** 2), 29.0)
TORNILLOS_CAPOTA = ((MEDIDOR[0] - 35, MEDIDOR[1]), (RECEPTOR[0] + 11.5, RECEPTOR[1]))
CARTUCHO_LARGO = 54.0   # reserva con el extremo del carrete; A MEDIR (la T0 suponía 50)
H = 66.5                # medio alto del cuerpo (T0: 64), para que quepa un cartucho de 54 mm
CARRERA_DESEMBRAGUE = 4.0
COSTURAS = (-72.0, 77.0)  # el cuerpo se imprime en tres piezas
REBOBINADO = {1: (-87.0, 56.0), 2: (-115.0, 56.0)}
EJE_A = (-87.0, 56.0)   # baja a la tira de abajo: engranaje 1:1 hasta un eje paralelo que sube
EJE_B = (EJE_A[0] + 17 * sin(radians(40)), EJE_A[1] - 17 * cos(radians(40)))  # 17 dientes, módulo 1
PERFIL = [
    (-133, 76),
    (-133, 48),
    (-124, 38),
    (-84, 29),
    (-45, -3),
    (43, -3),
    (77, 10),
    (122, 10),
    (136, 23),
    (136, 76),
]
# Extender el corte hasta fuera del respaldo abre la caja. Espesores nominales 2,5 a 3 mm.
HUECO = [
    (-130.4, 78),
    (-130.4, 49),
    (-122.7, 40.4),
    (-82.8, 31.4),
    (-44, -0.4),
    (42.5, -0.4),
    (76.6, 12.6),
    (121, 12.6),
    (133.4, 24.2),
    (133.4, 78),
]


def caja(x0, x1, y0, y1, z0, z1):
    return (
        cq.Workplane()
        .box(x1 - x0, y1 - y0, z1 - z0)
        .translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    )


def cilindro(r, origen, eje, longitud):
    return cq.Workplane().newObject(
        [cq.Solid.makeCylinder(r, longitud, cq.Vector(*origen), cq.Vector(*eje))]
    )


def eje_y(x, z, r, y0, y1):
    return cilindro(r, (x, y0, z), (0, 1, 0), y1 - y0)


def eje_z(x, y, r, z0, z1):
    return cilindro(r, (x, y, z0), (0, 0, 1), z1 - z0)


def perfil_xz(puntos, y0, y1):
    return cq.Workplane("XZ", origin=(0, y1, 0)).polyline(puntos).close().extrude(y1 - y0)


def tronco(z0, ancho0, alto0, y0, z1, ancho1, alto1, y1):
    contornos = [
        cq.Workplane("XY", origin=(0, y, z)).rect(a, h).val()
        for z, a, h, y in [(z0, ancho0, alto0, y0), (z1, ancho1, alto1, y1)]
    ]
    return cq.Workplane().newObject([cq.Solid.makeLoft(contornos, True)])


def cuerpo():
    s = perfil_xz(PERFIL, -H, H).cut(perfil_xz(HUECO, -(H - 2.6), H - 2.6))
    # Cámara negra continua. La conicidad mantiene los tres depósitos fuera del haz.
    exterior = tronco(-0.6, 17, 17, 0, 70, 138, 111, 0)
    interior = tronco(-1, 8, 8, 0, 70.3, 134.5, 108.8, 0)
    marco = caja(-69, 69, -55.5, 55.5, 69.9, F)
    for y in CENTROS:
        k = 69.8 / F
        marco = marco.cut(tronco(69.8, ANCHO * k, ALTO * k, y * k, F + 0.01, ANCHO, ALTO, y))
    for numero, y in enumerate(CENTROS, 1):
        for j in range(numero):
            xx = -62 + j * 3
            marco = marco.cut(
                caja(xx, xx + 1.6, y - ALTO / 2 - 0.32, y - ALTO / 2 + 0.25, 69.8, F + 0.01)
            )
    s = s.union(exterior.cut(interior)).union(marco)
    for y in CENTROS:
        x = -115 if y == 0 else -87
        for banda in (y - 13, y + 13):
            cuna = eje_y(x, 56, 14.7, banda - 2, banda + 2).cut(
                eje_y(x, 56, 12.95, banda - 3, banda + 3)
            )
            cuna = cuna.intersect(caja(x - 15, x + 15, banda - 3, banda + 3, 40, 56))
            piso = 29 + (abs(x) - 84) * 9 / 40
            s = s.union(cuna).union(caja(x - 2, x + 2, banda - 2, banda + 2, piso + 0.5, 43.5))
        for signo in (-1, 1):
            banda = y + (CARTUCHO_LARGO / 2 - 4.25) * signo
            tope = eje_y(x, 56, 14.7, banda - 0.65, banda + 0.65).cut(
                eje_y(x, 56, 6.15, banda - 1, banda + 1)
            )
            tope = tope.intersect(caja(x - 15, x + 15, banda - 1, banda + 1, 40, 56))
            s = s.union(tope).union(caja(x - 2, x + 2, banda - 0.65, banda + 0.65, piso + 0.5, 43.5))
    for x, y in [(-35, -14), (34, 14)]:
        s = s.union(eje_z(x, y, 4.0, -2, 4)).cut(eje_z(x, y, 1.3, -3.1, 3.3))
    for x, z in TORNILLOS_CAPOTA:
        s = s.union(eje_y(x, z, 3.8, H - 6, H - 1)).cut(eje_y(x, z, 2.1, H - 5.5, H + 0.1))
    for x, z in (MEDIDOR, RECEPTOR):
        s = s.cut(eje_y(x, z, 2.85, H - 4, H + 1))
        s = s.union(eje_y(x, z, 5, -(H - 2), -(H - 6))).cut(eje_y(x, z, 2.85, -(H + 0.9), -(H - 6.1)))
    for x, z in (*REBOBINADO.values(), EJE_B):        # pasos de los tres mandos de rebobinado
        s = s.cut(eje_y(x, z, 2.0, H - 3, H + 1))
    s = s.union(eje_z(0, 0, 11, -3, 1.7)).cut(eje_z(0, 0, 4.95, -4, 1.8))
    s = s.cut(eje_z(0, 0, 7.6, -3.1, 0.35)).cut(eje_z(0, 0, 9.95, -3.1, -2.1))
    # Tuerca de trípode accesible desde el depósito, fuera de la cámara óptica.
    x, z = 0.0, 39.0
    pie = caja(x - 8, x + 8, -H, -H + 9, z - 8, z + 8)
    tuerca = cq.Workplane("XZ", origin=(x, -H + 9.1, z)).polygon(6, 11.7 * 2 / sqrt(3)).extrude(6.7)
    s = s.union(pie).cut(tuerca).cut(eje_y(x, z, 3.6, -H - 1, -H + 10))
    # Cuatro pilotos para los insertos del respaldo, en orejas de esquina.
    for x in (-126, 129):
        for y in (-(H - 7), H - 7):
            s = s.union(
                caja(x - 4.4, x + 4.4, y - 5, y + 5, 66.5, 76).union(
                    caja(
                        x - 4.4, x + 4.4, min(y, -(H - 2.5)) if y < 0 else y, y if y < 0 else H - 2.5, 66.5, 76
                    )
                )
            )
            s = s.cut(eje_z(x, y, 2.1, 69.8, 76.1))
    canal = caja(-132.4, 135.4, -(H - 0.6), H - 0.6, 75.3, 76.3).cut(
        caja(-131.2, 134.2, -(H - 1.8), H - 1.8, 75, 76.5))
    s = s.cut(canal)
    # Guías laterales en la entrada y la salida de la ventanilla: llevan cada tira en su carril.
    for lado in (-1, 1):
        for yg in (-54.0, -18.0, 18.0, 54.0):
            s = s.union(caja(lado * 66.8 if lado > 0 else -68.8, 68.8 if lado > 0 else -66.8,
                             yg - 0.4, yg + 0.4, F - 0.01, F + 0.5))
    # Bisagra del respaldo: dos nudillos del cuerpo bajo el borde trasero.
    for x0, x1 in ((-125.0, -80.0), (80.0, 125.0)):
        s = s.union(caja(x0, x1, -H - 2.2, -H, 74.6, 76)).union(cilindro(2.0, (x0, -H - 2.2, 77.5), (1, 0, 0), x1 - x0))
        s = s.cut(cilindro(1.05, (x0 - 1, -H - 2.2, 77.5), (1, 0, 0), x1 - x0 + 2))
    # Espigas de unión entre las tres piezas impresas.
    for xs in COSTURAS:
        for y in (H - 1.3, -(H - 1.3)):
            for z in (50.0, 70.0):
                s = s.cut(cilindro(1.05, (xs - 5.5, y, z), (1, 0, 0), 11))
    return s


def cuerpo_partes():
    """El cuerpo, partido en las dos costuras para entrar en una cama de 250 mm."""
    s = cuerpo()
    x0, x1 = COSTURAS
    return {
        "cuerpo_izquierdo": s.intersect(caja(-140, x0, -80, 80, -10, 90)),
        "cuerpo_central": s.intersect(caja(x0, x1, -80, 80, -10, 90)),
        "cuerpo_derecho": s.intersect(caja(x1, 140, -80, 80, -10, 90)),
    }


def espigas():
    return [cilindro(1.0, (xs - 5, y, z), (1, 0, 0), 10)
            for xs in COSTURAS for y in (H - 1.3, -(H - 1.3)) for z in (50.0, 70.0)]


def respaldo():
    p = caja(-133, 136, -H, H, 76, 79).edges("|Z").fillet(1.8)
    # Lengüeta perimetral. Camisa con 0,4 mm por lado y pasos para las cuatro orejas.
    lab = caja(-130, 133, -(H - 3), H - 3, 73.3, 76).cut(caja(-128, 131, -(H - 5), H - 5, 73, 76.1))
    for x in (-126, 129):
        for y in (-(H - 7), H - 7):
            lab = lab.cut(caja(x - 4.9, x + 4.9, y - 5.5, y + 5.5, 73, 76.1))
        p = p.cut(eje_z(x, H - 7, 1.8, 75.5, 80))       # sólo arriba: abajo está la bisagra
    # Nudillo del respaldo, entre los dos del cuerpo.
    p = p.union(caja(-76, 76, -H - 2.2, -H + 0.01, 76.6, 79)).union(cilindro(2.0, (-76, -H - 2.2, 77.5), (1, 0, 0), 152))
    p = p.cut(cilindro(1.05, (-77, -H - 2.2, 77.5), (1, 0, 0), 154))
    return p.union(lab)


def bisagra_pasador():
    return cilindro(1.0, (-125, -H - 2.2, 77.5), (1, 0, 0), 250)


def pomo_respaldo(x):
    """Tornillo moleteado M3 que se aprieta a mano: dos, arriba, en vez de cuatro fijaciones."""
    p = eje_z(x, H - 7, 5.5, 79, 84)
    for i in range(14):
        a = radians(i * 360 / 14)
        p = p.cut(eje_z(x + 5.5 * cos(a), H - 7 + 5.5 * sin(a), 0.7, 78.9, 84.1))
    return p.union(eje_z(x, H - 7, 1.4, 70.5, 79))


def frente():
    # Una sola placa alargada hace de guía y oculta el recorrido de la hoja.
    forma = [(-42, -42), (25, -42), (42, -27), (42, 37), (36, 42), (-42, 42)]
    p = cq.Workplane("XY", origin=(0, 0, -7.5)).polyline(forma).close().extrude(1.6)
    p = p.cut(eje_z(0, 0, 10, -8, -5))
    # Ventana de mando y separadores. Los extremos son topes de la propia hoja.
    p = p.cut(caja(-42, -15, -4.2, 4.2, -8, -5.7))
    for y0, y1 in [(-18, -9.4), (9.4, 18)]:
        p = p.union(caja(-41, 41, y0, y1, -5.9, -3))
    for x0, x1 in [(-41, -39), (26, 28)]:
        p = p.union(caja(x0, x1, -9.4, 9.4, -5.9, -3))
    for x, y in [(-35, -14), (34, 14)]:
        p = p.cut(eje_z(x, y, 1.7, -8, -2.9))
    for y in CENTROS:
        p = p.cut(caja(-33, -24, y - 0.40, y + 0.40, -7.6, -7.05))
    p = p.cut(eje_z(-7, -6.7, 1.65, -7.0, -5.8))
    return p


CARRERA = 17.0


def obturador(desplazamiento=0):
    if not 0 <= desplazamiento <= CARRERA:
        raise ValueError("Carrera de la hoja entre 0 y 17 mm")
    hoja = caja(-39, 9, -9, 9, -5.5, -3.4).cut(eje_z(-17, 0, 7.4, -6, -3))
    for x in (-7, -7 - CARRERA):
        hoja = hoja.cut(eje_z(x, -6.7, 1.15, -5.6, -4.6))
    pestana = caja(-38, -34, -3.7, 3.7, -11.5, -5.5)
    return hoja.union(pestana).translate((desplazamiento, 0, 0))


def portalamina():
    p = eje_z(0, 0, 7.25, -3, 0.05).union(eje_z(0, 0, 9.6, -3, -2.1))
    return p.cut(eje_z(0, 0, 4.8, -3.1, 0.1)).cut(eje_z(0, 0, 6.75, -0.05, 0.1))


def lamina():
    return eje_z(0, 0, 6.5, -0.05, 0).cut(eje_z(0, 0, D / 2, -0.1, 0.1))


def cartucho(y):
    # Reserva de un 135 completo, incluidas las puntas del eje. La boca mira hacia +X.
    x = -115 if y == 0 else -87
    cuerpo_c = CARTUCHO_LARGO / 2 - 5
    s = eje_y(x, 56, 12.5, y - cuerpo_c, y + cuerpo_c)
    s = s.union(eje_y(x, 56, 5.5, y - CARTUCHO_LARGO / 2, y + CARTUCHO_LARGO / 2))
    return s.union(caja(x, x + 12.7, y - 17.7, y + 17.7, 66.5, 70.8))


def eje_medidor(desembragado=False):
    """Eje del medidor con un perno por corona. Tirando del mando sube 4 mm: los pernos pasan a la
    ranura de rueda libre de cada corona y el piñón sale del engrane. Así se rebobina."""
    x, z = MEDIDOR
    p = eje_y(x, z, 2.45, -(H - 1.35), H + 15.7)
    for y in CENTROS:
        p = p.union(cilindro(0.6, (x - 3.2, y - 2, z), (1, 0, 0), 6.4))
    return p.translate((0, CARRERA_DESEMBRAGUE if desembragado else 0, 0))


def corona(y, giro=0.0):
    """Corona dentada de una tira: dos hombros, treinta dientes en un borde, chavetero y ranura libre."""
    x, z = MEDIDOR
    p = eje_y(x, z, 4.6, y - 16.5, y + 16.5)
    for offset in (-14.95, 14.95):
        p = p.union(eje_y(x, z, RADIO_PASO - 0.15, y + offset - 1.55, y + offset + 1.55))
    banda = y + 14.95
    diente = caja(
        x - 0.7, x + 0.7, banda - 1.05, banda + 1.05, z + RADIO_PASO - 0.4, z + RADIO_PASO + 0.62
    )
    for i in range(DIENTES):
        p = p.union(diente.rotate((x, 0, z), (x, 1, z), i * 360 / DIENTES))
    p = p.cut(eje_y(x, z, 2.6, y - 17, y + 17))
    p = p.cut(caja(x - 3.4, x + 3.4, y - 4, y + 3.2, z - 0.75, z + 0.75))      # chavetero del perno
    p = p.cut(eje_y(x, z, 3.4, y + 1.2, y + 3.2))                              # ranura de rueda libre
    return p.rotate((x, 0, z), (x, 1, z), giro)


def carrete(y):
    x, z = RECEPTOR
    nuc = eje_y(x, z, 6.2, y - 17.65, y + 17.65)
    for base in (y - 17.8, y + 17.65):
        nuc = nuc.union(eje_y(x, z, 12.5, base, base + 0.15))
    ranura = caja(x + 5.0, x + 5.65, y - 17.58, y + 17.58, z - 1.6, z + 5.6)
    return nuc.cut(eje_y(x, z, 4.35, y - 19, y + 19)).cut(ranura)


def perfil_d(x, z, radio, plano, y0, y1):
    return eje_y(x, z, radio, y0, y1).cut(
        caja(x + plano, x + radio + 1, y0 - 1, y1 + 1, z - radio - 1, z + radio + 1)
    )


def eje_de_arrastre():
    x, z = RECEPTOR
    return perfil_d(x, z, 2.45, 1.8, -(H - 1.35), H + 3.5)


def cubo_receptor(y):
    x, z = RECEPTOR
    cubo = eje_y(x, z, 4.0, y - 15, y + 15)
    ranura = eje_y(x, z, 4.1, y - 1.15, y + 1.15).cut(eje_y(x, z, 3.15, y - 2, y + 2))
    return cubo.cut(ranura).cut(perfil_d(x, z, 2.72, 2.05, y - 16, y + 16))


def embrague(y):
    # Envolvente comprimida de una junta tórica; el par se calibra con película de descarte.
    x, z = RECEPTOR
    return eje_y(x, z, 4.35, y - 0.95, y + 0.95).cut(eje_y(x, z, 3.15, y - 2, y + 2))


def tira_plana(y):
    # Sólo el tramo registrable. Las perforaciones simplificadas permiten ver la escala.
    im = caja(-73, 80, y - 17.5, y + 17.5, F, F + 0.14)
    pt = [(MEDIDOR[0] - j * PASO, y + dy) for j in range(1, 35) for dy in (-14.95, 14.95)]
    huecos = cq.Workplane("XY", origin=(0, 0, F - 0.05)).pushPoints(pt).rect(1.98, 2.8).extrude(0.25)
    return im.cut(huecos)


def engranaje(x, z, dientes, corrimiento, y0, y1, fase=0.0, modulo=MODULO):
    """Engranaje recto de módulo MODULO con dientes trapeciales (el perfil de evolvente se genera
    para fabricar; aquí cuentan los radios y el paso)."""
    rp = dientes * modulo / 2
    ra, rf = rp + modulo * (1 + corrimiento), rp - modulo * (1.25 - corrimiento)
    paso = 2 * pi / dientes
    pts = []
    for i in range(dientes):
        a = fase + i * paso
        for k, r_ in ((-0.30, rf), (-0.11, ra), (0.11, ra), (0.30, rf)):
            pts.append((x + r_ * cos(a + k * paso), z + r_ * sin(a + k * paso)))
    return perfil_xz(pts, y0, y1)


def radio_punta(i):
    return RADIOS_TRANSMISION[i] + MODULO * (1 + CORRIMIENTO[i])


def transmision(i, desembragado=False):
    (x, z), (u, v) = MEDIDOR, RECEPTOR
    linea = atan2(v - z, u - x)
    if i == 0:
        g = engranaje(x, z, DIENTES_TRANSMISION[0], CORRIMIENTO[0], H + 0.5, H + 3.5,
                      linea + pi / DIENTES_TRANSMISION[0])
        g = g.cut(eje_y(x, z, 2.45, H, H + 4))
        return g.translate((0, CARRERA_DESEMBRAGUE if desembragado else 0, 0))
    g = engranaje(u, v, DIENTES_TRANSMISION[1], CORRIMIENTO[1], H + 0.5, H + 3.5, linea + pi)
    return g.cut(perfil_d(u, v, 2.72, 2.05, H, H + 4))


RETEN = 9.0   # radio del retén de bola bajo el mando


def capota():
    (x, z), (u, v) = MEDIDOR, RECEPTOR
    cuerpo = eje_y(x, z, radio_punta(0) + 2.4, H, H + 11).union(eje_y(u, v, radio_punta(1) + 2.4, H, H + 6.8))
    for tx, tz in TORNILLOS_CAPOTA:
        cuerpo = cuerpo.union(eje_y(tx, tz, 3.8, H, H + 6.8))
    cuerpo = cuerpo.cut(eje_y(x, z, radio_punta(0) + 0.6, H - 0.1, H + 8.0))
    cuerpo = cuerpo.cut(eje_y(u, v, radio_punta(1) + 0.6, H - 0.1, H + 4.4))
    for tx, tz in TORNILLOS_CAPOTA:
        cuerpo = cuerpo.cut(eje_y(tx, tz, 1.7, H - 1, H + 8))
    cuerpo = cuerpo.cut(eje_y(x, z, 2.9, H + 7.9, H + 11.1))
    return cuerpo.cut(eje_y(x + RETEN, z, 1.65, H + 8.5, H + 11.1))      # alojamiento del retén


def reten():
    """Bola de 3 mm y resorte: el mando cae en una muesca una vez por vuelta (142,5 mm)."""
    x, z = MEDIDOR
    bola = cq.Workplane().newObject([cq.Solid.makeSphere(1.5, cq.Vector(x + RETEN, H + 10.6, z))])
    return bola, eje_y(x + RETEN, z, 1.1, H + 8.5, H + 9.1)


def mando(x, z, radio, y0, alto=5.0):
    p = eje_y(x, z, radio, y0, y0 + alto)
    for i in range(12):
        a = radians(i * 30)
        p = p.cut(eje_y(x + radio * cos(a), z + radio * sin(a), 0.8, y0 - 0.2, y0 + alto + 0.2))
    return p


def mando_avance(desembragado=False):
    x, z = MEDIDOR
    y0 = H + 11.2
    perilla = mando(x, z, 12, y0).cut(eje_y(x, z, 2.45, y0 - 1, y0 + 4.6))
    perilla = perilla.cut(cq.Workplane().newObject([cq.Solid.makeSphere(1.55, cq.Vector(x + RETEN, H + 10.6, z))]))
    marca = caja(x - 0.7, x + 0.7, y0 + 4.5, y0 + 5, z + 3, z + 11)
    d = (0, CARRERA_DESEMBRAGUE if desembragado else 0, 0)
    return perilla.cut(marca).translate(d), marca.translate(d)


def rebobinado():
    """Tres mandos a la izquierda, uno por cartucho. El de la tira de abajo baja por un eje paralelo
    y un par de engranajes 1:1 (módulo 1, 17 dientes) entre los dos cartuchos de esa columna."""
    p = {}
    for i, (x, z) in REBOBINADO.items():
        y_horquilla = CENTROS[2 if i == 1 else 1] + CARTUCHO_LARGO / 2
        eje = eje_y(x, z, 1.6, y_horquilla, H + 0.4).union(caja(x - 0.4, x + 0.4, y_horquilla, y_horquilla + 0.8, z - 2.2, z + 2.2))
        p[f"eje_rebobinado_{i}"] = eje
        p[f"mando_rebobinado_{i}"] = mando(x, z, 6.5, H + 0.4, 6)
        p[f"fieltro_{i}"] = eje_y(x, z, 1.95, H - 2.6, H).cut(eje_y(x, z, 1.65, H - 3, H + 1))
    xa, za = EJE_A
    y_h = CENTROS[0] + CARTUCHO_LARGO / 2
    p["eje_rebobinado_3a"] = eje_y(xa, za, 1.6, y_h, -3.5).union(caja(xa - 0.4, xa + 0.4, y_h, y_h + 0.8, za - 2.2, za + 2.2))
    p["engranaje_rebobinado_a"] = engranaje(xa, za, 17, 0.0, -7.5, -4.5, atan2(EJE_B[1] - za, EJE_B[0] - xa),
                                            modulo=1.0).cut(eje_y(xa, za, 1.6, -8, -4))
    xb, zb = EJE_B
    fase = atan2(za - zb, xa - xb) + pi / 17
    p["engranaje_rebobinado_b"] = engranaje(xb, zb, 17, 0.0, -7.5, -4.5, fase, modulo=1.0).cut(eje_y(xb, zb, 1.6, -8, -4))
    p["eje_rebobinado_3b"] = eje_y(xb, zb, 1.6, -8, H + 0.4)
    p["mando_rebobinado_3"] = mando(xb, zb, 6.5, H + 0.4, 6)
    p["fieltro_3"] = eje_y(xb, zb, 1.95, H - 2.6, H).cut(eje_y(xb, zb, 1.65, H - 3, H + 1))
    return p


def resorte(y, lado):
    """Fleje curvo de acero de 0,3 mm entre el presor y el respaldo: el presor flota y aprieta la base."""
    xx = lado * 48
    R = (14 ** 2 + 3.14 ** 2) / (2 * 3.14)
    zc = F + 0.85 + R
    pts = [(xx + (R + 0.0) * sin(a), zc - (R + 0.0) * cos(a)) for a in [radians(-24 + k * 48 / 20) for k in range(21)]]
    pts += [(xx + (R - 0.3) * sin(a), zc - (R - 0.3) * cos(a)) for a in [radians(24 - k * 48 / 20) for k in range(21)]]
    return perfil_xz(pts, y - 6, y + 6)


def piezas(abierta=False, obturador_mm=0, desembragado=False):
    p = {nombre: (solido, "gris") for nombre, solido in cuerpo_partes().items()}
    p.update({
        "frente": (frente(), "blanco"),
        "hoja": (obturador(obturador_mm), "laton"),
        "estenopo": (lamina(), "aluminio"),
        "portalamina": (portalamina(), "negro"),
        "iman_obturador": (eje_z(-7, -6.7, 1.5, -6.95, -5.95), "gris"),
        "testigo_cerrado": (eje_z(-7 + obturador_mm, -6.7, 1, -5.46, -4.66), "aluminio"),
        "testigo_abierto": (eje_z(-7 - CARRERA + obturador_mm, -6.7, 1, -5.46, -4.66), "aluminio"),
        "eje_medidor": (eje_medidor(desembragado), "aluminio"),
        "eje_receptor": (eje_de_arrastre(), "aluminio"),
        "piñon_receptor": (transmision(1), "negro"),
        "rueda_motriz": (transmision(0, desembragado), "gris"),
        "capota": (capota(), "gris"),
    })
    for i, e in enumerate(espigas(), 1):
        p[f"espiga_{i}"] = e, "aluminio"
    bola, muelle = reten()
    perilla, marca = mando_avance(desembragado)
    p.update({"reten_bola": (bola, "aluminio"), "reten_resorte": (muelle, "aluminio"),
              "mando": (perilla, "negro"), "indice": (marca, "laton")})
    for nombre, solido in rebobinado().items():
        p[nombre] = solido, ("negro" if nombre.startswith(("mando", "fieltro")) else "aluminio")
    for i, y in enumerate(CENTROS, 1):
        p[f"corona_{i}"] = corona(y), "negro"
        p[f"cartucho_{i}"] = cartucho(y), "aluminio"
        p[f"bobina_{i}"] = carrete(y), "gris"
        p[f"cubo_{i}"] = cubo_receptor(y), "gris"
        p[f"embrague_{i}"] = embrague(y), "negro"
        p[f"pelicula_{i}"] = tira_plana(y), "cera"
    if not abierta:
        p["respaldo"] = respaldo(), "gris"
        p["pasador_bisagra"] = bisagra_pasador(), "aluminio"
        for x in (-126, 129):
            p[f"pomo_respaldo_{x}"] = pomo_respaldo(x), "negro"
        for i, y in enumerate(CENTROS, 1):
            p[f"presor_{i}"] = caja(-67, 67, y - 17.25, y + 17.25, F + 0.14, F + 0.84), "aluminio"
            for lado in (-1, 1):
                p[f"resorte_{i}_{lado}"] = resorte(y, lado), "aluminio"
    return p


def optica():
    esquina = hypot(ANCHO / 2, max(CENTROS) + ALTO / 2)
    return dict(
        campo_mm=[ANCHO, 2 * max(CENTROS) + ALTO],
        distancia_mm=F,
        diametro_mm=D,
        numero_f=F / D,
        horizontal_grados=2 * degrees(atan(ANCHO / (2 * F))),
        vertical_grados=2 * degrees(atan((max(CENTROS) + ALTO / 2) / F)),
        iluminacion_esquina=cos(atan(esquina / F)) ** 4,
        diametro_calculado_mm=1.844 * sqrt(0.00055 * F),
        avance_mm=AVANCE,
        calle_entre_tomas_mm=AVANCE - ANCHO,
    )


def exportar(destino):
    destino.mkdir(parents=True, exist_ok=True)
    completo = piezas()
    ens = cq.Assembly(name=f"Triptico-135-{REVISION}")
    for nombre, (s, _) in completo.items():
        ens.add(s, name=nombre)
    step = destino / f"Triptico-135-{REVISION}.step"
    ens.export(str(step))
    with ZipFile(destino / "Triptico-135-STEP.zip", "w", ZIP_DEFLATED) as zip_:
        zip_.write(step, step.name)
    vistas = []
    destapada = piezas(abierta=True, obturador_mm=CARRERA)
    for nombre, partes, dir_ in [
        ("camara", {**completo, **destapada}, (-0.49, -0.85, 0.43)),
        ("transporte", destapada, (-0.22, 0.98, 0.26)),
        ("atras", completo, (0.42, 0.62, 0.66)),
    ]:
        lista = []
        for n, (s, m) in partes.items():
            archivo = f"{nombre}_{n}.stl"
            cq.exporters.export(s, str(destino / archivo), tolerance=0.075, angularTolerance=0.15)
            lista.append(dict(archivo=archivo, material=m))
        vistas.append(dict(letra=nombre, piezas=lista, direccion=dir_))
    (destino / "indice.json").write_text(json.dumps(vistas, indent=1))


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("destino", type=Path)
    exportar(cli.parse_args().destino)
