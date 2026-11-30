"""Pruebas con señales sintéticas. Los archivos temporales nunca son capturas de campo."""

import csv
import datetime as dt
import json
import time
from math import isclose
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image

import capas
import datos
import instrumentacion as i
import jayri_litio
import toma_p5


def ciclo_en_banco(raiz, sensores):
    """Ejecuta un ciclo completo con entradas de prueba; detiene el servicio al rearmar."""

    class Pulsos:
        def put(self, evento):
            self.eventos = iter((True, False, True))

        def get(self):
            tapada = next(self.eventos)
            return tapada, time.monotonic(), dt.datetime.now(dt.timezone.utc), 30

    class GPIO:
        entradas = iter((True,))

        def __init__(self, *args, **kwargs):
            pass

        @property
        def is_pressed(self):
            if not next(self.entradas, None):
                raise KeyboardInterrupt
            return True

        def close(self):
            pass

    ina = SimpleNamespace(INA219=lambda i2c, addr: SimpleNamespace(bus_voltage=7.2, shunt_voltage=0.01))
    with patch.dict(
        sys.modules, gpiozero=SimpleNamespace(Button=GPIO, RotaryEncoder=GPIO), adafruit_ina219=ina
    ), patch.object(toma_p5, "Queue", Pulsos), patch.object(
        jayri_litio, "Sensores", return_value=sensores
    ):
        try:
            toma_p5.correr(5, 60, raiz, None, 0.02, 0.02, 1.0)
        except KeyboardInterrupt:
            pass
    return next(raiz.iterdir())


