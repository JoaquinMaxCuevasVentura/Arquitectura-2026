"""Controles adicionales de los dos cuerpos P5-C. Se invoca desde verificar_unica.py."""

from itertools import combinations
from math import radians, tan, isclose
import cadquery as cq
import compacta as k


def comprobar():
    controles = 0

    def sin_solape(a, b, etiqueta):
        nonlocal controles
        vol = a.val().intersect(b.val()).Volume()
        assert vol < 0.01, (etiqueta, vol)
        controles += 1

    def rayo(i, f):
        v = cq.Vector(*f).sub(cq.Vector(*i))
        return cq.Solid.makeCylinder(0.008, v.Length, cq.Vector(*i), v)

    for imprime in (True, False):
        f = k.fijas(imprime)
        comp = k.componentes(imprime)
        quietas = dict(f, **comp)
        for (n, p), (o, q) in combinations(quietas.items(), 2):
            sin_solape(p, q, (n, o))
        for h, angulo in ((0, 0), (2.5, 20), (5, 45), (7.5, 70), (10, 90)):
            m = k.moviles(h, angulo, cerrada=True)
            for n, p in m.items():
                assert p.val().isValid(), n
                for o, q in quietas.items():
                    sin_solape(p, q, (n, o, h))
            for (n, p), (o, q) in combinations(m.items(), 2):
                sin_solape(p, q, (n, o, h))
            for x in (-29.9, 0, 29.9):
                for y in (-39.9, 0, 39.9):
                    i = (-18 * x / 55, h - 18 * (y - h) / 55, -18)
                    r = rayo(i, (x, y, 54.99))
                    for n, p in dict(f, carro=m["carro"], lamina=m["lamina"]).items():
                        assert p.val().intersect(r).Volume() < 1e-7, (n, h, x, y)
                    assert m["tapa"].val().intersect(r).Volume() > 1e-5
            ox, oy, oz = k.u.OJO["x"], k.u.OJO["y"], -1.7
            for sx in (-1, 0, 1):
                for sy in (-1, 0, 1):
                    r = rayo(
                        (ox, oy, oz),
                        (
                            ox + 100 * sx * tan(radians(17.5)),
                            oy + 100 * sy * tan(radians(27.5)),
                            oz - 100,
                        ),
                    )
                    for n, p in dict(f, **m).items():
                        assert p.val().intersect(r).Volume() < 1e-7, (n, "MLX", h)
        # C no puede sobrepasar ninguno de los dos topes del bisel.
        for h in (-0.15, 10.15):
            assert k.carro(h).val().intersect(f["frente"].val()).Volume() > 0.01
        if imprime:
            paso = k.caja(-40, 40, -94, -93.2, -16, -8.05)
            for n, p in quietas.items():
                sin_solape(paso, p, ("tira", n))
        caja = k.u.caja_de([(n, p, "") for n, p in dict(f, **k.moviles(0, cerrada=True)).items()])
        print(
            "P5-C",
            "térmica" if imprime else "calco",
            tuple(round(v, 1) for v in (caja.xlen, caja.ylen, caja.zlen)),
            "mm, tapa puesta.",
        )
    mesa = k.mesa_lucida()
    for (n, p), (o, q) in combinations(mesa.items(), 2):
        sin_solape(p, q, ("mesa", n, o))
    copia = k.caja(-30, 30, -0.35, 0, 15, 95)
    for n, p in mesa.items():
        sin_solape(copia, p, ("copia", n))
    b = k.u.caja_de([(n, p, "") for n, p in mesa.items()])
    print("Mesa de calco:", tuple(round(x, 1) for x in (b.xlen, b.ylen, b.zlen)), "mm.")
    assert isclose(k.REG, 33) and k.REG == k.TIRA["registro_x"]
    print(
        controles, "pares comprobados; topes, 90 rayos de plata abiertos/bloqueados y 90 rayos térmicos."
    )
