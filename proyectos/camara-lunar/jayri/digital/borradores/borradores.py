"""Jayri de litio · borradores de forma para la cámara de dos capas.

Cuatro volumetrías a partir de las referencias de diseño nuevas: el círculo sobre el cuadrado,
el brazo con pivote que barre un disco, las bocas redondas de distinto tamaño, el aluminio,
el cubo blanco con pomo cilíndrico y los tres puntos. Todas tienen el ojo casi ciego (doce
píxeles detrás de un estenopo) y un lugar para la placa de dos capas.

    LA  Disco y brazo   la cámara dibuja: un plato gira la placa y un brazo con pluma violeta la puntea
    LB  Placa O         el cuerpo de L1 con un disco de aluminio por frente y una palanca sobre el ojo
    LC  Cubo blanco     solo el ojo y el acta: la placa se dibuja después, en el taller
    LD  Tornamesa       el taller de LC: plato horizontal, brazo con pluma y un nicho donde se apoya la cámara

Ejes como en el CAD: X horizontal, Y arriba, Z desde el frente hacia atrás (mm).
Uso:  python borradores.py SALIDA/     y después render_alternativas.py con esa carpeta.
"""
import json
import sys
from math import radians, sin, cos, atan2, degrees, hypot
from pathlib import Path

import cadquery as cq

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "alternativas"))
from alternativas import caja, redondeada, cil, cil_y, estadio, aletas, soporte_k, respaldo, caja_de  # noqa: E402


def anillo(x, y, r_ext, r_int, z0, z1):
    return cil(x, y, r_ext, z0, z1).cut(cil(x, y, r_int, z0-1, z1+1))


def ojo(x, y, r_anillo, r_boca, z_frente):
    """El ojo casi ciego: anillo de aluminio y una boca negra rehundida (estenopo y doce fotodiodos)."""
    return [("ojo_anillo", anillo(x, y, r_anillo, r_boca, z_frente, 0), "aluminio"),
            ("ojo_boca", cil(x, y, r_boca, z_frente+2.5, 0.5), "oscuro")]


def tres_puntos(x, y, z, paso=5.0):
    return [(f"punto{i}", cil(x+(i-1)*paso, y, .9, z-.4, z+.2), "oscuro") for i in range(3)]


def horizonte_punteado(cx, cy, mitad, z0, z1, n=27, eje="z"):
    """Una línea punteada violeta sobre la placa: el horizonte que propone la máquina."""
    puntos = None
    for k in range(n):
        x = cx - mitad + 2*mitad*k/(n-1)
        y = cy + 4*sin(x/7) + 2.5*sin(x/3.1)
        p = cil(x, y, .8, z0, z1) if eje == "z" else cil_y(x, y, .9, z0, z1)
        puntos = p if puntos is None else puntos.union(p)
    return puntos


def brazo_plano(hx, hy, tx, ty, ancho, z0, z1):
    largo = hypot(tx-hx, ty-hy)
    return estadio((hx+tx)/2, (hy+ty)/2, largo, ancho, z0, z1, degrees(atan2(ty-hy, tx-hx)))


