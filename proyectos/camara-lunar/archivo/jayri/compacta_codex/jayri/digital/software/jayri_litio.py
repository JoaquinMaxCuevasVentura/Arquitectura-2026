"""Jayri de litio · cámara de dos capas.

Al disparar, la cámara guarda dos cosas que nunca mezcla:
  - lo hallado: lo que leen los doce fotodiodos del ojo (o, en una toma de plata, nada: el negativo
    lo pone Jayri P3);
  - la propuesta: lo que la máquina supone que hay ahí, calculado sin luz (terreno, cumbres, sol,
    luna, dónde quedan la plata y el litio), como dibujo punteado violeta.
La placa se arma después en el taller: abajo lo hallado, encima una capa opaca y el dibujo de la
máquina. La mano raspa.

Sin la cámara, con escenas de prueba:
    python jayri_litio.py --simular todas
En la Pi (sin probar todavía en hardware: ver jayri/digital/README.md):
    python3 jayri_litio.py --placa plata --shift 10
"""
import argparse
import base64
import datetime as dt
import io
import json
import math
import time
from pathlib import Path

import numpy as np

import acta
import capas
import datos

AQUI = Path(__file__).resolve().parent
MUESTRAS = AQUI.parent / "muestras"
VISOR = AQUI.parents[2] / "ensayos" / "06_esgrafiado" / "visor.html"
UTC = dt.timezone.utc

ESCENAS = {
    # nombre: (geometría, shift, fecha UTC, acimut, inclinación, alcance km, aire)
    "illimani": ("doce", 0, dt.datetime(2027, 6, 18, 22, 30, tzinfo=UTC), 116.0, 6.0, 60.0,
                 dict(temperatura=6.5, presion=652)),
    "illimani_plata": ("plata", 10, dt.datetime(2027, 6, 18, 22, 30, tzinfo=UTC), 116.0, 0.0, 60.0,
                       dict(temperatura=6.5, presion=652)),
    "illimani_termica": ("termica", 0, dt.datetime(2027, 6, 18, 22, 30, tzinfo=UTC), 116.0, 6.0, 60.0,
                         dict(temperatura=6.5, presion=652)),
    "plata_y_litio": ("doce", 0, dt.datetime(2026, 12, 8, 14, 0, tzinfo=UTC), 157.0, 3.0, 60.0,
                      dict(temperatura=14.0, presion=653)),
    "bajo_tierra": ("doce", 0, dt.datetime(2026, 12, 9, 4, 0, tzinfo=UTC), None, None, 60.0,
                    dict(temperatura=4.0, presion=651)),
}
LUGAR = (-16.4957, -68.1336)     # La Paz, centro (aproximado)
EXPOSICIONES = {"illimani_plata": 250}   # segundos de tapa quitada (en la P5 los mide un sensor Hall)


# --- El ojo de doce píxeles y los sensores (en la Pi) ---------------------------------------------
def leer_nmea(linea):
    """Posición de una frase GGA del GNSS: (lat, lon, altura) o None si no hay fijación."""
    campos = linea.strip().split(",")
    if not campos[0].endswith("GGA") or len(campos) < 10 or campos[6] in ("", "0"):
        return None
    def grados(valor, hemisferio, ancho):
        g = float(valor[:ancho]) + float(valor[ancho:])/60
        return -g if hemisferio in ("S", "W") else g
    if campos[3] not in ("N","S") or campos[5] not in ("E","W"):
        return None
    try:
        lat,lon,alt=grados(campos[2], campos[3], 2),grados(campos[4], campos[5], 3),float(campos[9])
    except ValueError:
        return None
    return (lat,lon,alt) if abs(lat)<=90 and abs(lon)<=180 and math.isfinite(alt) else None