def comprobar(terreno):
    # Decoder independiente del orden por columnas, incluso con la última banda parcial.
    prueba = np.random.default_rng(12).integers(0, 2, (29, 576), dtype=np.uint8).astype(bool)
    fcl = capas.trama_fcl(Image.fromarray(prueba))
    filas = []
    pos = 5
    for banda in range(2):
        assert fcl[pos : pos + 5] == bytes([27, 42, 33, 64, 2])
        ancho = 576 * 3
        bits = np.unpackbits(
            np.frombuffer(fcl[pos + 5 : pos + 5 + ancho], np.uint8).reshape(576, 3), axis=1
        )
        filas.extend(~bits.T.astype(bool))
        assert fcl[pos + 5 + ancho] == 10
        pos += ancho + 6
    assert np.array_equal(np.asarray(filas)[:29], prueba)
    eventos = [
        (v, t, "UTC", km)
        for t, (v, km) in enumerate(
            [
                (False, 3),
                (True, 3),
                (True, 10),
                (False, 10),
                (False, 60),
                (True, 60),
                (False, 30),
                (True, 100),
            ]
        )
    ]
    ciclos = list(i.limite_hall(eventos))
    assert ciclos == [((3, "UTC", 10), (5, "UTC")), ((6, "UTC", 30), (7, "UTC"))]

    shunt = SimpleNamespace(bus_voltage=7.19, shunt_voltage=0.01)
    v, a = i.leer_shunt(shunt, 0.02, True)
    assert isclose(v, 7.2) and isclose(a, 0.5)
    filas = [(t / 10, (v, a)) for t in range(26)]
    m = i.integrar(filas, 0.13, 2.13)
    assert isclose(m["mAh"], 1 / 3.6) and isclose(m["Wh"], 0.002)
    for hueco in (filas[:6] + filas[13:], [(t, None if t == 0.5 else va) for t, va in filas], filas[2:]):
        assert i.integrar(hueco, 0.13, 2.13)["Wh"] is None
    rig = SimpleNamespace(
        mlx=SimpleNamespace(getFrame=lambda buf: buf.__setitem__(slice(None), range(768)))
    )
    with patch.dict(sys.modules, adafruit_mlx90640=SimpleNamespace()):
        T = jayri_litio.Sensores.termica(rig)
        assert T.shape == (24, 32) and np.rot90(T)[0, 0] == 31
        rig.mlx.getFrame = lambda buf: None
        assert toma_p5.opcional(lambda: jayri_litio.Sensores.termica(rig)) is None

    strict = datos.Terreno.__new__(datos.Terreno)
    strict.exigir_cobertura = True
    strict.elevacion = lambda lat, lon: np.full(np.shape(lat), np.nan)
    try:
        strict.horizonte(0, 0, 10, [0], 3)
    except ValueError:
        pass
    else:
        raise AssertionError("un DEM vacío produjo horizonte")

    with TemporaryDirectory() as tmp:
        archivo = Path(tmp)
        args = jayri_litio.ESCENAS["illimani_plata"]
        vistos = []
        # La ruta de adquisición recibe aquí entradas sintéticas de terceros.
        for raw in (None, np.rot90(T), np.rot90(T[::-1])):
            carpeta, _ = jayri_litio.tomar(
                "prueba", *args, terreno, salida=archivo, origen="dato de terceros", termica_p5=raw
            )
            reg = json.loads((carpeta / "toma.json").read_text())
            assert (reg["colofon_termico"] is None) == (raw is None)
            if raw is not None:
                assert np.array_equal(reg["colofon_termico"]["temperaturas"], raw)
            im = np.asarray(Image.open(carpeta / "tira.png"))
            vistos.append(
                (
                    (carpeta / "encima.png").read_bytes(),
                    (carpeta / "lucida.html").read_bytes(),
                    im[:768].copy(),
                    im.copy(),
                )
            )
        assert all(t[:2] == vistos[0][:2] and np.array_equal(t[2], vistos[0][2]) for t in vistos)
        assert not np.array_equal(vistos[1][3], vistos[2][3])
        assert "dato de terceros" in vistos[0][1].decode()
        ficha = dict(
            inicio_utc="A",
            fin_utc="B",
            duracion_s=2,
            alcance_km=60,
            shift_mm=5,
            balances={"Batería exposición": m},
        )
        reloj = SimpleNamespace(
            intervalo=lambda canal, a, b: i.integrar(filas, 0, 0.5 if canal == "imprenta" else 2)
        )
        with patch.object(toma_p5, "imprimir", return_value=2):
            toma_p5.finalizar(carpeta, ficha, reloj, 0, Path("/impresora-ficticia"), object())
        imp = ficha["balances"]["Imprenta"]
        total = ficha["balances"]["Batería toma completa"]
        assert isclose(imp["Wh"], 0.0005) and isclose(total["Wh"], 0.002)
        assert "0.00050 Wh" in (carpeta / "acta.txt").read_text()
        with patch.object(toma_p5, "imprimir", side_effect=TimeoutError("sin confirmación BUSY")):
            toma_p5.finalizar(carpeta, ficha, reloj, 0, Path("/impresora-ficticia"), object())
        assert ficha["balances"]["Imprenta"]["Wh"] is None
        assert (
            json.loads((carpeta / "toma.json").read_text())["instrumentacion"]["imprenta"]
            == "sin confirmación BUSY"
        )
    # Datos artificiales, borrados al cerrar el directorio. Comprueba la ruta de la Pi.
    with TemporaryDirectory() as tmp:
        s = SimpleNamespace(
            i2c=None,
            gnss=None,
            imu=SimpleNamespace(calibration_status=(3, 3, 3, 3)),
            posicion=lambda espera_s: (*jayri_litio.LUGAR, 3650),
            orientacion_p5=lambda: (115.0, 0.0, 0.0),
            ambiente=lambda: None,
            termica=lambda: T,
        )
        carpeta = ciclo_en_banco(Path(tmp) / "con_datos", s)
        ficha = json.loads((carpeta / "toma.json").read_text())
        assert ficha["acimut"] == 116 and ficha["alcance_km"] == 30
        assert ficha["colofon_termico"]["temperaturas"] == np.rot90(T).tolist()
        rows = list(csv.DictReader((carpeta / "corriente.csv").read_text().splitlines()))
        assert {r["canal"] for r in rows} == {"bateria", "imprenta"}
        s.orientacion_p5 = lambda: None
        carpeta = ciclo_en_banco(Path(tmp) / "sin_rumbo", s)
        assert (carpeta / "acta.txt").exists() and (carpeta / "termica.json").exists()
        assert json.loads((carpeta / "toma.json").read_text())["propuesta"] is None
        assert not (carpeta / "tira.bin").exists() and not (carpeta / "lucida.html").exists()
    print(
        "P5-C · señales sintéticas. Hall, alcance al abrir, MLX, DEM incompleto, mAh/Wh, BUSY y separación de capas."
    )


if __name__ == "__main__":
    comprobar(datos.Terreno())
