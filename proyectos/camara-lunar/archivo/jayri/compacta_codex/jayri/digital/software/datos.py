"""Jayri de litio · lo que la cámara sabe sin luz: el cielo, el terreno y dónde quedan la plata y el litio.

Todo se calcula sin red. El terreno sale de teselas de elevación guardadas en `terreno/`
(Terrain Tiles de Tilezen en AWS Open Data; en Bolivia la fuente es SRTM, de la NASA,
de dominio público). Para preparar otra zona, con red: python datos.py descargar LAT LON RADIO_KM
"""
import datetime as dt
import io
import math
import sys
import urllib.request
from pathlib import Path

import ephem
import numpy as np
from PIL import Image

TERRENO = Path(__file__).resolve().parent / "terreno"
ZOOM = 10
RADIO_TIERRA = 6371.0
REFRACCION = 0.13            # coeficiente de refracción terrestre habitual
HORA_BOLIVIA = dt.timezone(dt.timedelta(hours=-4), "BOT")

# Lugares que el acta nombra. Las cumbres se ajustan a la cota más alta del terreno cercano.
# Coordenadas: Wikipedia y mountain-forecast (ver investigacion/analogos.md).
CUMBRES = {
    "Illimani": (-16.6436, -67.7908),
    "Huayna Potosí": (-16.26, -68.15),
    "Chacaltaya": (-16.35, -68.13),
    "Mururata": (-16.50, -67.78),
}
ORIGENES = {   # de dónde vienen los dos materiales de la imagen
    "plata": ("el Cerro Rico de Potosí", (-19.6189, -65.7497)),
    "litio": ("el Salar de Uyuni", (-20.1338, -67.4891)),
}
RUMBOS = ["norte", "nor-noreste", "noreste", "este-noreste", "este", "este-sudeste", "sudeste",
          "sur-sudeste", "sur", "sur-sudoeste", "sudoeste", "oeste-sudoeste", "oeste",
          "oeste-noroeste", "noroeste", "nor-noroeste"]


def rumbo(acimut):
    return RUMBOS[int((acimut % 360) / 22.5 + .5) % 16]


# --- Geodesia esférica ----------------------------------------------------------------
def distancia_y_acimut(lat1, lon1, lat2, lon2):
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2 - lon1)
    a = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    d = 2*RADIO_TIERRA*math.asin(math.sqrt(a))
    az = math.degrees(math.atan2(math.sin(dl)*math.cos(p2),
                                 math.cos(p1)*math.sin(p2) - math.sin(p1)*math.cos(p2)*math.cos(dl)))
    return d, az % 360


def destino(lat, lon, acimut, km):
    """Punto a `km` en la dirección `acimut` (acepta arreglos de numpy)."""
    p1, l1 = np.radians(lat), np.radians(lon)
    a, d = np.radians(acimut), np.asarray(km)/RADIO_TIERRA
    p2 = np.arcsin(np.sin(p1)*np.cos(d) + np.cos(p1)*np.sin(d)*np.cos(a))
    l2 = l1 + np.arctan2(np.sin(a)*np.sin(d)*np.cos(p1), np.cos(d) - np.sin(p1)*np.sin(p2))
    return np.degrees(p2), np.degrees(l2)


