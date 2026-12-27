"""Dibujos de línea de la P6.1, sacados del CAD con eliminación de líneas ocultas (OpenCascade).

    python dibujar.py [nombre ...]        escribe dibujos/NOMBRE.json (unos minutos, cuatro procesos)

Cada dibujo guarda, en mm reales sobre el plano de la vista: el contorno exterior, las aristas y los puntos de
llamada de cada pieza. `armar.py` los pone en la página a la escala que haga falta. No se retoca nada a mano.
"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cadquery as cq
from OCP.BRepLib import BRepLib
from OCP.gp import gp_Ax2, gp_Dir, gp_Pnt
from OCP.HLRAlgo import HLRAlgo_Projector
from OCP.HLRBRep import HLRBRep_Algo, HLRBRep_HLRToShape
from shapely.geometry import Polygon
from shapely.ops import unary_union

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent/"jayri"/"p6"))
import p6  # noqa: E402

FRENTE, ATRAS, COSTADO, ARRIBA, SOPORTE_ = (0, 0, -1), (0, 0, 1), (1, 0, 0), (0, 1, 0), (-1, 0, 0)
TRES_CUARTOS = (-.62, .42, -1.0)                  # de frente, desde el lado del soporte
POR_ATRAS = (.70, .52, 1.0)                       # de atrás, desde el lado de las rayas


def sin(lista, *nombres):
    return {n: v for n, v in lista.items() if n not in nombres}


def mover(lista, **d):
    return {n: (s.translate(d[n]) if n in d else s, m) for n, (s, m) in lista.items()}


def modelo(nombre):
    """(piezas ya espejadas, dirección hacia quien mira, vector de arriba)."""
    P = lambda **k: p6.espejar(p6.piezas(**k))
    abierta = dict(puerta_abierta=True, cerrado=False, tapa_puesta=False)
    oculto = ("junta_frontal", "junta_trasera", "aro", "tuerca")
    if nombre in ("frente", "atras", "costado", "arriba", "soporte"):
        eje = dict(frente=FRENTE, atras=ATRAS, costado=COSTADO, arriba=ARRIBA, soporte=SOPORTE_)[nombre]
        return sin(P(tapa_puesta=nombre == "costado"), *oculto, *(() if nombre == "costado" else ("tapa",))), eje, (0, 0, -1) if nombre == "arriba" else (0, 1, 0)
    if nombre == "axo":
        return sin(P(tapa_puesta=False), *oculto, "tapa"), TRES_CUARTOS, (0, 1, 0)
    if nombre == "axo_tapada":
        return sin(P(), *oculto), TRES_CUARTOS, (0, 1, 0)
    if nombre == "axo_alta":
        return sin(P(h=10.0, tapa_puesta=False), *oculto, "tapa"), TRES_CUARTOS, (0, 1, 0)
    if nombre == "atras_cerrada":
        return sin(P(), *oculto), POR_ATRAS, (0, 1, 0)
    if nombre == "atras_abierta":
        return sin(P(**abierta), *oculto, "tapa"), POR_ATRAS, (0, 1, 0)
    if nombre == "atras_hoja":
        q = sin(P(hoja=True, **abierta), *oculto, "tapa")
        return mover(q, hoja=(0, 0, 62)), POR_ATRAS, (0, 1, 0)
    if nombre == "atras_cargada":
        return sin(P(hoja=True, **abierta), *oculto, "tapa"), POR_ATRAS, (0, 1, 0)
    if nombre == "tapa_afuera":
        q = sin(P(h=5.0), *oculto)
        return mover(q, tapa=(0, 0, -34)), TRES_CUARTOS, (0, 1, 0)
    if nombre == "despiece":
        q = P(hoja=True)
        return mover(q, frente=(0, 0, -92), carro=(0, 0, -48), tuerca=(0, 0, -48), bocina=(0, 0, -124), tapa=(0, 0, -158),
                     lamina=(0, 0, -21), aro=(0, 0, -14), junta_frontal=(0, 0, -7), husillo=(0, 74, 0), pomo=(0, 90, 0), nivel=(0, 22, 0),
                     junta_trasera=(0, 0, 26), hoja=(0, 0, 46), presor=(0, 0, 80), puerta=(0, 0, 106), pestillo=(0, 0, 134),
                     tope=(0, 0, 134), pasador=(0, 0, 146), soporte=(0, -52, 0)), (-1.0, .62, -.78), (0, 1, 0)
    solo = lambda q, *n: {k: q[k] for k in n if k in q}
    if nombre == "arma1":                                      # las dos juntas, frente a sus canales
        return mover(solo(P(), "nucleo", "junta_frontal", "junta_trasera"), junta_frontal=(0, 0, -34), junta_trasera=(0, 0, 40)), (-1.0, .62, -.78), (0, 1, 0)
    if nombre == "arma2":                                      # el carro por detrás, con la lámina y el aro
        return mover(solo(P(), "carro", "lamina", "aro", "tuerca"), lamina=(0, 0, 16), aro=(0, 0, 27), tuerca=(-22, 0, 0)), POR_ATRAS, (0, 1, 0)
    if nombre == "arma3":
        return mover(solo(P(), "carro", "bocina", "tuerca"), bocina=(0, 0, -30)), TRES_CUARTOS, (0, 1, 0)
    if nombre == "arma4":
        return mover(solo(P(), "nucleo", "junta_frontal", "carro", "tuerca", "bocina", "husillo", "pomo", "nivel"), husillo=(0, 52, 0), pomo=(0, 66, 0), nivel=(0, 20, 0)), TRES_CUARTOS, (0, 1, 0)
    if nombre == "arma5":
        return mover(solo(P(), "nucleo", "junta_frontal", "carro", "tuerca", "bocina", "husillo", "pomo", "nivel", "frente"), frente=(0, 0, -46)), TRES_CUARTOS, (0, 1, 0)
    if nombre == "arma6":
        return mover(solo(P(), "puerta", "presor", "pestillo", "tope", "pasador"), presor=(0, 0, -34), pestillo=(0, 0, 22), tope=(0, 0, 22), pasador=(-34, 0, 0)), (.62, .5, 1.0), (0, 1, 0)
    if nombre == "arma7":
        return mover(sin(P(tapa_puesta=False), *oculto, "tapa"), soporte=(0, -34, 0)), TRES_CUARTOS, (0, 1, 0)
    if nombre in ("corte", "corte_alto"):
        # Media cámara: se quita el lado de las rayas y se mira hacia el plano del estenopo.
        medio = cq.Workplane("XY").box(200, 400, 400).translate((100+1e-3, 0, 0))
        q = {}
        for n, (s, m) in P(h=10.0 if nombre == "corte_alto" else 0.0, hoja=True).items():
            c = s.cut(medio)
            if c.solids().vals():
                q[n] = (c, m)
        return q, COSTADO, (0, 1, 0)
    raise KeyError(nombre)


def _curvas(forma, tol=.06):
    if forma is None or forma.IsNull():
        return []
    BRepLib.BuildCurves3d_s(forma)
    out = []
    for e in cq.Shape(forma).Edges():
        n = 2 if e.geomType() == "LINE" else max(4, min(60, int(e.Length()/1.2)+4))
        ps = [e.positionAt(i/(n-1)) for i in range(n)]
        pts = [(round(q.x, 3), round(q.y, 3)) for q in ps]
        if any(math.dist(pts[0], q) > tol for q in pts[1:]):
            out.append(pts)
    return out


def _proyectar(v, hacia, arriba):
    n = cq.Vector(*hacia).normalized()
    der = cq.Vector(*arriba).cross(n).normalized()
    arr = n.cross(der)
    return v.dot(der), v.dot(arr)


def _silueta(solido, hacia, arriba):
    vs, ts = solido.val().tessellate(.08, .15)
    p = [_proyectar(v, hacia, arriba) for v in vs]
    tri = [Polygon([p[a], p[b], p[c]]) for a, b, c in ts]
    return unary_union([t.buffer(.004) for t in tri if t.area > 1e-5])


def _vertices(cara, hacia, arriba):
    """Los vértices de cada contorno en orden de recorrido."""
    from OCP.BRepTools import BRepTools_WireExplorer
    from OCP.BRep import BRep_Tool
    out = []
    for w in [cara.outerWire(), *cara.innerWires()]:
        ex, pts = BRepTools_WireExplorer(w.wrapped), []
        while ex.More():
            q = BRep_Tool.Pnt_s(ex.CurrentVertex())
            pts.append(_proyectar(cq.Vector(q.X(), q.Y(), q.Z()), hacia, arriba))
            ex.Next()
        out.append(pts)
    return out


def dibujar(nombre):
    piezas, hacia, arriba = modelo(nombre)
    comp = cq.Compound.makeCompound([s.val() for s, _ in piezas.values()])
    n = cq.Vector(*hacia).normalized()
    der = cq.Vector(*arriba).cross(n).normalized()
    alg = HLRBRep_Algo()
    alg.Add(comp.wrapped)
    alg.Projector(HLRAlgo_Projector(gp_Ax2(gp_Pnt(0, 0, 0), gp_Dir(*n.toTuple()), gp_Dir(*der.toTuple()))))
    alg.Update()
    alg.Hide()
    h = HLRBRep_HLRToShape(alg)
    aristas = _curvas(h.VCompound()) + _curvas(h.OutLineVCompound())
    sil = {k: _silueta(s, hacia, arriba) for k, (s, _) in piezas.items()}
    todo = unary_union(list(sil.values())).simplify(.02)
    caras = {}
    if nombre.startswith("corte"):                              # las caras que tocó el corte, para rellenarlas
        for k, (s, _) in piezas.items():
            for c in s.faces("|X").vals():
                if abs(c.Center().x) < .01:
                    anillos = [[_proyectar(w.positionAt(i/200), hacia, arriba) for i in range(200)] for w in [c.outerWire(), *c.innerWires()]]
                    # Los contornos con aristas rectas se guardan por sus vértices, en orden; los curvos, muestreados.
                    rectos = all(e.geomType() == "LINE" for w in [c.outerWire(), *c.innerWires()] for e in w.Edges())
                    caras.setdefault(k, []).append([[(round(x, 3), round(y, 3)) for x, y in a] for a in (_vertices(c, hacia, arriba) if rectos else anillos)])
    polis = [todo] if todo.geom_type == "Polygon" else list(todo.geoms)
    contorno = [[(round(x, 3), round(y, 3)) for x, y in anillo.coords] for q in polis for anillo in [q.exterior, *q.interiors]
                if Polygon(anillo).area > .5]
    juntas = {}                                                # el terciopelo a la vista, para pintarlo
    for k in ("junta_frontal", "junta_trasera"):
        if k in sil and nombre.startswith("arma"):
            tapan = [s for q, s in sil.items() if q != k and (q != "nucleo" or k == "junta_trasera") and not q.startswith("junta")]
            v = sil[k].difference(unary_union(tapan)) if tapan else sil[k]
            juntas[k] = [[(round(x, 3), round(y, 3)) for x, y in a.coords] for q in getattr(v, "geoms", [v]) if q.area > .5
                         for a in [q.exterior, *q.interiors]]
    centros = {k: [round(c, 2) for c in (s.representative_point().coords[0] if not s.is_empty else (0, 0))] for k, s in sil.items()}
    cajas = {k: [round(c, 2) for c in s.bounds] for k, s in sil.items()}
    (AQUI/"dibujos"/f"{nombre}.json").write_text(json.dumps(dict(
        nombre=nombre, revision=p6.REVISION, hacia=hacia, arriba=arriba, caja=[round(c, 3) for c in todo.bounds], contorno=contorno, aristas=aristas,
        centros=centros, cajas=cajas, caras=caras, juntas=juntas), separators=(",", ":")))
    return nombre, len(aristas)


TODOS = ["despiece", "corte", "corte_alto", "atras_hoja", "atras_abierta", "atras_cargada", "atras_cerrada", "axo", "axo_tapada", "axo_alta", "tapa_afuera",
         "frente", "atras", "costado", "arriba", "soporte", *(f"arma{i}" for i in range(1, 8))]

if __name__ == "__main__":
    pedidos = sys.argv[1:] or TODOS
    (AQUI/"dibujos").mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        for n, k in ex.map(dibujar, pedidos):
            print(n, k, "aristas", flush=True)