# ---------------------------------------------------------------------------------------
def l_disco_y_brazo():
    """LA: cuadrado blanco, disco de aluminio que desborda abajo a la derecha (círculo sobre cuadrado),
    plato con la placa encerada y un brazo con pivote en la esquina que la puntea en violeta."""
    cx, cy = 6.0, -4.0
    partes = [
        ("cuerpo", redondeada(-60, 60, -60, 60, 0, 42, 4), "blanco"),
        ("bisagra", caja(-63.5, -59.5, -46, 46, 6, 36), "aluminio"),
        ("bisagra_a", cil_y(-61.5, 21, 3.2, -48, -18), "aluminio"),
        ("bisagra_b", cil_y(-61.5, 21, 3.2, 18, 48), "aluminio"),
        ("disco", anillo(cx, cy, 57, 51, -4, 0).union(cil(cx, cy, 51, -2, 0)), "aluminio"),
        ("placa", cil(cx, cy, 50, -4.6, -2), "cera"),
        ("punteado", horizonte_punteado(cx, cy + 6, 40, -4.9, -4.5), "violeta"),
        ("pivote", cil(50, -50, 9, -11, -4), "aluminio"),
        ("pivote_tapa", cil(50, -50, 4, -12.5, -11), "oscuro"),
        ("brazo", brazo_plano(50, -50, 14, 8, 8, -10.5, -8), "aluminio"),
        ("pluma", cil(14, 8, 4.2, -12, -5), "oscuro"),
        ("pluma_punta", cil(14, 8, 1.3, -5, -4.6), "violeta"),
        ("pomo", cil_y(-36, 21, 6, 60, 72), "aluminio"),
    ]
    partes += ojo(-44, 44, 10, 4.5, -3)
    partes += tres_puntos(-44, 29, 0)
    return partes


def l_placa_o():
    """LB: el cuerpo de L1 (aletas, soporte doblado) con un disco de aluminio que desborda arriba y abajo,
    tres bocas (ojo, luna de tinta electrónica, testigo rojo) y una palanca que cierra el ojo."""
    dx = 22.0
    disco = cil(dx, 0, 38, -4, 0).cut(cil(8, 12, 6, -5, 1)).cut(cil(33, 13, 9, -5, 1))
    partes = [
        ("nucleo", redondeada(-60, 60, -32, 32, 0, 40, 3), "negro"),
        ("aletas", aletas(-56, -18, -26, 26, -5, 0, 7, 2.4), "negro"),
        ("disco", disco, "aluminio"),
        ("luna", cil(33, 13, 9, -2.5, -1), "oscuro"),
        ("luna_creciente", cil(36.5, 13, 6.2, -2.7, -2.4).cut(cil(33.6, 13, 6.4, -3, -2)), "claro"),
        ("testigo", cil(dx, -30, 1.3, -4.6, -3.9), "rojo"),
        ("palanca_eje", cil(38, -20, 3.5, -8, -4), "aluminio"),
        ("palanca", brazo_plano(38, -20, 18, -2, 5, -7.5, -5.5), "aluminio"),
        ("palanca_pomo", cil(18, -2, 3, -12, -5.5), "aluminio"),
        ("pomo", cil_y(-38, 20, 6, 32, 42), "aluminio"),
        ("respaldo", respaldo(-60, 60, -32, 32, 40, estrias=False), "negro"),
    ]
    partes += ojo(8, 12, 6, 3.6, -2.5)
    partes += [(f"tornillo{i}", cil(x, y, 1.6, -.6, 0), "aluminio")
               for i, (x, y) in enumerate([(-56, 28), (-56, -28), (-14, 28), (-14, -28)])]
    base, brazo = soporte_k(60, -32, 32, -2, 43, brazo=(6, 34))
    partes += [("soporte_base", base.intersect(caja(-60, 80, -40, -32, .5, 43)), "gris"),
               ("soporte_brazo", brazo, "gris")]
    return partes


def l_cubo_blanco(x0=0.0, z0=0.0):
    """LC: cubo blanco con el ojo en un anillo de aluminio, tres puntos y un pomo cilíndrico arriba.
    Atrás, toda la cara es tinta electrónica: el acta se lee ahí."""
    def m(w):
        return w.translate((x0, 0, z0))
    partes = [
        ("cuerpo", redondeada(-40, 40, -40, 40, 0, 44, 5), "blanco"),
        ("anillo", anillo(0, 6, 16, 7, -5, 0), "aluminio"),
        ("ojo_boca", cil(0, 6, 7, -2.5, .5), "oscuro"),
        ("pomo", cil_y(0, 22, 6.5, 40, 53), "aluminio"),
        ("visor", caja(-33, 33, -33, 35, 44, 44.7), "oscuro"),
        ("botones", caja(40, 41.4, 4, 14, 14, 22).union(caja(40, 41.4, -14, -4, 14, 22)), "aluminio"),
    ]
    partes += tres_puntos(0, -22, 0)
    return [(n, m(w), mat) for n, w, mat in partes]


