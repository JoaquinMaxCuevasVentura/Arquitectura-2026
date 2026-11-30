"""Jayri L1 · reconstruir una toma con la PSF de su misma placa (en la computadora, no en la Pi).

    python reconstruir_toma.py ESCENA.json PSF.json [--salida carpeta] [--reduccion 4]

Exige la regla del proyecto: la PSF tiene que ser de la misma placa y a la misma distancia que la
escena, y las dos tienen que traer su registro de luna. Lee DNG (con rawpy) o .npy (modo simulado).
Reconstruye con el ADMM del ensayo 2 y guarda un PNG con un JSON que dice con qué se hizo.
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np

ENSAYO_2 = Path(__file__).resolve().parents[3] / "ensayos" / "02_sin_lente_en_computadora"
sys.path.insert(0, str(ENSAYO_2))
from admm import admm, para_mostrar  # noqa: E402


def cargar(registro, reduccion):
    datos = json.loads(Path(registro).read_text())
    archivo = Path(registro).with_name(datos["exposicion"]["archivo"])
    if archivo.suffix == ".npy":
        img = np.load(archivo).astype(float)
    else:
        import rawpy
        with rawpy.imread(str(archivo)) as raw:
            img = raw.postprocess(gamma=(1, 1), no_auto_bright=True, output_bps=16, use_camera_wb=True).mean(-1)
    img = img - np.percentile(img, 1)
    h, w = img.shape[0]//reduccion*reduccion, img.shape[1]//reduccion*reduccion
    img = img[:h, :w].reshape(h//reduccion, reduccion, w//reduccion, reduccion).mean((1, 3))
    return datos, np.maximum(img, 0)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("escena")
    ap.add_argument("psf")
    ap.add_argument("--salida", default=".")
    ap.add_argument("--reduccion", type=int, default=4)
    a = ap.parse_args()
    escena, b = cargar(a.escena, a.reduccion)
    psf, h = cargar(a.psf, a.reduccion)
    problemas = []
    if psf["modo"] != "psf":
        problemas.append("el segundo registro no es una PSF")
    if escena["placa"] != psf["placa"]:
        problemas.append(f"placas distintas ({escena['placa']} y {psf['placa']})")
    if abs(escena["distancia_mascara_mm"] - psf["distancia_mascara_mm"]) > .05:
        problemas.append("distancias máscara–sensor distintas")
    if "luna" not in escena or "luna" not in psf:
        problemas.append("falta el registro de luna")
    if problemas:
        sys.exit("No se reconstruye: " + "; ".join(problemas) + ".")
    recon = admm(b, h, n_iter=100)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    nombre = Path(a.escena).stem + "_reconstruida"
    from PIL import Image
    Image.fromarray(para_mostrar(recon)).save(salida / f"{nombre}.png")
    (salida / f"{nombre}.json").write_text(json.dumps({
        "escena": Path(a.escena).name, "psf": Path(a.psf).name, "placa": escena["placa"],
        "distancia_mascara_mm": escena["distancia_mascara_mm"], "luna_de_la_calibracion": psf["luna"],
        "metodo": "ADMM con variación total, 100 iteraciones (ensayos/02_sin_lente_en_computadora/admm.py)"},
        indent=1, ensure_ascii=False))
    print(f"Reconstruida: {nombre}.png · placa {escena['placa']} · calibrada con luna {psf['luna']['fase']}")


if __name__ == "__main__":
    main()