# --- Terreno ------------------------------------------------------------------------------
def tesela(lat, lon, z=ZOOM):
    n = 2**z
    x = (np.asarray(lon) + 180)/360*n
    y = (1 - np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n
    return x, y


class Terreno:
    """Mosaico de las teselas guardadas. Elevación en metros por interpolación bilineal."""

    def __init__(self, carpeta=TERRENO, z=ZOOM, exigir_cobertura=False):
        self.exigir_cobertura = exigir_cobertura
        archivos = sorted((carpeta/str(z)).glob("*/*.png"))
        if not archivos:
            raise FileNotFoundError(f"no hay teselas en {carpeta/str(z)}: python datos.py descargar LAT LON KM")
        xs = sorted({int(a.parent.name) for a in archivos})
        ys = sorted({int(a.stem) for a in archivos})
        self.x0, self.y0, self.z = xs[0], ys[0], z
        self.e = np.full((256*(ys[-1]-ys[0]+1), 256*(xs[-1]-xs[0]+1)), np.nan)
        for a in archivos:
            x, y = int(a.parent.name), int(a.stem)
            rgb = np.asarray(Image.open(a).convert("RGB")).astype(float)
            self.e[(y-self.y0)*256:(y-self.y0+1)*256, (x-self.x0)*256:(x-self.x0+1)*256] = (
                rgb[..., 0]*256 + rgb[..., 1] + rgb[..., 2]/256 - 32768)

    def elevacion(self, lat, lon):
        x, y = tesela(lat, lon, self.z)
        c = (x - self.x0)*256 - .5
        f = (y - self.y0)*256 - .5
        c0, f0 = np.floor(c).astype(int), np.floor(f).astype(int)
        dentro = (c0 >= 0) & (f0 >= 0) & (c0 < self.e.shape[1]-1) & (f0 < self.e.shape[0]-1)
        c0, f0 = np.clip(c0, 0, self.e.shape[1]-2), np.clip(f0, 0, self.e.shape[0]-2)
        tc, tf = c - c0, f - f0
        e = self.e
        v = (e[f0, c0]*(1-tc)*(1-tf) + e[f0, c0+1]*tc*(1-tf) + e[f0+1, c0]*(1-tc)*tf + e[f0+1, c0+1]*tc*tf)
        return np.where(dentro, v, np.nan)

    def cumbre(self, lat, lon, radio_km=3.0):
        """Ajusta un nombre a la cota más alta dentro de `radio_km` (las coordenadas publicadas difieren)."""
        ang = np.radians(np.arange(0, 360, 6))
        r = np.linspace(0, radio_km, 16)
        A, R = np.meshgrid(np.degrees(ang), r)
        la, lo = destino(lat, lon, A, R)
        e = self.elevacion(la, lo)
        if self.exigir_cobertura and not np.isfinite(e).all():
            raise ValueError("DEM incompleto al localizar la cumbre")
        i = np.nanargmax(e)
        return float(la.flat[i]), float(lo.flat[i]), float(e.flat[i])

    def horizonte(self, lat, lon, ojo, acimuts, alcance_km=60.0):
        """Ángulo aparente del horizonte (grados) y distancia (km) del punto que lo forma, por acimut.

        Descuenta la curvatura de la Tierra con refracción: caída = d²/(2R)·(1−k).
        """
        d = np.concatenate([np.arange(.15, 3, .05), np.arange(3, alcance_km, .15)])
        A, D = np.meshgrid(np.asarray(acimuts, float), d, indexing="ij")
        la, lo = destino(lat, lon, A, D)
        h = self.elevacion(la, lo)
        if self.exigir_cobertura and not np.isfinite(h).all():
            raise ValueError("DEM incompleto al calcular el horizonte")
        caida = (D**2)/(2*RADIO_TIERRA)*(1-REFRACCION)*1000
        ang = np.degrees(np.arctan2(h - ojo - caida, D*1000))
        ang = np.where(np.isnan(ang), -90, ang)
        i = ang.argmax(axis=1)
        filas = np.arange(len(acimuts))
        return ang[filas, i], D[filas, i]


def descargar(lat, lon, radio_km, z=ZOOM, carpeta=TERRENO):
    la, lo = destino(lat, lon, np.array([0, 90, 180, 270]), radio_km)
    x, y = tesela(la, lo, z)
    for tx in range(int(x.min()), int(x.max())+1):
        for ty in range(int(y.min()), int(y.max())+1):
            ruta = carpeta/str(z)/str(tx)/f"{ty}.png"
            if ruta.exists():
                continue
            ruta.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"
            pedido = urllib.request.Request(url, headers={"User-Agent": "jayri/0.2"})
            ruta.write_bytes(urllib.request.urlopen(pedido, timeout=30).read())
            print("tesela", ruta.relative_to(carpeta))


# --- Cielo ----------------------------------------------------------------------------------
def nombre_de_fase(iluminacion, creciente):
    if iluminacion < 3:
        return "jayri (luna nueva)"
    if iluminacion > 97:
        return "urt'a (luna llena)"
    if 45 <= iluminacion <= 55:
        return "cuarto creciente" if creciente else "cuarto menguante"
    return "creciente" if creciente else "menguante"


def cielo(lat, lon, elevacion_m, cuando_utc):
    """Sol y luna en coordenadas horizontales, con la fase y el ángulo de fase."""
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation = str(lat), str(lon), elevacion_m
    obs.date = ephem.Date(cuando_utc.replace(tzinfo=None))
    obs.pressure = 0                      # sin refracción astronómica: el dibujo es geométrico
    sol, luna = ephem.Sun(obs), ephem.Moon(obs)
    previa = ephem.previous_new_moon(obs.date)
    edad = float(obs.date - previa)
    ilum = float(luna.phase)
    return {
        "sol": {"acimut": math.degrees(sol.az), "altura": math.degrees(sol.alt)},
        "luna": {"acimut": math.degrees(luna.az), "altura": math.degrees(luna.alt),
                 "iluminacion_pct": round(ilum, 1), "edad_dias": round(edad, 2),
                 "angulo_de_fase": math.degrees(math.acos(max(-1, min(1, 2*ilum/100 - 1)))),
                 "fase": nombre_de_fase(ilum, edad < 14.77),
                 "proxima_jayri": ephem.Date(ephem.next_new_moon(obs.date)).datetime().replace(tzinfo=dt.timezone.utc),
                 "proxima_urta": ephem.Date(ephem.next_full_moon(obs.date)).datetime().replace(tzinfo=dt.timezone.utc)},
    }


def vector(acimut, altura):
    """Unitario en ejes locales: x este, y norte, z arriba."""
    a, h = math.radians(acimut), math.radians(altura)
    return np.array([math.cos(h)*math.sin(a), math.cos(h)*math.cos(a), math.sin(h)])


def limbo_iluminado(luna, sol):
    """Dirección del borde iluminado de la luna en el plano del cielo: ángulo desde 'hacia arriba',
    positivo hacia la derecha (este en el cuadro), en grados."""
    m, s = vector(luna["acimut"], luna["altura"]), vector(sol["acimut"], sol["altura"])
    t = s - np.dot(s, m)*m
    arriba = np.array([0, 0, 1.0]) - m[2]*m
    if np.linalg.norm(arriba) < 1e-9:
        return 0.0
    arriba /= np.linalg.norm(arriba)
    derecha = np.cross(m, arriba)          # mirando hacia la luna: adelante × arriba = derecha
    return math.degrees(math.atan2(np.dot(t, derecha), np.dot(t, arriba)))


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "descargar":
        descargar(float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]))
    else:
        print(__doc__)
