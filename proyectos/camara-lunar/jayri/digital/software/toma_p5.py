"""Ciclo Hall de P5. Los controladores se cargan sólo en la Raspberry Pi."""

from concurrent.futures import ThreadPoolExecutor
from itertools import chain
import datetime as dt
import json
import math
import os
import select
from pathlib import Path
from queue import Queue
import stat
from tempfile import TemporaryDirectory
from threading import Event
import time
from uuid import uuid4

import numpy as np

from instrumentacion import ALCANCES, Muestreo, leer_shunt, limite_hall


def opcional(funcion):
    try:
        return funcion()
    except (ValueError, OSError, RuntimeError, TypeError, ImportError):
        return None


def guardar_json(ruta, dato):
    tmp = ruta.with_suffix(".tmp")
    tmp.write_text(json.dumps(dato, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
    tmp.replace(ruta)


def imprimir(ruta, dispositivo, ocupado, confirmacion, timeout=120):
    """Exige señal de actividad física y retorno a reposo. No reintenta una salida parcial."""
    if not stat.S_ISCHR(dispositivo.stat().st_mode):
        raise ValueError("la salida de impresión debe ser un dispositivo de caracteres")
    visto = Event()
    if confirmacion == "busy":
        ocupado.when_activated = visto.set
    try:
        if ocupado.is_active:
            raise RuntimeError("imprenta ocupada al iniciar")
        limite = time.monotonic() + timeout
        fd = os.open(dispositivo, os.O_WRONLY | os.O_NONBLOCK)
        try:
            pendiente = memoryview(ruta.read_bytes())
            while pendiente:
                resto = limite - time.monotonic()
                if resto <= 0 or not select.select([], [fd], [], resto)[1]:
                    raise TimeoutError("interfaz de impresión sin respuesta")
                try:
                    escritos = os.write(fd, pendiente)
                except BlockingIOError:
                    continue
                if not escritos:
                    raise OSError("envío incompleto")
                pendiente = pendiente[escritos:]
        finally:
            os.close(fd)
        if confirmacion == "pulsador":
            print("Al salir la última línea, confirmar con el pulsador superior.", flush=True)
            if ocupado.is_active:
                raise RuntimeError("pulsador retenido al acabar el envío")
            ocupado.when_activated = visto.set
            if not visto.wait(max(0, limite - time.monotonic())):
                raise TimeoutError("sin confirmación manual de fin")
            return time.monotonic()
        if not visto.wait(max(0, limite - time.monotonic())):
            raise TimeoutError("sin confirmación BUSY")
        reposo = None
        while time.monotonic() < limite:
            ahora = time.monotonic()
            if ocupado.is_active:
                reposo = None
            elif reposo is None:
                reposo = ahora
            elif ahora - reposo >= 0.6:
                return ahora
            time.sleep(0.025)
        raise TimeoutError("imprenta sin fin confirmado")
    finally:
        ocupado.when_activated = None


def finalizar(
    carpeta,
    ficha,
    muestreo,
    inicio,
    dispositivo=None,
    ocupado=None,
    protocolo="fcl",
    confirmacion="pulsador",
):
    fin_imp = None
    ti = None
    orden = carpeta / ("tira-fcl.bin" if protocolo == "fcl" else "tira.bin")
    if dispositivo and orden.exists():
        ti = time.monotonic()
        try:
            fin_imp = imprimir(orden, dispositivo, ocupado, confirmacion)
            ficha["imprenta"] = "fin confirmado por " + confirmacion
        except (OSError, ValueError, RuntimeError) as error:
            ficha["imprenta"] = str(error)
    else:
        ficha["imprenta"] = "sin envío"
    fin = time.monotonic()
    time.sleep(0.15)  # muestra posterior necesaria para interpolar el extremo
    ficha["limites_s_desde_apertura"] = dict(
        fin_total=fin - inicio,
        inicio_imprenta=ti - inicio if ti is not None else None,
        fin_imprenta=fin_imp - inicio if fin_imp is not None else None,
    )
    balances = ficha["balances"]
    balances["Imprenta"] = (
        muestreo.intervalo("imprenta", ti, fin_imp)
        if fin_imp is not None
        else dict(estado=ficha["imprenta"], mAh=None, Wh=None)
    )
    balances["Batería toma completa"] = muestreo.intervalo("bateria", inicio, fin)
    ruta = carpeta / "toma.json"
    datos = json.loads(ruta.read_text()) if ruta.exists() else dict(origen="medición", propuesta=None)
    datos["instrumentacion"] = ficha
    guardar_json(ruta, datos)
    with (carpeta / "acta.txt").open("a", encoding="utf-8") as f:
        f.write(
            f"\nMedición. Hall: {ficha['inicio_utc']} a {ficha['fin_utc']} ({ficha['duracion_s']:.3f} s).\n"
        )
        f.write(
            f"Alcance al abrir: {ficha['alcance_km']} km. Shift declarado (mm): {ficha['shift_mm'] if ficha['shift_mm'] is not None else 'sin lectura'}.\n"
        )
        if "termica" in ficha:
            f.write("Cuadro térmico del colofón: " + ficha["termica"] + ".\n")
        if ficha.get("incidencia"):
            f.write(ficha["incidencia"] + "\n")
        for fase, m in balances.items():
            if fase == "Batería exposición" and datos.get("geometria"):
                continue
            nota = f"{m['mAh']:.3f} mAh, {m['Wh']:.5f} Wh" if m["mAh"] is not None else m["estado"]
            f.write(f"{fase}: {nota}.\n")
        f.write("Imprenta: " + ficha["imprenta"] + ".\n")


def correr(
    shift,
    alcance,
    salida,
    dispositivo,
    rb,
    ri,
    declinacion=None,
    protocolo="fcl",
    confirmacion="pulsador",
):
    from gpiozero import Button, RotaryEncoder
    import adafruit_ina219
    import datos
    from jayri_litio import Sensores, tomar

    if (
        alcance not in ALCANCES
        or (shift is not None and not 0 <= shift <= 10)
        or not all(math.isfinite(r) and r > 0 for r in (rb, ri))
    ):
        raise ValueError(f"alcances {ALCANCES} km, shift 0…10 mm, shunts positivos")
    if declinacion is not None and not -180 <= declinacion <= 180:
        raise ValueError("declinación inválida")
    s = Sensores()
    terreno = opcional(lambda: datos.Terreno(exigir_cobertura=True))
    bateria = opcional(lambda: adafruit_ina219.INA219(s.i2c, addr=0x40))
    imprenta = opcional(lambda: adafruit_ina219.INA219(s.i2c, addr=0x41))
    alcance_gpio = RotaryEncoder(5, 6, max_steps=0, bounce_time=0.002)
    hall = Button(17, pull_up=True, bounce_time=0.035)
    ocupado = Button(22, pull_up=True) if dispositivo else None
    # Calibrar la posición del encoder al encender. Una vuelta más allá de un extremo no da la vuelta a la escala.
    indice = ALCANCES.index(alcance)

    def ajustar(paso):
        nonlocal indice
        indice = max(0, min(len(ALCANCES) - 1, indice + paso))
        print(f"Alcance {ALCANCES[indice]} km.", flush=True)

    alcance_gpio.when_rotated_clockwise = lambda: ajustar(1)
    alcance_gpio.when_rotated_counter_clockwise = lambda: ajustar(-1)
    try:
        while True:
            eventos = Queue()

            def marcar(cerrada):
                eventos.put(
                    (cerrada, time.monotonic(), dt.datetime.now(dt.timezone.utc), ALCANCES[indice])
                )

            with_cierre = lambda: marcar(True)
            sin_tapa = lambda: marcar(False)
            medidor = Muestreo(
                dict(
                    bateria=lambda: leer_shunt(bateria, rb, True),
                    imprenta=lambda: leer_shunt(imprenta, ri),
                )
            )
            try:
                medidor.primera.wait(1)
                hall.when_pressed = with_cierre
                hall.when_released = sin_tapa
                marcar(hall.is_pressed)
                # Abrir sólo después del aviso. Si arranca destapada, primero hay que tapar.
                print("P5 lista. Tapar, destapar para exponer y volver a tapar.", flush=True)
                armada = False
                while True:
                    evento = eventos.get()
                    if evento[0]:
                        armada = True
                    elif armada:
                        break
                apertura = evento
                medidor.iniciar()

                def fijacion():
                    lugar = opcional(lambda: s.posicion(espera_s=8))
                    return lugar, time.monotonic()

                with ThreadPoolExecutor(max_workers=1) as executor:
                    gps = executor.submit(fijacion)
                    mirada = opcional(s.orientacion_p5)
                    calibracion = (
                        opcional(lambda: s.imu.calibration_status) if s.imu is not None else None
                    )
                    instante_mirada = time.monotonic()
                    aire = opcional(s.ambiente)
                    T = opcional(s.termica)
                    instante_T = time.monotonic()
                    lugar, instante_gps = gps.result()
                secuencia = iter(lambda: eventos.get(), None)
                (inicio, fecha, km), (fin, cierre) = next(
                    limite_hall(chain([(True, 0, None, None), apertura], secuencia))
                )
                hall.when_pressed = hall.when_released = None
                nombre = fecha.strftime("%Y%m%d-%H%M%S-") + uuid4().hex[:8]
                carpeta = Path(salida) / nombre
                carpeta.mkdir(parents=True, exist_ok=False)
                time.sleep(0.12)
                termica = np.rot90(T, 1) if T is not None and instante_T <= fin else None
                ficha = dict(
                    inicio_utc=fecha.isoformat(),
                    fin_utc=cierre.isoformat(),
                    duracion_s=fin - inicio,
                    alcance_km=km,
                    shift_mm=shift,
                    shunts_ohm=[rb, ri],
                    termica=(
                        "medición" if termica is not None else "sin cuadro completo durante exposición"
                    ),
                    balances={"Batería exposición": medidor.intervalo("bateria", inicio, fin)},
                )
                ficha.update(
                    gnss=lugar,
                    orientacion_magnetica=mirada,
                    calibracion_bno=calibracion,
                    declinacion_este_grados=declinacion,
                    reloj="UTC del sistema",
                    fuente_terreno="dato de terceros · DEM Terrarium",
                )
                if termica is not None:
                    guardar_json(
                        carpeta / "termica.json",
                        dict(origen="medición", unidad="°C", temperaturas=termica.tolist()),
                    )
                # Registro temprano: incluso un fallo de cálculo deja la exposición registrada.
                guardar_json(
                    carpeta / "toma.json", dict(origen="medición", propuesta=None, instrumentacion=ficha)
                )
                try:
                    if (
                        not lugar
                        or not mirada
                        or max(instante_gps, instante_mirada) > fin
                        or not all(v is not None and math.isfinite(v) for v in (*mirada, *lugar[:2]))
                    ):
                        raise ValueError("Falta posición u orientación. Propuesta omitida.")
                    if shift is None or declinacion is None or not calibracion or calibracion[3] < 3:
                        raise ValueError(
                            "Falta shift leído, declinación o calibración magnética. Propuesta omitida."
                        )
                    desnivel = max(abs(mirada[1]), abs(mirada[2]))
                    mirada = ((mirada[0] + declinacion) % 360, mirada[1])
                    if (
                        terreno is None
                        or desnivel > 0.5
                        or not math.isfinite(float(terreno.elevacion(*lugar[:2])))
                    ):
                        raise ValueError("Nivel o cobertura del terreno insuficiente. Propuesta omitida.")
                    with TemporaryDirectory(dir=carpeta) as proceso:
                        lista, _ = tomar(
                            nombre,
                            "plata",
                            shift,
                            fecha,
                            *mirada,
                            km,
                            aire,
                            terreno,
                            lugar[:2],
                            salida=Path(proceso),
                            exposicion_s=fin - inicio,
                            origen="medición",
                            bitacora=ficha,
                            termica_p5=termica,
                        )
                        for archivo in lista.iterdir():
                            archivo.replace(carpeta / archivo.name)
                except (ValueError, OSError, RuntimeError) as error:
                    ficha["incidencia"] = str(error)
                finalizar(
                    carpeta,
                    ficha,
                    medidor,
                    inicio,
                    dispositivo if "incidencia" not in ficha else None,
                    ocupado,
                    protocolo,
                    confirmacion,
                )
                medidor.guardar(carpeta / "corriente.csv", inicio)
                print(carpeta, flush=True)
            finally:
                hall.when_pressed = hall.when_released = None
                medidor.cerrar()
    finally:
        hall.close()
        alcance_gpio.close()
        if ocupado:
            ocupado.close()
        if s.gnss is not None:
            s.gnss.close()
