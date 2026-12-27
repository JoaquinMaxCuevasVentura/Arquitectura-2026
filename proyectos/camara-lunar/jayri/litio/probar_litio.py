"""Pruebas de la capa de litio. Uso: python probar_litio.py   (menos de un minuto)"""
import datetime as dt
import math
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

import acta
import capas
import datos
import jayri_litio as j

terreno, tmp = datos.Terreno(), Path(tempfile.mkdtemp())
LP = (-16.4957, -68.1336)
BASE = "placa: p\nfecha: {f}\nhora: {h}\nlatitud: {la}\nlongitud: {lo}\nrumbo: {r}\nnorte: verdadero\nshift: {s}\ninclinacion: {i}\n"


def ficha(f="18-06-2027", h="18:30", la=LP[0], lo=LP[1], r=116, s=10, i=0, mas=""):
    return j.leer_ficha(BASE.format(f=f, h=h, la=la, lo=lo, r=r, s=s, i=i)+mas, simulacion=True)


def falla(texto, dice):
    try:
        j.leer_ficha(texto)
    except ValueError as e:
        assert dice in str(e), e
        return
    raise AssertionError(f"tendría que rechazar: {dice}")


# 1. Terreno: desde el centro de La Paz el Illimani forma el horizonte a ~41 km; El Alto tapa el Huayna Potosí.
ojo = float(terreno.elevacion(*LP))+1.5
la, lo, cota = terreno.cumbre(*datos.CUMBRES["Illimani"])
km, az = datos.distancia_y_acimut(*LP, la, lo)
ang, dist, hasta = (float(v[0]) for v in terreno.horizonte(*LP, ojo, [az], 100))
assert 39 < km < 43 and 6300 < cota < 6450 and abs(dist-km) < 1 and 3 < ang < 4.5 and hasta > 99
h = terreno.cumbre(*datos.CUMBRES["Huayna Potosí"])
assert terreno.horizonte(*LP, ojo, [datos.distancia_y_acimut(*LP, *h[:2])[1]], 60)[1][0] < 5
falta_cota = {}
for nombre, publicada in (("Illampu", 6368), ("Huayna Potosí", 6088), ("Condoriri", 5648), ("Chacaltaya", 5421), ("Mururata", 5871)):
    c = terreno.cumbre(*datos.CUMBRES[nombre])
    falta_cota[nombre] = publicada-c[2]
assert all(-30 < v < 210 for v in falta_cota.values()), falta_cota           # el modelo recorta las cumbres afiladas
todos = terreno.horizonte(*LP, ojo, np.arange(0, 360, 5), 100)[2]
assert todos.min() > 99.8
print(f"Terreno: Illimani a {km:.1f} km y {ang:.2f}°; el terreno recorta las cumbres hasta {max(falta_cota.values()):.0f} m ({max(falta_cota, key=falta_cota.get)}); cubierto a 100 km en los 72 rumbos.")

# 2. Cielo: la luna llena del 18-06-2027 sale junto al Illimani; las lunas nuevas que cita el proyecto.
c = datos.cielo(*LP, ojo, dt.datetime(2027, 6, 18, 22, 14, tzinfo=dt.timezone.utc))
assert c["luna"]["iluminacion_pct"] > 99 and abs(c["luna"]["acimut"]-az) < 3
for f, hh in (("07-01-2027", "16:24"), ("06-02-2027", "11:56"), ("08-03-2027", "05:29")):
    assert ficha(f=f, h=hh)["cuando"] and datos.cielo(*LP, ojo, ficha(f=f, h=hh)["cuando"])["luna"]["iluminacion_pct"] < .6, f
print(f"Cielo: el 18-06-2027 la luna llena sale a {abs(c['luna']['acimut']-az):.1f}° del Illimani.")

# 3. Brújula: 126° de brújula en La Paz son 116° verdaderos. El signo al revés daría 136°.
f = j.leer_ficha(BASE.format(f="18-06-2027", h="18:30", la=LP[0], lo=LP[1], r=126, s=0, i=0).replace("verdadero", "magnetico"))
t = acta.tomar_datos(f, terreno)
assert -10.5 < t["declinacion"] < -9.5 and abs(t["acimut"]-115.9) < .6, t["declinacion"]
print(f"Brújula: declinación {t['declinacion']:.1f}°; 126° magnéticos son {t['acimut']:.0f}° verdaderos.")

