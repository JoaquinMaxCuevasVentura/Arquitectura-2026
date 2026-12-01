"""Tríptico 135 · T0. B-Rep nominal en mm. X horizontal, Y arriba, +Z hacia la película."""

from math import atan, cos, degrees, hypot, pi, radians, sin, sqrt
from pathlib import Path
import argparse
import json
from zipfile import ZipFile, ZIP_DEFLATED

import cadquery as cq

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
RADIOS_TRANSMISION = (31.2, 8.0)  # radios efectivos bajo presión, contra-rotación
ENTRE_EJES = sum(RADIOS_TRANSMISION)
RECEPTOR = (MEDIDOR[0] + sqrt(ENTRE_EJES**2 - (MEDIDOR[1] - 29) ** 2), 29.0)
TORNILLOS_CAPOTA = ((MEDIDOR[0] - 35, MEDIDOR[1]), (RECEPTOR[0] + 11.5, RECEPTOR[1]))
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
    s = perfil_xz(PERFIL, -64, 64).cut(perfil_xz(HUECO, -61.4, 61.4))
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
            banda = y + 22.05 * signo
            tope = eje_y(x, 56, 14.7, banda - 0.65, banda + 0.65).cut(
                eje_y(x, 56, 6.15, banda - 1, banda + 1)
            )
            tope = tope.intersect(caja(x - 15, x + 15, banda - 1, banda + 1, 40, 56))
            s = s.union(tope).union(caja(x - 2, x + 2, banda - 0.65, banda + 0.65, piso + 0.5, 43.5))
    for x, y in [(-35, -14), (34, 14)]:
        s = s.union(eje_z(x, y, 4.0, -2, 4)).cut(eje_z(x, y, 1.3, -3.1, 3.3))
    for x, z in TORNILLOS_CAPOTA:
        s = s.union(eje_y(x, z, 3.8, 58, 63)).cut(eje_y(x, z, 2.1, 58.5, 64.1))
    for x, z in (MEDIDOR, RECEPTOR):
        s = s.cut(eje_y(x, z, 2.85, 60, 65))
        s = s.union(eje_y(x, z, 5, -62, -58)).cut(eje_y(x, z, 2.85, -63.1, -57.9))
    s = s.union(eje_z(0, 0, 11, -3, 1.7)).cut(eje_z(0, 0, 4.95, -4, 1.8))
    s = s.cut(eje_z(0, 0, 7.6, -3.1, 0.35)).cut(eje_z(0, 0, 9.95, -3.1, -2.1))
    # Tuerca de trípode accesible desde el depósito, fuera de la cámara óptica.
    x, z = 0.0, 39.0
    pie = caja(x - 8, x + 8, -64, -55, z - 8, z + 8)
    tuerca = cq.Workplane("XZ", origin=(x, -54.9, z)).polygon(6, 11.7 * 2 / sqrt(3)).extrude(6.7)
    s = s.union(pie).cut(tuerca).cut(eje_y(x, z, 3.6, -65, -54))
    # Cuatro pilotos para los insertos del respaldo, en orejas de esquina.
    for x in (-126, 129):
        for y in (-57, 57):
            s = s.union(
                caja(x - 4.4, x + 4.4, y - 5, y + 5, 66.5, 76).union(
                    caja(
                        x - 4.4, x + 4.4, min(y, -61.5) if y < 0 else y, y if y < 0 else 61.5, 66.5, 76
                    )
                )
            )
            s = s.cut(eje_z(x, y, 2.1, 69.8, 76.1))
    canal = caja(-132.4, 135.4, -63.4, 63.4, 75.3, 76.3).cut(caja(-131.2, 134.2, -62.2, 62.2, 75, 76.5))
    return s.cut(canal)


def respaldo():
    p = caja(-133, 136, -64, 64, 76, 79).edges("|Z").fillet(1.8)
    # Lengüeta perimetral. Camisa con 0,4 mm por lado y pasos para las cuatro orejas.
    lab = caja(-130, 133, -61, 61, 73.3, 76).cut(caja(-128, 131, -59, 59, 73, 76.1))
    for x in (-126, 129):
        for y in (-57, 57):
            lab = lab.cut(caja(x - 4.9, x + 4.9, y - 5.5, y + 5.5, 73, 76.1))
            p = p.cut(eje_z(x, y, 1.8, 75.5, 80))
    return p.union(lab)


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
    s = eje_y(x, 56, 12.5, y - 21, y + 21)
    s = s.union(eje_y(x, 56, 5.5, y - 25, y + 25))
    return s.union(caja(x, x + 12.7, y - 17.7, y + 17.7, 66.5, 70.8))


def medidor():
    x, z = MEDIDOR
    p = eje_y(x, z, 2.45, -62.65, 75.3)
    # Tres hileras calan un borde por tira. El hombro opuesto sostiene la otra perforación.
    for y in CENTROS:
        for offset in (-14.95, 14.95):
            p = p.union(eje_y(x, z, RADIO_PASO - 0.15, y + offset - 1.55, y + offset + 1.55))
        banda = y + 14.95
        diente = caja(
            x - 0.7, x + 0.7, banda - 1.05, banda + 1.05, z + RADIO_PASO - 0.4, z + RADIO_PASO + 0.62
        )
        for i in range(DIENTES):
            p = p.union(diente.rotate((x, 0, z), (x, 1, z), i * 360 / DIENTES))
    return p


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
    return perfil_d(x, z, 2.45, 1.8, -62.65, 67.5)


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


