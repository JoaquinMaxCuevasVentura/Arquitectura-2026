"""Jayri L1 · captura en la Raspberry Pi.

Sin pantalla ni menús. El pomo de arriba dispara y el LED avisa.
  - Toque corto: toma de ESCENA.
  - Toque largo (2 s o más): la próxima toma es la PSF de la placa (calibración), por ejemplo
    la luna llena sola en el cuadro. El LED parpadea mientras espera.

Cada toma guarda el RAW (DNG), una vista JPG y un JSON con lo que la regla del proyecto exige:
el número de la placa, la distancia máscara–sensor, la fecha y la fase de la luna. Sin esos
datos, `reconstruir_toma.py` no reconstruye.

En la Pi:   python3 jayri_captura.py --placa 03 --distancia 2.0
Sin la Pi:  python3 jayri_captura.py --simular --placa 03 --tomas escena psf   (prueba el flujo)

Requiere en la Pi: picamera2, gpiozero y ephem (sudo apt install python3-picamera2 python3-gpiozero;
pip install ephem). Pines: pulsador en GPIO 17 contra GND, LED en GPIO 27 con resistencia.
"""
import argparse
import datetime as dt
import json
import time
from pathlib import Path

import ephem

PIN_PULSADOR = 17
PIN_LED = 27
TOQUE_LARGO_S = 2.0


def luna(cuando_utc):
    """Fase de la luna para el registro: iluminación, edad y nombre en aymara del momento."""
    fecha = ephem.Date(cuando_utc)
    m = ephem.Moon(fecha)
    previa = ephem.previous_new_moon(fecha)
    proxima_llena = ephem.next_full_moon(fecha)
    edad = float(fecha - previa)
    iluminacion = round(float(m.phase), 1)
    if iluminacion < 3:
        nombre = "jayri (luna nueva)"
    elif iluminacion > 97:
        nombre = "urt'a (luna llena)"
    elif edad < 14.77:
        nombre = "creciente"
    else:
        nombre = "menguante"
    return {"iluminacion_pct": iluminacion, "edad_dias": round(edad, 2), "fase": nombre,
            "ultima_luna_nueva_utc": ephem.Date(previa).datetime().isoformat(timespec="minutes"),
            "proxima_luna_llena_utc": ephem.Date(proxima_llena).datetime().isoformat(timespec="minutes")}


def registro(modo, placa, distancia, metadatos, cuando_utc):
    datos = {"camara": "Jayri L1", "modo": modo, "placa": placa, "distancia_mascara_mm": distancia,
             "fecha_utc": cuando_utc.isoformat(timespec="seconds"), "luna": luna(cuando_utc),
             "exposicion": metadatos}
    if modo == "psf" and datos["luna"]["iluminacion_pct"] < 95:
        datos["aviso"] = "PSF fuera de la luna llena: sirve, pero la fuente no es la luna."
    return datos


class Simulador:
    """Reemplaza cámara, pulsador y LED para probar el flujo en cualquier computadora."""

    def __init__(self, carpeta):
        import numpy as np
        self.np, self.carpeta = np, carpeta

    def capturar(self, base, modo):
        rng = self.np.random.default_rng(len(str(base)))
        cuadro = rng.normal(200 if modo == "escena" else 20, 10, (760, 1014)).clip(0, 4095).astype("uint16")
        if modo == "psf":
            cuadro[370:390, 497:517] = 3900
        self.np.save(base.with_suffix(".npy"), cuadro)
        return {"archivo": base.with_suffix(".npy").name, "tiempo_s": 1/60, "ganancia": 1.0, "simulado": True}

    def led(self, veces=1):
        print(f"[LED] {'·' * veces}")


class Camara:
    def __init__(self):
        from picamera2 import Picamera2
        from gpiozero import Button, LED
        self.cam = Picamera2()
        self.cam.configure(self.cam.create_still_configuration(raw={}, display=None))
        self.cam.start()
        self.boton = Button(PIN_PULSADOR, pull_up=True, hold_time=TOQUE_LARGO_S)
        self.luz = LED(PIN_LED)

    def capturar(self, base, modo):
        pedido = self.cam.capture_request()
        pedido.save_dng(str(base.with_suffix(".dng")))
        pedido.save("main", str(base.with_suffix(".jpg")))
        meta = pedido.get_metadata()
        pedido.release()
        return {"archivo": base.with_suffix(".dng").name, "tiempo_s": meta.get("ExposureTime", 0)/1e6,
                "ganancia": meta.get("AnalogueGain"), "temperatura_sensor": meta.get("SensorTemperature")}

    def led(self, veces=1):
        for _ in range(veces):
            self.luz.on(); time.sleep(.12); self.luz.off(); time.sleep(.12)


def tomar(dispositivo, carpeta, modo, placa, distancia):
    cuando = dt.datetime.now(dt.timezone.utc)
    base = carpeta / f"{cuando:%Y%m%d-%H%M%S}_placa{placa}_{modo}"
    meta = dispositivo.capturar(base, modo)
    datos = registro(modo, placa, distancia, meta, cuando)
    base.with_suffix(".json").write_text(json.dumps(datos, indent=1, ensure_ascii=False))
    dispositivo.led(1 if modo == "escena" else 3)
    print(f"{modo}: {meta['archivo']} · luna {datos['luna']['fase']} ({datos['luna']['iluminacion_pct']} %)")
    return base.with_suffix(".json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--placa", required=True, help="número de la placa montada en el cartucho")
    ap.add_argument("--distancia", type=float, default=2.0, help="distancia máscara–sensor en mm")
    ap.add_argument("--carpeta", default="~/jayri_tomas")
    ap.add_argument("--simular", action="store_true", help="probar sin la Pi")
    ap.add_argument("--tomas", nargs="*", default=["escena"], help="con --simular: secuencia de modos")
    a = ap.parse_args()
    carpeta = Path(a.carpeta).expanduser()
    carpeta.mkdir(parents=True, exist_ok=True)
    if a.simular:
        d = Simulador(carpeta)
        for modo in a.tomas:
            tomar(d, carpeta, modo, a.placa, a.distancia)
            time.sleep(1.05)
        return
    d = Camara()
    estado = {"psf": False, "armando": False}

    def largo():                      # se mantuvo apretado: preparar la PSF, sin disparar
        estado["armando"] = True
        d.led(5)

    def suelto():
        if estado["armando"]:         # este soltar cierra el toque largo
            estado["armando"], estado["psf"] = False, True
            return
        tomar(d, carpeta, "psf" if estado["psf"] else "escena", a.placa, a.distancia)
        estado["psf"] = False

    d.boton.when_held = largo
    d.boton.when_released = suelto
    d.led(2)
    print("Jayri L1 lista. Toque corto: escena. Toque largo: la próxima toma es la PSF.")
    from signal import pause
    pause()


if __name__ == "__main__":
    main()