# 4. Proyección: ida y vuelta exactas, y las mismas medidas que el CAD de la P6.
pl = capas.Placa(116, 0, 10)
for x, y in ((0, 0), (10, -7), (-28, 39)):
    a, b = pl.rayos(x, y)
    assert np.allclose(pl.proyectar(float(a), float(b)), (x, y), atol=1e-6)
cad = (Path(j.AQUI).parent/"p6"/"p6.py").read_text()
leer = lambda n: eval(re.search(rf"^{n} = (.+?)(?:  +#.*)?$", cad, re.M).group(1))
assert (leer("DISTANCIA"), *leer("AREA")) == (capas.F, capas.ANCHO, capas.ALTO)
assert sorted((a, b, -d_, -c_) for a, b, c_, d_ in leer("MUESCAS")) == sorted(map(tuple, capas.MUESCAS))
print(f"Proyección: igual al CAD (55 mm, 60 × 80, muescas); con shift 10 el cuadro llega a {pl.campo_vertical()[1]:.1f}°.")

# 5. Ficha: acepta coma decimal y rechaza lo que no se entiende, diciendo qué es.
assert ficha(la="-16,5")["latitud"] == -16.5 and ficha(mas="exposicion: 1 h 2 min\n")["exposicion"] == 3720
falla("fecha: 1-1-2027\nhora: 10:00\n", "le falta: latitud, longitud, rumbo")
falla(BASE.format(f="2027-06-18", h="18:30", la=-16, lo=-68, r=0, s=0, i=0), "fecha y hora van así")
falla(BASE.format(f="18-06-2027", h="18:30", la=-16, lo=-68, r=0, s=12, i=0), "de 0 a 10 mm")
falla("color: azul", "no conozco `color`")
j.leer_ficha((j.AQUI/"ficha_ejemplo.txt").read_text())
print("Ficha: lee el ejemplo y rechaza fechas, campos y medidas imposibles con un mensaje claro.")

# 6. Donde falta terreno no se inventa: se borra un sector y ese tramo no se dibuja ni se afirma.
roto = datos.Terreno()
xs, _ = datos.tesela(*LP)
roto.e = roto.e.copy()
roto.e[:, int((xs-roto.x0)*256)+60:] = np.nan                               # sin nada al este, desde ~9 km
f = ficha(r=60)
t = acta.tomar_datos(f, roto)
pl = capas.Placa(t["acimut"], 0, 10)
lin, rot, huecos = capas.propuesta(pl, t, roto)
assert huecos and any("Falta terreno" in s for s in acta.texto(t, pl, roto, huecos))
assert not [1 for paso, pts in lin if paso == capas.PASO and len(pts) > 20], "dibujó horizonte donde falta terreno"
cerca = float(roto.horizonte(*LP, t["ojo"], [100], 100)[0][0])               # el cerro que sí se conoce
assert [roto.tapado(*LP, t["ojo"], 100, h) for h in (cerca-1, cerca+3, 60.0)] == [True, None, False]
t2 = acta.tomar_datos(ficha(), roto)
assert t2["luna"]["estado"] == "sin saber" and not any(c["nombre"] == "Illimani" for c in t2["cumbres"])
print("Sin terreno: no dibuja el tramo, lo dice en el acta y no afirma si un cerro tapa la luna.")

# 7. A cualquier hora y hacia cualquier lado: 60 tomas al azar, sin errores y sin nada encimado.
rng, fuera, peor = np.random.default_rng(7), 0, 9.0
for k in range(60):
    cuando = dt.datetime(2027, 1, 1)+dt.timedelta(minutes=int(rng.integers(0, 525600)))
    f = ficha(f=f"{cuando:%d-%m-%Y}", h=f"{cuando:%H:%M}", la=LP[0]+rng.uniform(-.1, .1), lo=LP[1]+rng.uniform(-.1, .1),
              r=int(rng.integers(0, 360)), s=int(rng.integers(0, 11)), i=int(rng.choice([0, 0, 0, 15, -30, -60])))
    t = acta.tomar_datos(f, terreno)
    pl = capas.Placa(t["acimut"], t["inclinacion"], t["shift"])
    lin, rot, huecos = capas.propuesta(pl, t, terreno)
    c = capas.componer(pl, lin, rot)
    acta.texto(t, pl, terreno, huecos)
    fuera += len(c["sin_lugar"])
    P = np.array(c["puntos"])
    cajas = [r[:4] for r in c["rotulos"]]
    for n, (x0, y0, x1, y1) in enumerate(cajas):
        dx = np.maximum(np.maximum(x0-P[:, 0], P[:, 0]-x1), 0)
        dy = np.maximum(np.maximum(y0-P[:, 1], P[:, 1]-y1), 0)
        peor = min(peor, float(np.hypot(dx, dy).min()))
        for (a0, b0, a1, b1) in cajas[n+1:]:
            assert not (x0 < a1 and a0 < x1 and y0 < b1 and b0 < y1), (k, "rótulos encimados")