def transmision(x, z, r):
    rueda = eje_y(x, z, r, 64.5, 67.5)
    if (x, z) == RECEPTOR:
        return rueda.cut(perfil_d(x, z, 2.72, 2.05, 64, 68))
    return rueda.cut(eje_y(x, z, 2.45, 64, 68))


def capota():
    cuerpo = None
    for (x, z), r in zip((MEDIDOR, RECEPTOR), RADIOS_TRANSMISION):
        aro = eje_y(x, z, r + 2.5, 64, 70.8)
        cuerpo = aro if cuerpo is None else cuerpo.union(aro)
    for x, z in TORNILLOS_CAPOTA:
        cuerpo = cuerpo.union(eje_y(x, z, 3.8, 64, 70.8))
    for (x, z), r in zip((MEDIDOR, RECEPTOR), RADIOS_TRANSMISION):
        cuerpo = cuerpo.cut(eje_y(x, z, r + 0.7, 63.9, 68.4))
    for x, z in TORNILLOS_CAPOTA:
        cuerpo = cuerpo.cut(eje_y(x, z, 1.7, 63, 72))
    x, z = MEDIDOR
    return cuerpo.cut(eje_y(x, z, 2.9, 68, 71)).cut(
        caja(x - 0.5, x + 0.5, 70.25, 71, z + 13.1, z + 16.5)
    )


def mando(x, z, radio):
    p = eje_y(x, z, radio, 71.2, 76.2)
    for i in range(12):
        a = radians(i * 30)
        p = p.cut(eje_y(x + radio * cos(a), z + radio * sin(a), 0.8, 71, 77))
    return p


def piezas(abierta=False, obturador_mm=0):
    x, z = RECEPTOR
    p = {
        "cuerpo": (cuerpo(), "gris"),
        "frente": (frente(), "blanco"),
        "hoja": (obturador(obturador_mm), "laton"),
        "estenopo": (lamina(), "aluminio"),
        "portalamina": (portalamina(), "negro"),
        "iman_obturador": (eje_z(-7, -6.7, 1.5, -6.95, -5.95), "gris"),
        "testigo_cerrado": (eje_z(-7 + obturador_mm, -6.7, 1, -5.46, -4.66), "aluminio"),
        "testigo_abierto": (eje_z(-7 - CARRERA + obturador_mm, -6.7, 1, -5.46, -4.66), "aluminio"),
        "rodillo_medidor": (medidor(), "negro"),
        "eje_receptor": (eje_de_arrastre(), "aluminio"),
        "rueda_receptora": (transmision(x, z, RADIOS_TRANSMISION[1]), "negro"),
        "capota": (capota(), "gris"),
    }
    x, z = MEDIDOR
    p["rueda_motriz"] = transmision(x, z, RADIOS_TRANSMISION[0]), "gris"
    perilla = mando(x, z, 12).cut(eje_y(x, z, 2.45, 70, 75.3))
    marca = caja(x - 0.7, x + 0.7, 75.7, 76.2, z + 3, z + 11)
    p["mando"] = perilla.cut(marca), "negro"
    p["indice"] = marca, "laton"
    for i, y in enumerate(CENTROS, 1):
        p[f"cartucho_{i}"] = cartucho(y), "aluminio"
        p[f"bobina_{i}"] = carrete(y), "gris"
        p[f"cubo_{i}"] = cubo_receptor(y), "gris"
        p[f"embrague_{i}"] = embrague(y), "negro"
        p[f"pelicula_{i}"] = tira_plana(y), "cera"
    if not abierta:
        p["respaldo"] = respaldo(), "gris"
        for i, y in enumerate(CENTROS, 1):
            p[f"presor_{i}"] = caja(-67, 67, y - 17.25, y + 17.25, 72.16, 72.86), "aluminio"
            for lado in (-1, 1):
                xx = lado * 48
                p[f"apoyo_presor_{i}_{lado}"] = caja(xx - 4, xx + 4, y - 7, y + 7, 72.86, 76), "negro"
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
    ens = cq.Assembly(name="Triptico-135-T0")
    for nombre, (s, _) in completo.items():
        ens.add(s, name=nombre)
    step = destino / "Triptico-135-T0.step"
    ens.export(str(step))
    with ZipFile(destino / "Triptico-135-STEP.zip", "w", ZIP_DEFLATED) as zip_:
        zip_.write(step, step.name)
    vistas = []
    destapada = piezas(abierta=True, obturador_mm=CARRERA)
    for nombre, partes, dir_ in [
        ("camara", {**completo, **destapada}, (0.49, -0.85, 0.43)),
        ("transporte", destapada, (0.22, 0.98, 0.26)),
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
