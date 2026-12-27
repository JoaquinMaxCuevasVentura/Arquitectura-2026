"""Controles de Jayri P6.1 sobre los sólidos reales. Uso: python verificar_p6.py   (≈ 1 min, cuatro procesos)

Cada control lleva, donde se puede, un testigo: el mismo control sobre una pieza con el defecto, que tiene
que fallar. Así se sabe que la prueba ve lo que dice ver.
"""
import sys
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from math import atan, cos, degrees, hypot, radians, sin, tan

import cadquery as cq

import p6


def solape(a, b):
    return sum(s.Volume() for s in a.intersect(b).solids().vals())


def rayo(a, b, r=.008):
    v = cq.Vector(*b).sub(cq.Vector(*a))
    return cq.Solid.makeCylinder(r, v.Length, cq.Vector(*a), v)


def encajes(i):
    e = [dict(), dict(h=p6.CARRERA), dict(h=5.0, puerta_abierta=True, cerrado=False, tapa_puesta=False, hoja=True)][i]
    partes = p6.piezas(**e)
    for n, (s, _) in partes.items():
        assert s.val().isValid() and len(s.solids().vals()) == 1, (e, n)
    for (n, (a, _)), (m, (b, _)) in combinations(partes.items(), 2):
        assert solape(a, b) < .002, (e, n, m, solape(a, b))
    return f"Encajes: {len(partes)} piezas, cada una un solo sólido, sin interferencias ({e or 'cerrada, shift 0'})."


def _cortados(solidos, h):
    """Rayos que vienen de la escena (z = -20), cruzan el centro del estenopo y llegan al papel."""
    f, z, malos, total = p6.DISTANCIA, p6.ESTENOPO_Z, 0, 0
    w, a = p6.AREA[0]/2-.1, p6.AREA[1]/2-.1
    for i in range(7):
        for j in range(9):
            x, y = -w+i*w/3, -a+j*a/4
            total += 1
            t0, t1 = (-20-z)/f, 1-.05/f
            r = rayo((x*t0, h+(y-h)*t0, -20), (x*t1, h+(y-h)*t1, z+f*t1))
            malos += any(s.val().intersect(r).Volume() > 1e-7 for s in solidos)
    return malos, total


def optica(h):
    P = p6.piezas(h=h, tapa_puesta=False)
    s = [P[n][0] for n in ("bocina", "carro", "lamina", "aro", "frente", "nucleo", "soporte", "presor", "junta_frontal")]
    malos, total = _cortados(s, h)
    assert malos == 0, (h, malos)
    tubo = P["bocina"][0].union(p6.cil(0, h, 6, -3.5, -.7).cut(p6.cil(0, h, 2, -4, 0)))   # garganta de la P6 anterior
    testigo, _ = _cortados([tubo], h)
    assert testigo > 0, "el testigo con garganta de tubo debería cortar rayos"
    return (f"Óptica, shift {h:.0f}: {total} rayos entran desde la escena y llegan al papel; ninguno se corta "
            f"(con la garganta de la P6 anterior se cortaban {testigo}).")