assert peor > .17, peor
print(f"Rótulos: 60 tomas al azar sin errores ni encimes; el punto más cercano a un texto queda a {peor:.2f} mm; {fuera} rótulos sin lugar pasaron al pie.")

# 8. Las dos capas no se mezclan, comparten tamaño y registro, y la copia escaneada cae en su ventana.
Image.fromarray((np.indices((400, 300)).sum(0) % 256).astype(np.uint8)).save(tmp/"copia.png")
j.hacer(ficha(), terreno, tmp/"a", escaneo=tmp/"copia.png")
im = np.asarray(Image.open(tmp/"a"/"encima.png").convert("RGB")).astype(float)
eje = np.array(capas.VIOLETA, float)-capas.CERA
u = ((im-capas.CERA)@eje)/(eje@eje)
assert np.abs(im-capas.CERA-u[..., None]*eje).max() < 6, "la capa de encima tiene algo que no es cera ni violeta"
assert Image.open(tmp/"a"/"abajo.jpg").size == Image.open(tmp/"a"/"encima.png").size
Image.new("L", (400, 400)).save(tmp/"mala.png")
try:
    j.hacer(ficha(), terreno, tmp/"b", escaneo=tmp/"mala.png")
    raise SystemExit("aceptó un escaneo mal recortado")
except ValueError as e:
    assert "recórtalo" in str(e)
print("Capas: la de encima solo tiene cera y violeta; mismo tamaño que la de abajo; rechaza escaneos mal recortados.")

# 9. Escala: en el PDF rasterizado, las cruces están a 60 × 80 mm y la barra mide 50.
import vpype as vp  # noqa: E402
if shutil.which("pdftoppm"):
    subprocess.run(["pdftoppm", "-r", "600", "-gray", "-f", "1", "-l", "1", str(tmp/"a"/"propuesta_1a1.pdf"), str(tmp/"p")], check=True)
    g = np.asarray(Image.open(next(tmp.glob("p*.pgm")))) < 200
    mm = 600/25.4
    fila = g[round((40+capas.MARGEN[1]-3)*mm)]                               # corta los dos brazos verticales de arriba
    x = np.where(fila)[0]/mm
    col = g[:, round(((210-pl.ancho_hoja)/2+capas.MARGEN[0]-3)*mm)]
    y = np.where(col)[0]/mm
    y = y[(y > 45) & (y < 140)]
    barra = np.where(g[round(21.8*mm)])[0]/mm
    barra = barra[barra > 71]
    assert abs(x.max()-x.min()-60) < .4 and abs(y.max()-y.min()-80) < .4 and abs(barra.max()-barra.min()-50) < .1
    print(f"Escala: cruces a {x.max()-x.min():.1f} × {y.max()-y.min():.1f} mm y barra de {barra.max()-barra.min():.1f} mm en el A4.")
else:
    print("Escala: SIN COMPROBAR, falta pdftoppm.")
doc = vp.read_multilayer_svg(str(tmp/"a"/"propuesta_plotter.svg"), .1)
assert set(doc.layers) == {1, 2, 3} and max(abs(l[-1]-l[0]) for l in doc.layers[1]) < .5
print(f"Plotter: {len(doc.layers[1])} golpes de pluma, texto de un trazo y registro en tres capas.")

# 10. Litio: lee una batería de litio que se descarga y no confunde un enchufe con una batería.
b = tmp/"ps"/"BAT0"
b.mkdir(parents=True)
for k, v in dict(type="Battery", technology="Li-poly", status="Discharging", power_now="9100000").items():
    (b/k).write_text(v+"\n")
assert j.bateria(tmp/"ps") == ("Li-poly", 9.1) and j.bateria(tmp) is None
(b/"status").write_text("Charging\n")
assert j.bateria(tmp/"ps") is None
assert "Li-poly" in acta.linea_litio(dict(tipo="Li-poly", w=9.1, s=4), "") and "falta anotar" in acta.linea_litio(None, "")
print("Litio: el acta anota la batería que hizo el cálculo, o dice que falta.")
shutil.rmtree(tmp)
print("Capa de litio: todo en orden.")
