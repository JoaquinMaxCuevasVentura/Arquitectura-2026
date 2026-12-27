"""Jayri, capa de litio · de la ficha de una toma a la propuesta violeta.

La cámara no tiene electrónica: la mano anota la toma y esto calcula después, sin ver la imagen, lo que la
máquina supone que había delante.

    python jayri_litio.py ficha.txt                              placa nueva en placas/
    python jayri_litio.py ficha.txt --escaneo copia.jpg          con el escaneo de la copia abajo
    python jayri_litio.py ficha.txt --escaneo neg.jpg --negativo lo mismo desde el negativo
    python jayri_litio.py --muestras                             tres simulaciones de ejemplo

El escaneo tiene que estar recortado a la ventana de imagen (60 × 80) y con el lado de arriba arriba.
"""
import argparse
import base64
import datetime as dt
import io
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
from PIL import Image

import acta
import capas
import datos

AQUI = Path(__file__).resolve().parent
VISOR = AQUI.parents[1]/"ensayos"/"06_esgrafiado"/"visor.html"
CAMPOS = {"placa": "", "fecha": None, "hora": None, "lugar": "", "latitud": None, "longitud": None, "rumbo": None,
          "norte": "magnetico", "declinacion": None, "shift": "0", "inclinacion": "0", "exposicion": "", "soporte": "",
          "alcance": "100", "bateria": "", "notas": ""}
MUESTRAS = {
    "illimani": """placa: M1
        fecha: 18-06-2027
        hora: 18:30
        latitud: -16,4957
        longitud: -68,1336
        rumbo: 116
        norte: verdadero
        shift: 10
        notas: la luna llena sale junto al Illimani, tres días antes del Willkakuti""",
    "plata_y_litio": """placa: M2
        fecha: 07-01-2027
        hora: 10:00
        latitud: -16,4957
        longitud: -68,1336
        rumbo: 160
        norte: verdadero
        shift: 10
        notas: el día de la luna nueva, hacia el Cerro Rico y el Salar""",
    "bajo_tierra": """placa: M3
        fecha: 07-02-2027
        hora: 00:00
        latitud: -16,4957
        longitud: -68,1336
        rumbo: 180
        norte: verdadero
        inclinacion: -60
        notas: la cámara mira al suelo, hacia el sol y la luna nueva""",
}


def _numero(campo, v):
    try:
        return float(v.replace("−", "-").replace(",", ".").strip().rstrip("°").replace("mm", "").replace("km", "").strip())
    except ValueError:
        raise ValueError(f"en la ficha, `{campo}: {v}` tiene que ser un número") from None


def leer_ficha(contenido, simulacion=False):
    """Texto `campo: valor`, uno por renglón. Lo que sigue a # es comentario."""
    f, puestos = dict(CAMPOS), set()
    for n, crudo in enumerate(contenido.splitlines(), 1):
        linea = crudo.split("#")[0].strip()
        if not linea:
            continue
        campo, sep, valor = linea.partition(":")
        campo = campo.strip().lower()
        for a, b in zip("áéíóú", "aeiou"):
            campo = campo.replace(a, b)
        if not sep or campo not in CAMPOS:
            raise ValueError(f"renglón {n} de la ficha: no conozco `{campo}`. Los campos son: {', '.join(CAMPOS)}")
        if campo in puestos:
            raise ValueError(f"la ficha repite `{campo}`")
        puestos.add(campo)
        if valor.strip():
            f[campo] = valor.strip()
    faltan = [c for c in ("fecha", "hora", "latitud", "longitud", "rumbo") if f[c] is None]
    if faltan:
        raise ValueError("a la ficha le falta: " + ", ".join(faltan))
    try:
        h = dt.datetime.strptime(f"{f['fecha']} {f['hora'].replace('.', ':')}", "%d-%m-%Y %H:%M")
    except ValueError:
        raise ValueError("fecha y hora van así: 18-06-2027 y 18:30") from None
    f["cuando"] = h.replace(tzinfo=datos.HORA_BOLIVIA).astimezone(dt.timezone.utc)
    for c in ("latitud", "longitud", "rumbo", "shift", "inclinacion", "alcance"):
        f[c] = _numero(c, f[c])
    f["declinacion"] = None if f["declinacion"] is None else _numero("declinacion", f["declinacion"])
    f["norte"] = f["norte"].lower().replace("é", "e")
    if f["norte"] not in ("magnetico", "verdadero"):
        raise ValueError("`norte` es magnetico (lo que marca la brújula) o verdadero")
    if not 0 <= f["shift"] <= 10:
        raise ValueError("el shift de la cámara va de 0 a 10 mm")
    if not (-90 <= f["latitud"] <= 90 and -180 <= f["longitud"] <= 180):
        raise ValueError("latitud o longitud fuera de rango; al sur y al oeste son negativas")
    if not 5 <= f["alcance"] <= 150:
        raise ValueError("el alcance va de 5 a 150 km")
    m = re.fullmatch(r"(?:(\d+)\s*h)?\s*(?:(\d+)\s*min)?\s*(?:(\d+)\s*s)?", f["exposicion"])
    if f["exposicion"] and not (m and any(m.groups())):
        raise ValueError("la exposición va así: 4 min 10 s")
    f["exposicion"] = sum(int(g or 0)*k for g, k in zip(m.groups(), (3600, 60, 1))) if f["exposicion"] else 0
    f["placa"] = f["placa"] or h.strftime("%Y%m%d-%H%M")
    f["simulacion"] = simulacion
    return f