def luz(caso):
    """Inunda de aire una franja del modelo, en vóxeles: ¿hay camino de afuera a la cámara oscura?"""
    import cv2
    import numpy as np
    from scipy import ndimage as nd
    zona, con_junta = caso
    P = {n: s for n, (s, _) in p6.piezas(juntas=con_junta).items()}
    if zona == "frente":
        # Peor caso: el carro despegado 0,15 mm del frente. Se mira solo el camino alrededor del carro, así que
        # la lámina va sin agujero. Un corte en Z por cada tramo donde cambia la sección.
        usar = ("nucleo", "frente", "carro", "bocina", "lamina", "aro", "husillo", "tuerca", "junta_frontal")
        z, paso = np.array([-5.9, -5.05, -4.95, -4, -3.4, -3.23, -3.12, -2.5, -1.5, -.8, -.42, -.32, -.25, -.1, -.05, .05,
                            .2, .4, .6, .8, 1.5, 2.5, 2.95, 3.1, 4.0]), .4
        P["lamina"] = p6.cil(0, 0, 4, *p6.LAMINA_Z)
        for n in ("carro", "bocina", "lamina", "aro"):
            P[n] = P[n].translate((0, 0, .15))
        if con_junta:
            P["junta_frontal"] = p6._anillo_frontal(p6.CARRO_Z[1]+.15, p6.JUNTA_FRONTAL["hondo"])
        dentro, fuera = (-10, 2, 4.0), (-50.5, -56.5, -5.9)
    else:
        usar, z, paso = ("nucleo", "puerta", "presor", "pestillo", "tope", "junta_trasera"), np.arange(55.05, 66, .2), .4
        # La espuma empuja la puerta: se separa 0,25 mm y la junta la sigue.
        for n in ("puerta", "presor", "pestillo", "tope"):
            P[n] = P[n].translate((0, 0, .25))
        if con_junta:
            z1 = p6.NUCLEO["z"][1]
            P["junta_trasera"] = p6._anillo_trasero(z1-p6.JUNTA_TRASERA["hondo"], z1+.25)
        dentro, fuera = (0, 0, 55.1), (-50, -56.5, 65.5)
    x, y = np.arange(-51, 53, paso), np.arange(-57, 57, paso)
    lleno = np.zeros((len(z), len(y), len(x)), bool)

    def corte(s, zz):
        im = np.zeros((len(y), len(x)), np.uint8)
        for sol in s.intersect(cq.Workplane("XY", origin=(0, 0, zz)).rect(400, 400).extrude(.002)).solids().vals():
            cara = min(sol.Faces(), key=lambda f: f.Center().z)
            for k, w in enumerate([cara.outerWire()] + cara.innerWires()):
                tramos = [[(q.x, q.y) for q in e.positions(np.linspace(0, 1, 2 if e.geomType() == "LINE" else 20))]
                          for e in w.Edges()]
                lin = tramos.pop(0)
                while tramos:
                    j, rv = min(((j, rv) for j in range(len(tramos)) for rv in (0, 1)),
                                key=lambda t: hypot(*np.subtract(tramos[t[0]][-1 if t[1] else 0], lin[-1])))
                    q = tramos.pop(j)
                    lin += q[::-1] if rv else q
                a = np.array(lin)
                a = np.c_[(a[:, 0]-x[0])/paso, (a[:, 1]-y[0])/paso]
                m = np.zeros_like(im)
                cv2.fillPoly(m, [np.round(a*16).astype(np.int32)], 1, shift=4)
                im = im | m if k == 0 else im & (1-m)
        return im.astype(bool)

    for n in usar:
        if n not in P:
            continue
        bb = P[n].val().BoundingBox()
        for i, zz in enumerate(z):
            if bb.zmin <= zz <= bb.zmax:
                lleno[i] |= corte(P[n], float(zz))
    etiqueta, _ = nd.label(~lleno)
    donde = [etiqueta[int(abs(z-p[2]).argmin()), int(abs(y-p[1]).argmin()), int(abs(x-p[0]).argmin())] for p in (dentro, fuera)]
    assert all(donde), ("los puntos de control no están en aire", caso, donde)
    pasa = donde[0] == donde[1]
    assert pasa != con_junta, (caso, "pasa luz" if pasa else "el testigo sin junta debería dejar pasar luz")
    return (f"Luz, {zona}: sin camino de aire entre afuera y la cámara oscura con la junta puesta." if con_junta else
            f"Luz, {zona}: sin la junta sí hay camino (testigo): la junta es obligatoria.")


def puerta(_):
    P = p6.piezas(cerrado=False)
    fijas = {n: s for n, (s, _) in P.items() if n not in ("puerta", "presor", "pestillo", "tope", "junta_trasera")}
    for ang in range(0, 91, 5):
        for m in (p6.puerta(ang), p6.presor(ang), p6.pestillo(True, ang), p6.tope(ang)):
            for n in ("nucleo", "soporte", "husillo", "pomo", "frente"):
                assert solape(m, fijas[n]) < .002, (ang, n)
    assert solape(p6.pestillo(False, 1.0), fijas["nucleo"]) > .001
    return "Puerta: abre 90° sin tocar nada (cada 5°); con el pestillo cerrado, choca contra el diente antes de 1°."


def cierre(_):
    pu, to = p6.puerta(), p6.tope()
    for ab in (False, True):
        q = p6.pestillo(ab)
        assert solape(q, pu) < .002
        for d in (.4, .8, 1.2, 1.6):
            assert solape(q.translate((0, 0, d)), pu) > .3, ("el pestillo se sale hacia atrás", ab, d)
    assert solape(p6.pestillo(False).translate((-.6, 0, 0)), pu) > .1                # topes de la carrera
    assert solape(p6.pestillo(True).translate((.8, 0, 0)), to) > .1
    engancha = p6.pestillo().val().BoundingBox().ymax - 49.5
    return f"Cierre: el pie en T impide que el pestillo salga; engancha {engancha:.1f} mm bajo el diente y corre {p6.PESTILLO['carrera']:.0f} mm."


