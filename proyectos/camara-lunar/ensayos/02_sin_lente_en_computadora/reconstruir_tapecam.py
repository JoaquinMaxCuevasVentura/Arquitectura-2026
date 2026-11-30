"""Ensayo 2a: reconstruir una toma real de una cámara sin lente hecha con cinta adhesiva.

Datos: la PSF de la cinta y una toma cruda ("pulgar arriba") del repositorio
LCAV/LenslessPiCam (EPFL), tomadas con el sensor Raspberry Pi HQ.
Descarga los dos PNG de 16 bits (unos 80 MB en total):

    https://raw.githubusercontent.com/LCAV/LenslessPiCam/main/data/psf/tape_rgb.png
    https://raw.githubusercontent.com/LCAV/LenslessPiCam/main/data/raw_data/thumbs_up_rgb.png

Uso:
    python reconstruir_tapecam.py RUTA/tape_rgb.png RUTA/thumbs_up_rgb.png [reduccion]

Guarda en resultados/ la PSF, la toma cruda y la reconstrucción.
"""

import os
import sys
import time

import cv2
import numpy as np
from PIL import Image

from admm import admm, para_mostrar

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "resultados")


def cargar(ruta, reduccion):
    img = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float64)  # BGR -> RGB
    fondo = img[5:25, 5:25].reshape(-1, 3).mean(0)  # nivel de negro, esquina superior izquierda
    img = np.maximum(img - fondo, 0)
    h, w = img.shape[0] // reduccion, img.shape[1] // reduccion
    return cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)


def main():
    ruta_psf, ruta_toma = sys.argv[1], sys.argv[2]
    reduccion = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    os.makedirs(SALIDA, exist_ok=True)

    psf = cargar(ruta_psf, reduccion)
    toma = cargar(ruta_toma, reduccion)
    print(f"tamaño de trabajo: {toma.shape[1]} x {toma.shape[0]} px (reducción {reduccion})")

    t0 = time.time()
    recon = np.stack([admm(toma[..., c], psf[..., c], n_iter=100) for c in range(3)], axis=-1)
    print(f"ADMM, 100 iteraciones por canal: {time.time() - t0:.0f} s")

    Image.fromarray(para_mostrar(psf, percentil=99.9)).save(os.path.join(SALIDA, "tapecam_psf.png"))
    Image.fromarray(para_mostrar(toma, gamma=1)).save(os.path.join(SALIDA, "tapecam_toma_cruda.png"))
    vista = para_mostrar(recon)
    Image.fromarray(vista).save(os.path.join(SALIDA, "tapecam_reconstruccion.png"))

    # Detalle: la escena ocupa una parte chica del campo; se recorta alrededor de lo más brillante.
    lum = recon.sum(-1)
    filas, cols = np.nonzero(lum > 0.3 * lum.max())
    cf, cc = int(np.median(filas)), int(np.median(cols))
    lado = toma.shape[0] // 4
    f0, c0 = max(cf - lado, 0), max(cc - lado, 0)
    detalle = Image.fromarray(vista[f0:f0 + 2 * lado, c0:c0 + 2 * lado])
    detalle.resize((detalle.width * 2, detalle.height * 2), Image.LANCZOS).save(
        os.path.join(SALIDA, "tapecam_reconstruccion_detalle.png"))

    # Lámina resumen: huella de la cinta, toma cruda y reconstrucción.
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 3.9))
    paneles = [
        (para_mostrar(psf, percentil=99.9), "Huella de la cinta (PSF medida)"),
        (para_mostrar(toma, gamma=1), "Lo que registra el sensor"),
        (np.asarray(detalle), "Reconstrucción por ADMM (detalle)"),
    ]
    for ax, (img, titulo) in zip(axes, paneles):
        ax.imshow(img)
        ax.set_title(titulo, fontsize=10)
        ax.axis("off")
    fig.suptitle("Cámara de cinta adhesiva (datos de LCAV/LenslessPiCam, EPFL)", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "tapecam_lamina.png"), dpi=100)


if __name__ == "__main__":
    main()
