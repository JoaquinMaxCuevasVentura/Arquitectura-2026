"""Prueba de punta a punta de paper_print.py, sin impresora ni escáner.

1. Genera 24 cuadros de prueba: una luna que recorre sus fases, una estrella
   de Siemens para medir resolución y el número de cuadro.
2. Arma los pliegos con paper_print.py imprimir.
3. Simula la impresión (ganancia de punto, papel no blanco) y dos lecturas:
   un escáner plano (hoja girada 2,3°) y una foto con celular (perspectiva,
   luz despareja, menor resolución).
4. Recupera los cuadros con paper_print.py recuperar y mide, cuadro por cuadro,
   el corrimiento respecto del original (correlación de fase) y el PSNR.

Uso:  python probar.py      (escribe en resultados/)
"""

import json
import os
import shutil
import subprocess
import sys

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
TRABAJO = os.path.join(AQUI, "resultados", "_trabajo")
SALIDA = os.path.join(AQUI, "resultados")
RNG = np.random.default_rng(3)


def cuadros_de_prueba(n=24, w=320, h=240):
    os.makedirs(os.path.join(TRABAJO, "cuadros"), exist_ok=True)
    yy, xx = np.mgrid[0:h, 0:w]
    for k in range(n):
        img = np.full((h, w), 40, np.uint8)
        # Luna: disco iluminado con el terminador que avanza (k/n de ciclo).
        cx, cy, r = 110, 120, 70
        fase = 2 * np.pi * k / n
        dx, dy = (xx - cx) / r, (yy - cy) / r
        dentro = dx ** 2 + dy ** 2 <= 1
        z = np.sqrt(np.clip(1 - dx ** 2 - dy ** 2, 0, 1))
        luz = np.sin(fase) * dx + (-np.cos(fase)) * z  # dirección del sol en el plano x-z
        img[dentro & (luz < 0)] = 215
        # Estrella de Siemens de 36 rayos.
        sx, sy, sr = 255, 60, 45
        ang = np.arctan2(yy - sy, xx - sx)
        rad = np.hypot(xx - sx, yy - sy)
        img[(rad < sr) & (np.sin(18 * ang) > 0)] = 230
        img[(rad < sr) & (np.sin(18 * ang) <= 0)] = 20
        cv2.putText(img, f"{k + 1:02d}", (220, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.4, 230, 3, cv2.LINE_AA)
        cv2.imwrite(os.path.join(TRABAJO, "cuadros", f"luna_{k + 1:02d}.png"), img)


def imprimir_y_leer(pliego_png, modo):
    pagina = cv2.imread(pliego_png, cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    # Impresión: ganancia de punto y papel no del todo blanco.
    pagina = cv2.GaussianBlur(pagina, (0, 0), 0.7) ** 1.15
    pagina = 0.10 + 0.86 * pagina
    h, w = pagina.shape
    if modo == "escaner":
        lienzo = np.full((h + 240, w + 240), 0.55, np.float32)
        lienzo[120:120 + h, 120:120 + w] = pagina
        M = cv2.getRotationMatrix2D(((w + 240) / 2, (h + 240) / 2), 2.3, 1.0)
        leida = cv2.warpAffine(lienzo, M, lienzo.shape[::-1], borderValue=0.55)
        leida = cv2.GaussianBlur(leida, (0, 0), 0.6)
    else:  # foto con celular: perspectiva, 75 % de resolución, luz despareja
        src = np.float32([[0, 0], [w, 0], [w, h], [0, h]])
        dst = np.float32([[160, 260], [w * 0.75 + 40, 120], [w * 0.75 + 110, h * 0.75 + 330],
                          [60, h * 0.75 + 230]])
        H = cv2.getPerspectiveTransform(src, dst)
        tam = (int(w * 0.75 + 300), int(h * 0.75 + 450))
        leida = cv2.warpPerspective(pagina, H, tam, flags=cv2.INTER_AREA, borderValue=0.3)
        gy, gx = np.mgrid[0:tam[1], 0:tam[0]]
        leida = leida * (0.75 + 0.25 * gx / tam[0]) * (0.9 + 0.1 * gy / tam[1])
        leida = cv2.GaussianBlur(leida, (0, 0), 0.9)
    leida = np.clip(leida + RNG.normal(0, 0.012, leida.shape), 0, 1)
    ruta = os.path.join(TRABAJO, f"lectura_{modo}_{os.path.basename(pliego_png).replace('.png', '.jpg')}")
    cv2.imwrite(ruta, (leida * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 88])
    return ruta


def medir(dir_rec):
    filas = []
    for k in range(1, 25):
        o = cv2.imread(os.path.join(TRABAJO, "cuadros", f"luna_{k:02d}.png"), cv2.IMREAD_GRAYSCALE)
        r = cv2.imread(os.path.join(dir_rec, f"cuadro_{k:03d}.png"), cv2.IMREAD_GRAYSCALE)
        if r is None:
            filas.append((k, None, None))
            continue
        o, r = o.astype(np.float32), r.astype(np.float32)
        (dx, dy), _ = cv2.phaseCorrelate(o, r)
        # PSNR tras ajustar contraste lineal (el papel cambia los niveles).
        A = np.vstack([r.ravel(), np.ones(r.size)]).T
        a, b = np.linalg.lstsq(A, o.ravel(), rcond=None)[0]
        mse = np.mean((a * r + b - o) ** 2)
        filas.append((k, float(np.hypot(dx, dy)), float(10 * np.log10(255 ** 2 / mse))))
    return filas


def main():
    shutil.rmtree(TRABAJO, ignore_errors=True)
    cuadros_de_prueba()
    py = sys.executable
    pp = os.path.join(AQUI, "paper_print.py")
    subprocess.run([py, pp, "imprimir", "--cuadros", os.path.join(TRABAJO, "cuadros"),
                    "--salida", os.path.join(TRABAJO, "pliegos"), "--titulo", "Jayri prueba",
                    "--ancho-cuadro", "40"], check=True)
    pliegos = sorted(p for p in os.listdir(os.path.join(TRABAJO, "pliegos")) if p.endswith(".png"))
    resumen = {}
    for modo in ("escaner", "celular"):
        lecturas = [imprimir_y_leer(os.path.join(TRABAJO, "pliegos", p), modo) for p in pliegos]
        dir_rec = os.path.join(TRABAJO, f"recuperados_{modo}")
        subprocess.run([py, pp, "recuperar", "--manifiesto", os.path.join(TRABAJO, "pliegos", "manifiesto.json"),
                        "--escaneos", *lecturas, "--salida", dir_rec,
                        "--video-salida", os.path.join(TRABAJO, f"vuelta_{modo}.mp4")], check=True)
        filas = medir(dir_rec)
        ok = [f for f in filas if f[1] is not None]
        resumen[modo] = {"recuperados": len(ok), "corrimiento_medio_px": round(np.mean([f[1] for f in ok]), 2),
                         "corrimiento_max_px": round(max(f[1] for f in ok), 2),
                         "psnr_medio_db": round(np.mean([f[2] for f in ok]), 1),
                         "informe": json.load(open(os.path.join(dir_rec, "informe.json")))["pliegos"]}
        resumen[modo]["_lectura"] = lecturas[0]
    print(json.dumps({m: {k: v for k, v in r.items() if not k.startswith("_")} for m, r in resumen.items()},
                     indent=1, ensure_ascii=False))

    # Lámina
    fig, ax = plt.subplots(1, 5, figsize=(16, 4.2), gridspec_kw={"width_ratios": [1, 0.75, 1, 1, 1]})
    ax[0].imshow(cv2.imread(os.path.join(TRABAJO, "cuadros", "luna_07.png"), 0), cmap="gray", vmin=0, vmax=255)
    ax[0].set_title("Cuadro original 07")
    ax[1].imshow(cv2.imread(os.path.join(TRABAJO, "pliegos", pliegos[0]))[..., ::-1])
    ax[1].set_title("Pliego A4 para imprimir")
    ax[2].imshow(cv2.imread(resumen["celular"]["_lectura"], 0), cmap="gray")
    ax[2].set_title("Foto simulada con celular")
    ax[3].imshow(cv2.imread(os.path.join(TRABAJO, "recuperados_celular", "cuadro_007.png"), 0), cmap="gray")
    ax[3].set_title("Cuadro 07 recuperado de la foto")
    ax[4].imshow(cv2.imread(os.path.join(TRABAJO, "recuperados_escaner", "cuadro_007.png"), 0), cmap="gray")
    ax[4].set_title("Cuadro 07 recuperado del escáner")
    for a in ax:
        a.axis("off")
    e, c = resumen["escaner"], resumen["celular"]
    fig.suptitle(f"Ida y vuelta por el papel · escáner: corrimiento medio {e['corrimiento_medio_px']} px, "
                 f"PSNR {e['psnr_medio_db']} dB · celular: {c['corrimiento_medio_px']} px, {c['psnr_medio_db']} dB",
                 fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "ida_y_vuelta.png"), dpi=100)
    shutil.copy(os.path.join(TRABAJO, "pliegos", pliegos[0]), os.path.join(SALIDA, "pliego_ejemplo.png"))
    shutil.copy(os.path.join(TRABAJO, "cuadros", "luna_07.png"), os.path.join(SALIDA, "cuadro07_original.png"))
    shutil.copy(os.path.join(TRABAJO, "recuperados_celular", "cuadro_007.png"),
                os.path.join(SALIDA, "cuadro07_vuelta_celular.png"))
    with open(os.path.join(SALIDA, "medicion.json"), "w") as f:
        json.dump({m: {k: v for k, v in r.items() if not k.startswith("_")} for m, r in resumen.items()},
                  f, indent=1, ensure_ascii=False)
    shutil.rmtree(TRABAJO)


if __name__ == "__main__":
    main()