class Sensores:
    """Hardware previsto (a comprar y probar): GNSS por UART, BNO055 (rumbo e inclinación),
    BME280 (aire), tres ADS1115 para los doce fotodiodos, INA219 (litio gastado) y el pomo."""

    def __init__(self):
        import board, busio, serial                       # noqa: E401  (solo en la Pi)
        import adafruit_bno055, adafruit_bme280.basic as bme
        i2c = busio.I2C(board.SCL, board.SDA)
        self.i2c = i2c
        self.mlx = None
        self.ojo = None
        from toma_p5 import opcional
        self.gnss = opcional(lambda: serial.Serial("/dev/serial0", 9600, timeout=1))
        self.imu = opcional(lambda: adafruit_bno055.BNO055_I2C(i2c))
        self.aire = opcional(lambda: bme.Adafruit_BME280_I2C(i2c))

    def posicion(self, espera_s=60):
        if self.gnss is None:
            raise OSError("GNSS ausente")
        self.gnss.reset_input_buffer()  # descarta fijaciones anteriores al disparo
        fin = time.monotonic() + espera_s
        while time.monotonic() < fin:
            p = leer_nmea(self.gnss.readline().decode("ascii", "ignore"))
            if p:
                return p
        raise TimeoutError("sin fijación GNSS: la cámara no sabe dónde está")

    def mirada(self):
        if self.imu is None:
            raise OSError("IMU ausente")
        rumbo, _, cabeceo = self.imu.euler          # grados; el montaje fija el signo del cabeceo
        return rumbo, -cabeceo

    def orientacion_p5(self):
        if self.imu is None:
            raise OSError("IMU ausente")
        rumbo, alabeo, cabeceo = self.imu.euler
        if not all(v is not None and math.isfinite(v) for v in (rumbo, alabeo, cabeceo)):
            raise ValueError("orientación incompleta")
        return rumbo,-cabeceo,alabeo

    def doce(self):
        if self.ojo is None:
            from adafruit_ads1x15 import ads1115, analog_in
            adcs = [ads1115.ADS1115(self.i2c, address=a) for a in (0x48, 0x49, 0x4A)]
            self.ojo = [analog_in.AnalogIn(adc, canal) for adc in adcs for canal in range(4)]
        return [canal.voltage for canal in self.ojo]

    def termica(self):
        """32 × 24 temperaturas del MLX90640 (adafruit-circuitpython-mlx90640), en °C."""
        import adafruit_mlx90640
        if self.mlx is None:
            self.mlx = adafruit_mlx90640.MLX90640(self.i2c)
            self.mlx.refresh_rate = adafruit_mlx90640.RefreshRate.REFRESH_2_HZ
        for intento in range(3):
            try:
                cuadro = [float("nan")]*768
                self.mlx.getFrame(cuadro)
                matriz = np.asarray(cuadro).reshape(24,32)
                if not np.isfinite(matriz).all(): raise ValueError("cuadro incompleto")
                return matriz
            except (ValueError, RuntimeError, OSError):
                if intento==2: raise


    def ambiente(self):
        if self.aire is None:
            raise OSError("BME280 ausente")
        aire = dict(temperatura=self.aire.temperature, presion=self.aire.pressure)
        if not all(map(math.isfinite, aire.values())):
            raise ValueError("lectura ambiental incompleta")
        return aire


