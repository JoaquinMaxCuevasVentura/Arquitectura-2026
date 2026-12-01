"""Pruebas de geometría nominal, del arrastre y del rebobinado (T1). Ejecutar con CadQuery 2.7."""

from itertools import combinations
from math import acos, atan2, cos, degrees, hypot, pi, sin
import cadquery as cq
import camara as c


def solape(a, b):
    ba, bb = a.val().BoundingBox(), b.val().BoundingBox()
    if any(
        getattr(ba, k + "max") <= getattr(bb, k + "min") + 1e-7
        or getattr(bb, k + "max") <= getattr(ba, k + "min") + 1e-7
        for k in "xyz"
    ):
        return 0.0
    return a.val().intersect(b.val()).Volume()


def rayo(a, b, radio=0.012):
    v = cq.Vector(*b).sub(cq.Vector(*a))
    return cq.Workplane().newObject([cq.Solid.makeCylinder(radio, v.Length, cq.Vector(*a), v)])


def tangencia(r):
    """Tangente interior común entre rodillo medidor y bobina, vista en XZ."""
    (x, z), (u, v) = c.MEDIDOR, c.RECEPTOR
    sep = hypot(u - x, v - z)
    ang = atan2(v - z, u - x) + acos((r + c.RADIO_PASO) / sep)
    n = cos(ang), sin(ang)
    a = (x + c.RADIO_PASO * n[0], z + c.RADIO_PASO * n[1])
    b = (u - r * n[0], v - r * n[1])
    return a, b, 90 - degrees(ang)