def l_tornamesa():
    """LD: el taller. Plato horizontal con la placa encerada, brazo con pivote y pluma violeta,
    y un nicho atrás a la izquierda donde la cámara LC se apoya y le pasa el acta."""
    alto = 30.0
    base = (cq.Workplane("XY").box(200, alto, 160).translate((0, alto/2 - 60, 0))
            .edges("|Y").fillet(8))
    nicho = caja(-96, -12, -60 + alto - 8, -60 + alto + 1, 20, 76)
    base = base.cut(nicho)
    y_top = -60 + alto
    cx, cz = 38.0, -14.0
    plato = cil_y(cx, cz, 58, y_top, y_top + 4).union(cil_y(cx, cz, 12, y_top, y_top + 6))
    placa = cil_y(cx, cz, 54, y_top + 4, y_top + 5)
    puntos = horizonte_punteado(cx, cz - 6, 40, y_top + 5, y_top + 5.4, eje="y")
    hx, hz = 84.0, 62.0
    tx, tz = cx - 6, cz + 4                          # la pluma, sobre la placa
    dx, dz = tx - hx, tz - hz
    largo = hypot(dx, dz)
    brazo = (caja(hx - largo, hx, y_top + 14, y_top + 18, hz - 4, hz + 4)
             .rotate((hx, 0, hz), (hx, 1, hz), degrees(atan2(dz, -dx))))
    partes = [
        ("base", base, "blanco"),
        ("plato", plato, "aluminio"),
        ("placa", placa, "cera"),
        ("punteado", puntos, "violeta"),
        ("pivote", cil_y(hx, hz, 10, y_top, y_top + 14), "aluminio"),
        ("pivote_tapa", cil_y(hx, hz, 4.5, y_top + 18, y_top + 21), "oscuro"),
        ("brazo", brazo, "aluminio"),
        ("pluma", cil_y(tx, tz, 4, y_top + 7, y_top + 24), "oscuro"),
        ("pluma_punta", cil_y(tx, tz, 1.2, y_top + 5.4, y_top + 7), "violeta"),
        ("arco", cil_y(hx, hz, 48, y_top - .3, y_top + .2).cut(cil_y(hx, hz, 46.8, y_top - 1, y_top + 1))
            .intersect(caja(20, 100, y_top - 1, y_top + 1, -20, 70)), "oscuro"),
    ]
    # La cámara LC, apoyada en el nicho de atrás a la izquierda.
    camara = [(f"camara_{n}", w.translate((-54, y_top - 8 + 40, 26)), mat) for n, w, mat in l_cubo_blanco()]
    return partes + camara


BORRADORES = [
    ("LA", "Disco y brazo", l_disco_y_brazo, (.30, -.86, .42)),
    ("LB", "Placa O", l_placa_o, (.38, -.82, .42)),
    ("LC", "Cubo blanco", l_cubo_blanco, (.48, -.76, .44)),
    ("LD", "Tornamesa", l_tornamesa, (.34, -.62, .70)),
]


def exportar(salida):
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    indice = []
    for letra, nombre, funcion, direccion in BORRADORES:
        partes = funcion()
        bb = caja_de(partes)
        piezas = []
        for parte, w, material in partes:
            assert w.val().isValid(), (letra, parte)
            archivo = f"{letra}_{parte}.stl"
            cq.exporters.export(w, str(salida/archivo), tolerance=.08, angularTolerance=.2)
            piezas.append({"archivo": archivo, "material": material})
        indice.append({"letra": letra, "nombre": nombre, "piezas": piezas, "direccion": direccion,
                       "mm": [round(bb.xlen), round(bb.ylen), round(bb.zlen)]})
        print(letra, nombre, indice[-1]["mm"])
    (salida/"indice.json").write_text(json.dumps(indice, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    exportar(sys.argv[1] if len(sys.argv) > 1 else "_stl")