# --- Una toma ---------------------------------------------------------------------------------------
def tomar(nombre, geometria, shift, cuando, acimut, inclinacion, alcance, aire, terreno, lugar=LUGAR,
          lecturas=None, salida=MUESTRAS, exposicion_s=None, origen="simulación", bitacora=None, termica_p5=None):
    if origen not in ("simulación", "medición", "dato de terceros"):
        raise ValueError("origen desconocido")
    if origen != "simulación" and (acimut is None or inclinacion is None or
            (geometria in ("doce","termica") and lecturas is None)):
        raise ValueError("faltan datos para esta toma")
    if acimut is None:            # "bajo tierra": mirar hacia el sol, que a esa hora está bajo los pies
        c = datos.cielo(*lugar, float(terreno.elevacion(*lugar)), cuando)
        acimut, inclinacion = c["sol"]["acimut"], c["sol"]["altura"]
    g = dict(capas.GEOMETRIAS[geometria], shift=shift)
    inc_placa = 0.0 if geometria == "plata" else inclinacion     # la de plata va a nivel: sube con el shift
    arriba = math.degrees(math.atan((g["alto"]/2 + g["shift"])/g["f"]))
    abajo_ = math.degrees(math.atan((-g["alto"]/2 + g["shift"])/g["f"]))
    campo = (2*math.degrees(math.atan(g["ancho"]/2/g["f"])), arriba - abajo_)
    t = acta.tomar_datos(*lugar, cuando, acimut, inc_placa, alcance, terreno, aire, numero=nombre,
                         campo=campo, centro_alt=inc_placa + (arriba + abajo_)/2)
    placa = capas.Placa(geometria, t["acimut"], inc_placa, shift)
    t["origen"] = origen
    t["instrumentacion"] = bitacora or {}
    t["exposicion_s"] = exposicion_s if exposicion_s is not None else (EXPOSICIONES.get(nombre) if origen=="simulación" else None)
    elementos = capas.trazos(placa, t, terreno)
    if geometria == "plata":
        elementos = [("punteada", el[1]) if el[0] == "rayada" else el for el in elementos]
    carpeta = salida / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    texto = acta.texto(t)
    (carpeta / "acta.txt").write_text("\n".join(texto) + "\n")
    (carpeta / "encima.svg").write_text(capas.svg(placa, elementos, t))
    capas.svg_plotter(placa, elementos, t, carpeta / "encima_plotter.svg")
    capas.pdf_estencil(placa, elementos, t, carpeta / "encima_estencil.pdf")
    if geometria == "plata":                 # cámara única (P5): la tira de 80 mm que sale por la ranura
        from lucida import escribir
        escribir(carpeta / "lucida.html", placa, elementos, origen, nombre)
        ojo = capas.Placa("termica_vertical", t["acimut"], inc_placa)
        T = capas.simular_termica(ojo,t,terreno) if origen=="simulación" and termica_p5 is None else termica_p5
        if T is not None:
            T = np.asarray(T,dtype=float)
            if T.shape!=(32,24) or not np.isfinite(T).all(): raise ValueError("térmica P5 inválida")
            t["colofon_termico"] = dict(origen=origen,forma=[32,24],unidad="°C",temperaturas=T.tolist())
        else:
            t["colofon_termico"] = None
        litio = None  # El balance de exposición ya está en el acta del colofón.
        im_tira = capas.tira(placa, elementos, t, hallado=(T > np.median(T)) if T is not None else None, litio=litio)
        im_tira.save(carpeta / "tira.png", optimize=True)
        (carpeta / "tira.bin").write_bytes(capas.escpos(im_tira))
        (carpeta / "tira-fcl.bin").write_bytes(capas.trama_fcl(im_tira))
    encima = capas.png_encima(placa, elementos, t)
    valores, crudos = None, None
    if geometria == "doce":
        valores = lecturas if lecturas is not None else capas.simular_doce(placa, t, terreno).ravel().tolist()
        crudos = valores
    elif geometria == "termica":
        temperaturas = np.asarray(lecturas if lecturas is not None else capas.simular_termica(placa, t, terreno))
        crudos = np.round(temperaturas, 1).ravel().tolist()
        bajo, alto = np.percentile(temperaturas, 1), np.percentile(temperaturas, 99)
        valores = np.clip((temperaturas - bajo)/max(alto - bajo, 1e-6), 0, 1).ravel().tolist()   # blanco es tibio
    abajo = capas.png_abajo(placa, valores)
    encima.save(carpeta / "encima.png", optimize=True)
    abajo.save(carpeta / "abajo.png", optimize=True)
    registro = {k: v for k, v in t.items() if k not in ("cuando_utc", "hora_local")}
    registro.update(cuando_utc=t["cuando_utc"].isoformat(), hora_local=t["hora_local"].isoformat(),
                    geometria=geometria, shift=placa.g["shift"],
                    hallado={geometria: crudos, "unidad": "°C" if geometria == "termica" else "relativa",
                             "simulado": lecturas is None} if crudos else {"negativo_de_plata": "lo pone Jayri P3"})
    registro["luna"] = {k: (v.isoformat() if isinstance(v, dt.datetime) else v) for k, v in t["luna"].items()}
    (carpeta / "toma.json").write_text(json.dumps(registro, indent=1, ensure_ascii=False, default=float))
    if VISOR.exists():
        visor_con_datos(carpeta / "esgrafiado.html", abajo, encima, texto, nombre)
    return carpeta, texto


