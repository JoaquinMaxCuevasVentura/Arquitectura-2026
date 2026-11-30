"""Pruebas de Jayri de litio sin hardware. Uso: python probar_litio.py"""
import datetime as dt

import numpy as np

import acta
import capas
import datos
import jayri_litio

UTC = dt.timezone.utc
terreno = datos.Terreno()
lat, lon = jayri_litio.LUGAR
ojo = float(terreno.elevacion(lat, lon)) + 1.5

# 1. El terreno: desde el centro de La Paz el Illimani forma el horizonte a ~41 km y ~3,6°;
#    el Huayna Potosí queda tapado por el borde de El Alto.
la, lo, cota = terreno.cumbre(*datos.CUMBRES["Illimani"])
km, az = datos.distancia_y_acimut(lat, lon, la, lo)
ang, dist = terreno.horizonte(lat, lon, ojo, [az])
assert 39 < km < 43 and 6300 < cota < 6450 and abs(dist[0] - km) < 1 and 3 < ang[0] < 4.5, (km, cota, dist, ang)
la, lo, _ = terreno.cumbre(*datos.CUMBRES["Huayna Potosí"])
_, az_h = datos.distancia_y_acimut(lat, lon, la, lo)
assert terreno.horizonte(lat, lon, ojo, [az_h])[1][0] < 5
print(f"Terreno: Illimani a {km:.1f} km y {ang[0]:.2f}°; el Huayna Potosí queda detrás del borde de El Alto.")

# 2. La luna llena del 18-06-2027 sale junto al Illimani.
c = datos.cielo(lat, lon, ojo, dt.datetime(2027, 6, 18, 22, 14, tzinfo=UTC))
assert c["luna"]["iluminacion_pct"] > 99 and abs(c["luna"]["acimut"] - az) < 3
print(f"Luna del 18-06-2027 a las 18:14: acimut {c['luna']['acimut']:.1f}° (Illimani {az:.1f}°).")

# 3. La proyección y su inversa coinciden en las dos geometrías (las capas registran).
for nombre, shift in (("plata", 10.0), ("doce", 0.0)):
    placa = capas.Placa(nombre, 116.0, 0.0 if nombre == "plata" else 6.0, shift)
    for x, y in ((0, 0), (10, -7), (-8, 5)):
        x2, y2 = placa.proyectar(*placa.direccion(x, y))
        assert abs(x2 - x) < 1e-6 and abs(y2 - y) < 1e-6
plata = capas.Placa("plata", 0.0, 0.0, 10.0)
borde = np.degrees(np.arctan((40 + 10)/55))
assert abs(plata.direccion(0, 40)[1] - borde) < 1e-6
print(f"Proyección: ida y vuelta exactas; con shift +10 el borde de arriba ve {borde:.1f}°, como el P3.")

# 4. Las capas no se mezclan: la de encima no tiene grises de la de abajo y comparten el registro.
carpeta, _ = jayri_litio.tomar("prueba", "doce", 0, dt.datetime(2027, 6, 18, 22, 30, tzinfo=UTC), 116.0, 6.0,
                               60.0, None, terreno, salida=jayri_litio.AQUI / "_prueba")
from PIL import Image  # noqa: E402
encima = np.asarray(Image.open(carpeta / "encima.png").convert("RGB")).astype(int)
fondo = np.array(capas.CAPAS_OPACAS["cera"])
violeta = np.array(capas.VIOLETA)
d_fondo = np.abs(encima - fondo).sum(-1)
d_violeta = np.abs(encima - violeta).sum(-1)
assert (np.minimum(d_fondo, d_violeta) < 200).mean() > .999, "la capa de encima tiene algo que no es cera ni violeta"
abajo = Image.open(carpeta / "abajo.png")
assert abajo.size == Image.open(carpeta / "encima.png").size
print("Capas: la de encima es solo cera y tinta violeta; las dos tienen el mismo tamaño y registro.")

# 5. El GNSS: una frase GGA de La Paz.
p = jayri_litio.leer_nmea("$GNGGA,223000.00,1629.742,S,06808.016,W,1,08,1.1,3647.0,M,,M,,*00")
assert abs(p[0] + 16.4957) < 1e-3 and abs(p[1] + 68.1336) < 1e-3 and p[2] == 3647.0
assert jayri_litio.leer_nmea("$GNGGA,223000.00,,,,,0,00,,,M,,M,,*00") is None
print("GNSS: lee la posición y no inventa una sin fijación.")

import shutil  # noqa: E402
shutil.rmtree(jayri_litio.AQUI / "_prueba")
print("Jayri de litio: todo en orden.")