def bateria(base=Path("/sys/class/power_supply")):
    """La batería de esta computadora, si es de litio y se está gastando: (tipo, watts)."""
    for b in sorted(base.glob("*")):
        leer = lambda n: (b/n).read_text().strip() if (b/n).exists() else ""
        if leer("type") == "Battery" and leer("technology").startswith("Li") and leer("status") == "Discharging":
            w = float(leer("power_now") or 0)/1e6
            if not w and leer("current_now") and leer("voltage_now"):
                w = float(leer("current_now"))*float(leer("voltage_now"))/1e12
            return leer("technology"), w
    return None


def hacer(ficha, terreno, carpeta, escaneo=None, negativo=False, bat=bateria):
    t0 = time.monotonic()
    t = acta.tomar_datos(ficha, terreno)
    placa = capas.Placa(t["acimut"], t["inclinacion"], t["shift"])
    lineas, rotulos, huecos = capas.propuesta(placa, t, terreno)
    c = capas.componer(placa, lineas, rotulos)
    pie = capas.pie(t, placa, c["sin_lugar"])
    encima = capas.png_encima(placa, c, pie)
    if escaneo:
        im = Image.open(escaneo).convert("L")
        if abs(im.width/im.height-capas.ANCHO/capas.ALTO) > .03:
            raise ValueError(f"el escaneo mide {im.width} × {im.height}: recórtalo a la ventana de imagen (3 × 4, vertical)")
        g = np.asarray(im)/255
        abajo = capas.png_abajo(placa, 1-g if negativo else g, "copia de plata, escaneada" + (" del negativo" if negativo else ""))
    elif ficha["simulacion"]:
        abajo = capas.png_abajo(placa, capas.simular_plata(placa, t, terreno), "simulación: solo cielo y terreno, sin ciudad")
    else:
        abajo = capas.png_abajo(placa)
    b = bat()
    if b:
        t["bateria"] = dict(tipo=b[0], w=b[1], s=time.monotonic()-t0)
    if ficha["simulacion"]:
        ficha = t["ficha"] = dict(ficha, bateria=ficha["bateria"] or "la corriente de un servidor, porque es una muestra")
    texto = acta.texto(t, placa, terreno, huecos)
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta/"acta.txt").write_text("\n".join(texto)+"\n")
    (carpeta/"propuesta.svg").write_text(capas.svg(placa, c, pie))
    capas.svg_plotter(placa, c, pie, carpeta/"propuesta_plotter.svg")
    capas.pdf(placa, c, pie, carpeta/"propuesta_1a1.pdf")
    encima.save(carpeta/"encima.png", optimize=True)
    abajo.save(carpeta/"abajo.jpg", quality=88)
    limpio = lambda v: (v.isoformat() if isinstance(v, dt.datetime) else {k: limpio(w) for k, w in v.items()} if isinstance(v, dict)
                        else [limpio(w) for w in v] if isinstance(v, (list, tuple)) else v)
    dado = {k: v for k, v in t["ficha"].items()}
    calculado = {k: v for k, v in t.items() if k != "ficha"}
    (carpeta/"toma.json").write_text(json.dumps(limpio(dict(
        anotado_por_la_mano=dado, calculado=calculado, sin_terreno=huecos,
        capa_de_abajo="escaneo" if escaneo else "simulación" if ficha["simulacion"] else "falta")), indent=1, ensure_ascii=False))
    if VISOR.exists():
        a_url = lambda im, tipo: f"data:image/{tipo.lower()};base64," + base64.b64encode(_bytes(im, tipo)).decode()
        d = dict(nombre=ficha["placa"], abajo=a_url(abajo, "JPEG"), encima=a_url(encima, "PNG"), acta=texto)
        (carpeta/"esgrafiado.html").write_text(VISOR.read_text().replace("const DATOS = null;", f"const DATOS = {json.dumps(d)};"))
    return texto, c


def _bytes(im, tipo):
    b = io.BytesIO()
    im.save(b, tipo, **(dict(quality=86) if tipo == "JPEG" else dict(optimize=True)))
    return b.getvalue()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("ficha", nargs="?")
    ap.add_argument("--escaneo")
    ap.add_argument("--negativo", action="store_true")
    ap.add_argument("--muestras", action="store_true")
    ap.add_argument("--salida", default=str(AQUI/"placas"))
    a = ap.parse_args()
    if not a.ficha and not a.muestras:
        ap.error("falta la ficha de la toma (ver ficha_ejemplo.txt)")
    terreno = datos.Terreno()
    try:
        if a.muestras:
            for nombre, contenido in MUESTRAS.items():
                print("\n".join(hacer(leer_ficha(contenido, simulacion=True), terreno, AQUI/"muestras"/nombre)[0]), "\n")
        else:
            f = leer_ficha(Path(a.ficha).read_text())
            destino = Path(a.salida)/re.sub(r"[^\w.-]+", "_", f["placa"])
            print("\n".join(hacer(f, terreno, destino, a.escaneo, a.negativo)[0]))
            print("\nGuardado en", destino)
    except (ValueError, RuntimeError) as e:
        sys.exit(f"Jayri: {e}")


if __name__ == "__main__":
    main()