def _dato_png(im, ancho=1100):
    if im.width > ancho:
        im = im.resize((ancho, round(im.height*ancho/im.width)))
    b = io.BytesIO()
    im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def visor_con_datos(ruta, abajo, encima, texto, nombre):
    """Copia el visor de esgrafiado con las dos capas adentro: abre con doble clic, sin servidor."""
    datos_visor = dict(nombre=nombre, abajo=_dato_png(abajo), encima=_dato_png(encima), acta=texto)
    html = VISOR.read_text().replace("const DATOS = null;", "const DATOS = " + json.dumps(datos_visor) + ";")
    ruta.write_text(html)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--simular", nargs="?", const="todas", help="escena de prueba o 'todas'")
    ap.add_argument("--placa", choices=list(capas.GEOMETRIAS), default="doce")
    ap.add_argument("--shift", type=float, help="Altura que se leyó en la regla, mm")
    ap.add_argument("--declinacion", type=float, help="Declinación magnética del lugar y fecha en grados, este positivo")
    ap.add_argument("--alcance", type=float, default=60.0)
    ap.add_argument("--salida", type=Path, help="Carpeta de las tomas")
    ap.add_argument("--impresora",type=Path,help="Dispositivo de caracteres de la impresora")
    ap.add_argument("--protocolo",choices=("fcl","escpos"),default="fcl")
    ap.add_argument("--fin-imprenta",choices=("pulsador","busy"),default="pulsador",
                    help="Confirmación manual al salir la tira o señal física en BCM 22")
    ap.add_argument("--shunt-bateria",type=float,default=.02,help="Resistencia instalada, ohmios")
    ap.add_argument("--shunt-imprenta",type=float,default=.02,help="Resistencia instalada, ohmios")
    a = ap.parse_args()
    if not a.simular and a.placa == "plata":
        import toma_p5
        toma_p5.correr(a.shift, a.alcance, a.salida or Path.home() / "jayri_placas", a.impresora,
                      a.shunt_bateria, a.shunt_imprenta, a.declinacion, a.protocolo, a.fin_imprenta)
        return
    terreno = datos.Terreno()
    if a.simular:
        for nombre in (ESCENAS if a.simular == "todas" else [a.simular]):
            carpeta, texto = tomar(nombre, *ESCENAS[nombre], terreno, salida=a.salida or MUESTRAS)
            print(f"== {nombre} -> {carpeta}")
            print("\n".join(texto))
        return
    s = Sensores()
    from gpiozero import Button
    pomo = Button(17, pull_up=True)
    print("Jayri de litio lista: apretar el pomo para tomar.")
    while True:
        pomo.wait_for_press()
        lat, lon, _ = s.posicion()
        az, inc = s.mirada()
        lecturas = s.doce() if a.placa == "doce" else (s.termica() if a.placa == "termica" else None)
        if a.placa == "doce":
            m = max(lecturas) or 1
            lecturas = [v/m for v in lecturas]
        nombre = dt.datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
        tomar(nombre, a.placa, a.shift or 0, dt.datetime.now(UTC), az, inc, a.alcance, s.ambiente(), terreno,
              (lat, lon), lecturas, salida=a.salida or Path.home() / "jayri_placas", origen="medición")
        pomo.wait_for_release()


if __name__ == "__main__":
    main()