def verificar():
    partes = {n: p for n, (p, _) in c.piezas().items()}
    for n, p in partes.items():
        assert p.val().isValid() and len(p.solids().vals()) == 1, (n, len(p.solids().vals()))
    cuerpo = [n for n in partes if n.startswith("cuerpo_")]
    engranes = {frozenset(("rueda_motriz", "piñon_receptor")),
                frozenset(("engranaje_rebobinado_a", "engranaje_rebobinado_b"))}   # en fase: deben dar 0
    pares, mallas = 0, {}
    for (n, p), (m, q) in combinations(partes.items(), 2):
        vol = solape(p, q)
        if frozenset((n, m)) in engranes:
            mallas[f"{n}/{m}"] = vol
        assert vol < 0.002, (n, m, vol)
        pares += 1
    # Desembragado: el eje, la rueda y el mando suben 4 mm sin tocar nada.
    suben = c.piezas(desembragado=True)
    for n in ("eje_medidor", "rueda_motriz", "mando", "indice"):
        for m, q in partes.items():
            if m in ("eje_medidor", "rueda_motriz", "mando", "indice"):
                continue
            assert solape(suben[n][0], q) < 0.002, ("desembragado", n, m)
    yb = suben["rueda_motriz"][0].val().BoundingBox()
    yp = partes["piñon_receptor"][0].val().BoundingBox()
    assert yb.ymin > yp.ymax, "la rueda no sale del engrane"
    # Coronas: arrastradas con el eje abajo, libres con el eje arriba.
    for i, y in enumerate(c.CENTROS, 1):
        assert solape(c.corona(y, 8), c.eje_medidor()) > 1e-3, (i, "no arrastra")
        for giro in (8, 45, 120):
            assert solape(c.corona(y, giro), c.eje_medidor(True)) < 1e-6, (i, giro, "no gira libre")
    for offset in (0.0, 4.25, 8.5, 12.75, c.CARRERA):
        hoja = c.obturador(offset)
        for nombre in (*cuerpo, "frente"):
            assert solape(hoja, partes[nombre]) < 0.001, (nombre, offset)
    for dx in (-0.2, c.CARRERA + 0.2):
        assert solape(c.obturador(0).translate((dx, 0, 0)), partes["frente"]) > 0.02, dx
    abiertos = 0
    for y0 in c.CENTROS:
        for x in (-c.ANCHO / 2 + 0.10, 0, c.ANCHO / 2 - 0.10):
            for y in (y0 - c.ALTO / 2 + 0.10, y0, y0 + c.ALTO / 2 - 0.10):
                linea = rayo((-12 * x / c.F, -12 * y / c.F, -12), (x, y, c.F - 0.01))
                for n in (*cuerpo, "frente", "portalamina", "estenopo", "eje_medidor",
                          "corona_1", "corona_2", "corona_3", "eje_receptor", "eje_rebobinado_3b",
                          "engranaje_rebobinado_a", "engranaje_rebobinado_b"):
                    assert solape(linea, partes[n]) < 1e-7, (n, x, y)
                assert solape(linea, c.obturador(c.CARRERA)) < 1e-7, (x, y, "abierta")
                assert solape(linea, partes["hoja"]) > 1e-4, (x, y, "cerrada")
                abiertos += 1
    # Los dos puentes dejan dos costuras reales; se prueba a media anchura.
    for y in (-18, 18):
        assert solape(rayo((0, 0, 0), (0, y, c.F)), partes["cuerpo_central"]) > 1e-4
    x, z = c.MEDIDOR
    u, v = c.RECEPTOR
    assert abs(hypot(u - x, v - z) - sum(c.RADIOS_TRANSMISION)) < 1e-6
    ratio = c.RADIOS_TRANSMISION[0] / c.RADIOS_TRANSMISION[1]
    assert ratio * 6.2 > c.RADIO_PASO  # la bobina más vacía también puede recoger toda la longitud
    for r in (6.2, 10, 12):
        a, b, abrazo = tangencia(r)
        assert abrazo / 360 * c.DIENTES >= 6, (r, abrazo)
        for y in c.CENTROS:
            linea = rayo((a[0], y, a[1]), (b[0], y, b[1]), 0.06)
            assert all(solape(linea, partes[n]) < 1e-6 for n in cuerpo), (y, r)
    assert abs(c.AVANCE - 142.5) < 1e-9 and abs(c.AVANCE - c.ANCHO - 9.5) < 1e-9
    assert all(b - a - 35 >= 0.99 for a, b in zip(c.CENTROS, c.CENTROS[1:]))
    # Engranajes: suma cero de corrimientos y holgura de fondo de 0,25 módulos en los dos lados.
    m, (z1, z2), (x1, x2) = c.MODULO, c.DIENTES_TRANSMISION, c.CORRIMIENTO
    assert abs(x1 + x2) < 1e-9 and abs(z1 / z2 - 3.9) < 1e-9
    for a_, b_ in ((0, 1), (1, 0)):
        rf = c.RADIOS_TRANSMISION[b_] - m * (1.25 - c.CORRIMIENTO[b_])
        assert abs(sum(c.RADIOS_TRANSMISION) - c.radio_punta(a_) - rf - 0.25 * m) < 1e-9
    assert abs(hypot(c.EJE_B[0] - c.EJE_A[0], c.EJE_B[1] - c.EJE_A[1]) - 17) < 1e-9
    # Cartuchos de hasta 54 mm con 0,5 mm de aire contra techo y piso.
    margen = (c.H - 2.6) - (max(c.CENTROS) + c.CARTUCHO_LARGO / 2)
    assert margen >= 0.5, margen
    # Piezas del cuerpo que entran en una cama de 250 × 210 mm.
    for n in cuerpo:
        bb = partes[n].val().BoundingBox()
        lados = sorted((bb.xlen, bb.ylen, bb.zlen))
        assert lados[2] <= 250 and lados[1] <= 210, (n, lados)
    b = cq.Compound.makeCompound([p.val() for p in partes.values()]).BoundingBox()
    print(
        f"{pares} pares de piezas. {abiertos} rayos libres al abrir y bloqueados al cerrar. Dos costuras opacas."
    )
    print(
        f"Avance {c.AVANCE:.1f} mm por vuelta del índice. Separación entre tomas {c.AVANCE-c.ANCHO:g} mm."
    )
    print(f"Envolvente X/Y/Z {b.xlen:.1f} × {b.ylen:.1f} × {b.zlen:.1f} mm. Margen de cartucho {margen:.1f} mm.")
    print("Desembrague: eje, rueda y mando suben 4 mm libres; coronas arrastradas abajo y libres arriba.")
    print("Engranes en fase, cruce de dientes (mm³):", {k: round(v, 3) for k, v in mallas.items()})
    print("Cuerpo en tres piezas:", {n: [round(v) for v in sorted((partes[n].val().BoundingBox().xlen,
          partes[n].val().BoundingBox().ylen, partes[n].val().BoundingBox().zlen))] for n in cuerpo})
    print(c.optica())


if __name__ == "__main__":
    verificar()