def shift(_):
    fr = p6.frente()
    for h, signo in ((0.0, -1), (p6.CARRERA, 1)):
        c = p6.carro(h)
        assert solape(c, fr) < .002 and solape(c.translate((0, .3*signo, 0)), fr) > .1, ("falta el tope", h)
        (x, y0, y1) = p6.JUNTA_FRONTAL["fuera"]
        assert h-30 < y0 and y1 < h+30 and x < 20, "el carro deja la junta al descubierto"
    # La regla y su índice se leen de frente: las dos rayas en Y = h, separadas por la rendija.
    for h in (0.0, 5.0, 10.0):
        raya = rayo((18, h, p6.FRENTE_Z+.2), (20, h, p6.FRENTE_Z+.2), .05)
        indice = rayo((p6.BOCA["r_ext"]-.2, h, -13), (p6.BOCA["r_ext"]-.2, h, -6), .05)
        assert fr.val().intersect(raya).Volume() < 1e-7 and p6.bocina(h).val().intersect(indice).Volume() < 1e-7, h
    return (f"Shift: topes en 0 y +{p6.CARRERA:.0f} mm, {p6.CARRERA/p6.HUSILLO['paso']:.1f} vueltas del pomo; el índice coincide "
            "con la regla del frente en 0, 5 y 10.")


def miras(_):
    n = p6.nucleo()
    for cara, a, b in p6.lineas_de_mira():
        d = tuple(q-r for q, r in zip(b, a))
        dentro = lambda t: tuple(r+t*q-(.25 if (k == 1 and cara == "y") else 0)+(.25 if (k == 0 and cara == "x") else 0)
                                 for k, (r, q) in enumerate(zip(a, d)))
        assert n.val().intersect(rayo(dentro(.35), dentro(.95), .05)).Volume() < 1e-7, (cara, b)
    campo = 2*degrees(atan(p6.AREA[0]/2/p6.DISTANCIA))
    sube = [degrees(atan((p6.AREA[1]/2+h)/p6.DISTANCIA)) for h in (0, p6.CARRERA)]
    return f"Miras: dos surcos arriba ({campo:.1f}° de campo) y dos pares al costado (continuo para 0, a trazos para +10); el borde de arriba va de {sube[0]:.1f}° a {sube[1]:.1f}°."


def cuerpo(_):
    P = p6.piezas(tapa_puesta=False)
    k = P["soporte"][0]
    s = p6.SOPORTE
    # El codo resiste: sección del soporte justo arriba de la base, donde antes solo había contacto.
    codo = k.intersect(p6.caja(40, 70, s["base_y"][1]-.01, s["base_y"][1]+.01, -5, 70)).val().Volume()/.02
    assert codo > 240, codo
    xo, yo, zo = p6.centro_ojal()
    n = (cos(radians(s["angulo"])), -sin(radians(s["angulo"])))
    for dz in (-6, 0, 6):
        r = rayo((xo-8*n[0], yo-8*n[1], zo+dz), (xo+8*n[0], yo+8*n[1], zo+dz))
        assert k.val().intersect(r).Volume() < 1e-7
    esp = p6.espejar(P)
    assert esp["pomo"][0].val().BoundingBox().xmax < 0 and esp["soporte"][0].val().Center().x < 0
    for nombre in p6.SE_IMPRIMEN:
        bb = p6.en_la_cama(nombre, esp[nombre][0]).val().BoundingBox()
        assert max(bb.xlen, bb.ylen) <= 210 and bb.zlen <= 210, nombre
    fondo = p6.PUERTA["z"][0]-p6.PRESOR["espesor"]-p6.PAPEL_Z
    assert 2.0 < fondo < 2.6
    T = {n: s for n, s in p6.piezas().items()}
    m1 = cq.Compound.makeCompound([s.val() for s, _ in T.values()]).BoundingBox()
    m0 = cq.Compound.makeCompound([s.val() for n, (s, _) in T.items() if n != "tapa"]).BoundingBox()
    gramos = sum(esp[n][0].val().Volume() for n in p6.SE_IMPRIMEN)/1000*1.27
    return (f"Cuerpo: soporte de una pieza, codo de {codo:.0f} mm² con refuerzo; ojal pasante; todo entra en 210 × 210.\n"
            f"Medidas {p6.REVISION}: {m1.xlen:.0f} × {m1.ylen:.0f} × {m1.zlen:.0f} mm con tapa ({m0.zlen:.0f} de fondo sin ella). "
            f"Entre la hoja y el presor quedan {fondo:.2f} mm. PETG macizo: {gramos:.0f} g.")


TAREAS = [(luz, ("frente", True)), (luz, ("frente", False)), (luz, ("puerta", True)), (luz, ("puerta", False)),
          (encajes, 0), (encajes, 1), (encajes, 2), (optica, 0.0), (optica, p6.CARRERA), (puerta, 0), (cierre, 0),
          (shift, 0), (miras, 0), (cuerpo, 0)]


def _corre(t):
    try:
        return True, t[0](t[1])
    except AssertionError as e:
        return False, f"FALLA {t[0].__name__}{t[1]!r}: {e}"


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex:
        res = list(ex.map(_corre, TAREAS))
    print("\n".join(r for _, r in res))
    sys.exit(0 if all(ok for ok, _ in res) else 1)
