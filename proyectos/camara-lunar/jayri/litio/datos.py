"""Jayri, capa de litio · lo que se puede saber de un lugar sin luz: cielo, terreno y brújula.

Se calcula sin red. El terreno sale de las teselas guardadas en `terreno/` (Terrain Tiles de Tilezen en AWS
Open Data; en Bolivia la fuente es SRTM, de la NASA, de dominio público), redondeadas al metro.
Para preparar otra zona, con red:   python datos.py descargar LATITUD LONGITUD RADIO_KM

Regla: donde falta terreno no se supone nada. Las funciones devuelven también hasta dónde se supo.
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

TERRENO = Path(__file__).resolve().parent/"terreno"
ZOOM = 10
RADIO_TIERRA = 6371.0
REFRACCION = 0.13                # coeficiente de refracción terrestre habitual
TECHO = 6600.0                   # nada en Bolivia pasa de esta cota (el Sajama tiene 6.542 m)
HORA_BOLIVIA = dt.timezone(dt.timedelta(hours=-4), "BOT")

# Coordenadas aproximadas: `Terreno.cumbre` las corrige a la cota más alta del terreno cercano.
CUMBRES = {
    "Illimani": (-16.6436, -67.7908), "Huayna Potosí": (-16.26, -68.15), "Chacaltaya": (-16.35, -68.13),
    "Mururata": (-16.5250, -67.8200), "Illampu": (-15.8167, -68.5344), "Condoriri": (-16.185, -68.24),
}
ORIGENES = {"plata": ("Cerro Rico", (-19.6189, -65.7497)), "litio": ("Salar de Uyuni", (-20.1338, -67.4891))}
RUMBOS = ["norte", "nor-noreste", "noreste", "este-noreste", "este", "este-sudeste", "sudeste", "sur-sudeste",
          "sur", "sur-sudoeste", "sudoeste", "oeste-sudoeste", "oeste", "oeste-noroeste", "noroeste", "nor-noroeste"]


def rumbo(acimut):
    return RUMBOS[int((acimut % 360)/22.5+.5) % 16]


def declinacion(lat, lon, altura_m, cuando):
    """Declinación magnética en grados, positiva al este (Modelo Magnético Mundial 2025, vale hasta 2029)."""
    try:
        from pygeomag import GeoMag
    except ImportError:
        raise RuntimeError("falta pygeomag (pip install pygeomag), o escribe `declinacion:` en la ficha") from None
    if not 2025 <= cuando.year < 2030:
        raise RuntimeError("el modelo magnético guardado vale de 2025 a 2029: escribe `declinacion:` en la ficha")
    t = cuando.year + (cuando.timetuple().tm_yday-1)/365.25
    return float(GeoMag(coefficients_file="wmm/WMM_2025.COF").calculate(glat=lat, glon=lon, alt=altura_m/1000, time=t).d)


# --- Geodesia esférica -------------------------------------------------------------------------------
def distancia_y_acimut(lat1, lon1, lat2, lon2):
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2-lon1)
    a = math.sin((p2-p1)/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dl/2)**2
    az = math.degrees(math.atan2(math.sin(dl)*math.cos(p2),
                                 math.cos(p1)*math.sin(p2) - math.sin(p1)*math.cos(p2)*math.cos(dl)))
    return 2*RADIO_TIERRA*math.asin(math.sqrt(a)), az % 360


def destino(lat, lon, acimut, km):
    p1, l1 = np.radians(lat), np.radians(lon)
    a, d = np.radians(acimut), np.asarray(km)/RADIO_TIERRA
    p2 = np.arcsin(np.sin(p1)*np.cos(d) + np.cos(p1)*np.sin(d)*np.cos(a))
    return np.degrees(p2), np.degrees(l1 + np.arctan2(np.sin(a)*np.sin(d)*np.cos(p1), np.cos(d)-np.sin(p1)*np.sin(p2)))


def caida(km):
    """Metros que baja el terreno por la curvatura de la Tierra, descontando la refracción."""
    return np.asarray(km)**2/(2*RADIO_TIERRA)*(1-REFRACCION)*1000


# --- Terreno -----------------------------------------------------------------------------------------
def tesela(lat, lon, z=ZOOM):
    n = 2**z
    return (np.asarray(lon)+180)/360*n, (1-np.arcsinh(np.tan(np.radians(lat)))/math.pi)/2*n


class Terreno:
    def __init__(self, carpeta=TERRENO, z=ZOOM):
        archivos = sorted((carpeta/str(z)).glob("*/*.png"))
        if not archivos:
            raise FileNotFoundError(f"no hay terreno en {carpeta}: python datos.py descargar LAT LON KM")
        xs, ys = sorted({int(a.parent.name) for a in archivos}), sorted({int(a.stem) for a in archivos})
        self.x0, self.y0, self.z = xs[0], ys[0], z
        self.e = np.full((256*(ys[-1]-ys[0]+1), 256*(xs[-1]-xs[0]+1)), np.nan)
        for a in archivos:
            x, y = int(a.parent.name)-self.x0, int(a.stem)-self.y0
            rgb = np.asarray(Image.open(a).convert("RGB")).astype(float)
            self.e[y*256:(y+1)*256, x*256:(x+1)*256] = rgb[..., 0]*256 + rgb[..., 1] + rgb[..., 2]/256 - 32768

    def elevacion(self, lat, lon):
        """Metros, o NaN donde no hay terreno guardado."""
        x, y = tesela(lat, lon, self.z)
        c, f = (x-self.x0)*256-.5, (y-self.y0)*256-.5
        c0, f0 = np.floor(c).astype(int), np.floor(f).astype(int)
        e = self.e
        dentro = (c0 >= 0) & (f0 >= 0) & (c0 < e.shape[1]-1) & (f0 < e.shape[0]-1)
        c0, f0 = np.clip(c0, 0, e.shape[1]-2), np.clip(f0, 0, e.shape[0]-2)
        tc, tf = c-c0, f-f0
        v = e[f0, c0]*(1-tc)*(1-tf) + e[f0, c0+1]*tc*(1-tf) + e[f0+1, c0]*(1-tc)*tf + e[f0+1, c0+1]*tc*tf
        return np.where(dentro, v, np.nan)

    def cumbre(self, lat, lon, radio_km=3.0):
        """(lat, lon, cota) del punto más alto cerca de esas coordenadas, o None si no hay terreno."""
        A, R = np.meshgrid(np.arange(0, 360, 6), np.linspace(0, radio_km, 16))
        la, lo = destino(lat, lon, A, R)
        e = self.elevacion(la, lo)
        if np.isnan(e).any():
            return None
        i = e.argmax()
        return float(la.flat[i]), float(lo.flat[i]), float(e.flat[i])

    def perfil(self, lat, lon, ojo, acimuts, alcance_km):
        """Ángulo aparente del terreno (NaN donde falta) por acimut y distancia, con las distancias en km."""
        d = np.concatenate([np.arange(.15, 3, .05), np.arange(3, alcance_km+.01, .15)])
        A, D = np.meshgrid(np.asarray(acimuts, float), d, indexing="ij")
        la, lo = destino(lat, lon, A, D)
        h = self.elevacion(la, lo)
        return np.degrees(np.arctan2(h-ojo-caida(D), D*1000)), d, h

    def horizonte(self, lat, lon, ojo, acimuts, alcance_km=100.0):
        """(ángulo, km del punto que lo forma, km hasta donde hubo terreno) para cada acimut.

        El ángulo solo considera lo que se conoce. Si el tercer valor es menor que el alcance, más allá
        puede haber algo más alto, y quien lo use tiene que decirlo."""
        ang, d, _ = self.perfil(lat, lon, ojo, acimuts, alcance_km)
        falta = np.isnan(ang)
        filas = np.arange(ang.shape[0])
        hasta = np.where(falta.any(1), np.concatenate([[0], d])[falta.argmax(1)], d[-1])
        ang[np.maximum.accumulate(falta, axis=1)] = -90                # nada se cree detrás del primer hueco
        i = ang.argmax(axis=1)
        return ang[filas, i], d[i], hasta

    def tapado(self, lat, lon, ojo, acimut, altura, alcance_km=100.0):
        """¿Un cerro tapa algo lejano (un astro) a esa altura? True, False o None si falta terreno para saberlo."""
        ang, _, hasta = (float(v[0]) for v in self.horizonte(lat, lon, ojo, [acimut], alcance_km))
        if altura < ang:
            return True
        if hasta < alcance_km-.2:
            peor = math.degrees(math.atan2(TECHO-ojo-float(caida(hasta)), max(hasta, .15)*1000))
            if altura < peor:
                return None
        return False


def descargar(lat, lon, radio_km, z=ZOOM, carpeta=TERRENO):
    x, y = tesela(*destino(lat, lon, np.array([0, 90, 180, 270]), radio_km), z)
    for tx in range(int(x.min()), int(x.max())+1):
        for ty in range(int(y.min()), int(y.max())+1):
            ruta = carpeta/str(z)/str(tx)/f"{ty}.png"
            if ruta.exists():
                continue
            ruta.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"
            crudo = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "jayri/1"}), timeout=60).read()
            a = np.asarray(Image.open(io.BytesIO(crudo)).convert("RGB")).astype(float)
            m = np.round(a[..., 0]*256 + a[..., 1] + a[..., 2]/256).astype(int)
            Image.fromarray(np.dstack([m//256, m % 256, 0*m]).astype(np.uint8)).save(ruta, optimize=True)
            print("terreno", ruta.relative_to(carpeta))


# --- Cielo --------------------------------------------------------------------------------------------
def nombre_de_fase(iluminacion, creciente):
    if iluminacion < 3:
        return "jayri, luna nueva"
    if iluminacion > 97:
        return "urt'a, luna llena"
    if 45 <= iluminacion <= 55:
        return "cuarto creciente" if creciente else "cuarto menguante"
    return "luna creciente" if creciente else "luna menguante"


def cielo(lat, lon, elevacion_m, cuando_utc):
    """Sol y luna en coordenadas horizontales, sin refracción atmosférica (el dibujo es geométrico)."""
    obs = ephem.Observer()
    obs.lat, obs.lon, obs.elevation, obs.pressure = str(lat), str(lon), elevacion_m, 0
    obs.date = ephem.Date(cuando_utc.replace(tzinfo=None))
    sol, luna = ephem.Sun(obs), ephem.Moon(obs)
    edad, ilum = float(obs.date-ephem.previous_new_moon(obs.date)), float(luna.phase)
    return {
        "sol": dict(acimut=math.degrees(sol.az), altura=math.degrees(sol.alt)),
        "luna": dict(acimut=math.degrees(luna.az), altura=math.degrees(luna.alt), iluminacion_pct=round(ilum, 1),
                     edad_dias=round(edad, 2), fase=nombre_de_fase(ilum, edad < 14.77),
                     angulo_de_fase=math.degrees(math.acos(max(-1, min(1, 2*ilum/100-1))))),
    }


def vector(acimut, altura):
    """Unitario en ejes locales: x este, y norte, z arriba."""
    a, h = math.radians(acimut), math.radians(altura)
    return np.array([math.cos(h)*math.sin(a), math.cos(h)*math.cos(a), math.sin(h)])


def limbo_iluminado(luna, sol):
    """Hacia dónde mira el borde iluminado de la luna: grados desde arriba, positivos hacia la derecha."""
    m, s = vector(luna["acimut"], luna["altura"]), vector(sol["acimut"], sol["altura"])
    t, arriba = s-np.dot(s, m)*m, np.array([0, 0, 1.0])-m[2]*m
    if np.linalg.norm(arriba) < 1e-9:
        return 0.0
    arriba /= np.linalg.norm(arriba)
    return math.degrees(math.atan2(np.dot(t, np.cross(m, arriba)), np.dot(t, arriba)))


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "descargar":
        descargar(*map(float, sys.argv[2:]))
    else:
        print(__doc__)
