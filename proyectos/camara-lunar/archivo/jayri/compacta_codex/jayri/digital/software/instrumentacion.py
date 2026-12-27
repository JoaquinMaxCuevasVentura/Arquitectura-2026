"""Medición P5. Tiempo monótono en s, corriente en A, tensión en V."""

from bisect import bisect_left, bisect_right
from collections import deque
import csv
from math import isfinite
from threading import Event, Lock, Thread
import time

ALCANCES = (3, 10, 30, 60, 100)
HUECO_MAX = 0.5


def limite_hall(eventos):
    """Exige pasar por tapada antes de abrir. Ignora niveles duplicados y cierres iniciales."""
    armada = False
    apertura = None
    for tapada, t, utc, alcance in eventos:
        if tapada:
            if apertura is not None:
                yield apertura, (t, utc)
                apertura = None
            armada = True
        elif armada and apertura is None:
            apertura = (t, utc, alcance)
            armada = False


def leer_shunt(ina, resistencia, lado_fuente=False):
    if ina is None:
        raise OSError("INA ausente")
    vsh = ina.shunt_voltage  # La biblioteca de Adafruit devuelve voltios.
    v = ina.bus_voltage
    if not all(map(isfinite, (v, vsh, resistencia))) or resistencia <= 0 or abs(vsh) >= 0.32 or v < 0:
        raise ValueError("muestra fuera del rango del shunt")
    return v + (vsh if lado_fuente else 0), vsh / resistencia


def integrar(filas, inicio, fin):
    """Recorta e interpola los bordes. Una discontinuidad invalida todo el intervalo."""
    falta = dict(estado="sin medir", mAh=None, Wh=None)
    tiempos = [t for t, _ in filas]
    i = bisect_right(tiempos, inicio) - 1
    j = bisect_left(tiempos, fin)
    if i < 0 or j >= len(filas) or fin <= inicio:
        return falta
    carga, energia, pico = 0.0, 0.0, 0.0
    for (t0, a), (t1, b) in zip(filas[i:j], filas[i + 1 : j + 1]):
        dt = t1 - t0
        if not 0 < dt <= HUECO_MAX or a is None or b is None:
            return falta
        vi, ii = a
        vf, ifin = b
        if not all(map(isfinite, (vi, ii, vf, ifin))):
            return falta
        desde, hasta = max(t0, inicio), min(t1, fin)
        k = ((desde + hasta) / 2 - t0) / dt
        carga += (ii + (ifin - ii) * k) * (hasta - desde)
        energia += (vi * ii + (vf * ifin - vi * ii) * k) * (hasta - desde)
        pico = max(pico, ii, ifin)
    return dict(
        estado="integrado", mAh=carga / 3.6, Wh=energia / 3600, pico_muestreado_A=pico, muestras=j - i + 1
    )


class Muestreo:
    """Canales en paralelo lógico. Un fallo de imprenta no borra la medición de batería."""

    def __init__(self, lectores):
        self.lectores = lectores
        self.filas = {n: deque(maxlen=32) for n in lectores}
        self.lock = Lock()
        self.primera = Event()
        self.parar = Event()
        self.hilo = Thread(target=self._bucle, daemon=True)
        self.hilo.start()

    def _bucle(self):
        while not self.parar.is_set():
            for n, leer in self.lectores.items():
                try:
                    valor = leer()
                except (OSError, ValueError, RuntimeError):
                    valor = None
                with self.lock:
                    self.filas[n].append((time.monotonic(), valor))
            self.primera.set()
            self.parar.wait(0.05)

    def iniciar(self):
        # Hasta abrir la tapa sólo hacen falta las muestras recientes.
        with self.lock:
            self.filas = {n: list(cola) for n, cola in self.filas.items()}

    def intervalo(self, canal, t0, t1):
        with self.lock:
            filas = list(self.filas[canal])
        return integrar(filas, t0, t1)

    def guardar(self, ruta, inicio):
        with self.lock:
            canales = {n: list(filas) for n, filas in self.filas.items()}
        with ruta.open("w", newline="", encoding="utf-8") as f:
            out = csv.writer(f)
            out.writerow(("origen", "canal", "s_desde_apertura", "V", "A"))
            for n, filas in canales.items():
                for t, lectura in filas:
                    v, a = lectura if lectura is not None else ("", "")
                    out.writerow(("medición", n, t - inicio, v, a))

    def cerrar(self):
        self.parar.set()
        self.hilo.join()
