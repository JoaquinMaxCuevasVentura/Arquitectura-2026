"""Ensayo 2b: ¿cuánto error de la mano aguanta una cámara sin lente?

Simula una placa de papel aluminio con agujeros perforados a mano siguiendo un
dibujo, a 2 mm de un sensor del tamaño del Raspberry Pi HQ. Para una escena
lejana, la PSF es la sombra de los agujeros (la difracción a esa distancia es
menor que un píxel). Se compara:

  - reconstruir con la PSF del DIBUJO (lo que la máquina cree que hay), y
  - reconstruir con la PSF MEDIDA de la placa real (lo que la mano hizo).

Uso:  python simular_error_de_mano.py
Guarda la figura y la tabla en resultados/.
"""

import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

from admm import admm

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "resultados")

PIXEL_UM = 12.4          # 1,55 µm del sensor HQ x 8 (imagen reducida, como en LenslessPiCam)
SENSOR = (380, 508)      # filas, columnas: unos 4,7 x 6,3 mm
N_AGUJEROS = 24
DIAMETRO_UM = 150        # aguja fina sobre papel aluminio
RADIO_ZONA_UM = 1500     # los agujeros caen dentro de un círculo de 3 mm
RUIDO = 0.01             # desviación del ruido, relativa al máximo de la toma
SEMILLA = 7


def escena():
    """Fachada con ventanas delante de un nevado de tres cumbres, en grises."""
    s = 4  # sobremuestreo para bordes suaves
    alto, ancho = SENSOR[0] * s, SENSOR[1] * s
    img = Image.new("L", (ancho, alto))
    d = ImageDraw.Draw(img)
    for y in range(alto):  # cielo
        d.line([(0, y), (ancho, y)], fill=int(70 + 60 * y / alto))
    cerro = [(0, 0.62), (0.18, 0.40), (0.30, 0.30), (0.38, 0.36), (0.47, 0.22),
             (0.56, 0.33), (0.66, 0.26), (0.80, 0.42), (1.0, 0.55), (1.0, 1.0), (0, 1.0)]
    d.polygon([(x * ancho, y * alto) for x, y in cerro], fill=225)
    d.rectangle([0.12 * ancho, 0.50 * alto, 0.62 * ancho, alto], fill=170)  # edificio
    for fila in range(4):
        for col in range(6):
            x0 = (0.15 + col * 0.077) * ancho
            y0 = (0.55 + fila * 0.105) * alto
            d.rectangle([x0, y0, x0 + 0.045 * ancho, y0 + 0.06 * alto], fill=25)
    d.rectangle([0.68 * ancho, 0.62 * alto, 0.92 * ancho, alto], fill=120)  # muro bajo
    img = img.resize((SENSOR[1], SENSOR[0]), Image.LANCZOS)
    return np.asarray(img, dtype=np.float64) / 255


def posiciones_dibujo(rng):
    """Agujeros al azar dentro del círculo, separados al menos 3 diámetros."""
    pts = []
    while len(pts) < N_AGUJEROS:
        p = rng.uniform(-RADIO_ZONA_UM, RADIO_ZONA_UM, 2)
        if np.hypot(*p) > RADIO_ZONA_UM:
            continue
        if all(np.hypot(*(p - q)) > 3 * DIAMETRO_UM for q in pts):
            pts.append(p)
    return np.array(pts)


def dibujar_psf(agujeros):
    """agujeros: lista de (x_um, y_um, diam_um, elongacion, angulo). Devuelve la sombra."""
    s = 4
    psf = np.zeros((SENSOR[0] * s, SENSOR[1] * s))
    yy, xx = np.mgrid[0:psf.shape[0], 0:psf.shape[1]]
    paso = PIXEL_UM / s
    yc, xc = psf.shape[0] / 2, psf.shape[1] / 2
    for x, y, diam, elong, ang in agujeros:
        cx, cy = xc + x / paso, yc + y / paso
        r = diam / 2 / paso
        m = int(r * elong) + 3
        y0, y1 = int(cy) - m, int(cy) + m
        x0, x1 = int(cx) - m, int(cx) + m
        dx, dy = xx[y0:y1, x0:x1] - cx, yy[y0:y1, x0:x1] - cy
        u = dx * np.cos(ang) + dy * np.sin(ang)
        v = -dx * np.sin(ang) + dy * np.cos(ang)
        psf[y0:y1, x0:x1] += ((u / (r * elong)) ** 2 + (v * elong / r) ** 2) <= 1
    return psf.reshape(SENSOR[0], s, SENSOR[1], s).mean(axis=(1, 3))


def mano(dibujo, rng, error_um, realista=False):
    """Perfora siguiendo el dibujo con un error de posición de desviación error_um."""
    desv = rng.normal(0, error_um, dibujo.shape) if error_um > 0 else np.zeros_like(dibujo)
    desv -= desv.mean(axis=0)  # un corrimiento de toda la placa solo corre la imagen
    agujeros = []
    for (x, y), (ex, ey) in zip(dibujo, desv):
        if realista:
            diam = DIAMETRO_UM * rng.uniform(0.75, 1.3)  # la aguja entra más o menos
            elong = rng.uniform(1.0, 1.35)               # el aluminio se rasga
            ang = rng.uniform(0, np.pi)
        else:
            diam, elong, ang = DIAMETRO_UM, 1.0, 0.0
        agujeros.append((x + ex, y + ey, diam, elong, ang))
    if realista:
        agujeros.pop(int(rng.integers(len(agujeros))))           # uno que no atravesó
        p = posiciones_dibujo(rng)[0]
        agujeros.append((p[0], p[1], DIAMETRO_UM * 0.6, 1.0, 0.0))  # un pinchazo de más
    return dibujar_psf(agujeros)


def tomar(escena_, psf, rng):
    """Medición del sensor: convolución de la escena con la PSF real, más ruido."""
    full = (2 * SENSOR[0], 2 * SENSOR[1])
    r0, c0 = SENSOR[0] // 2, SENSOR[1] // 2
    v = np.zeros(full)
    v[r0:r0 + SENSOR[0], c0:c0 + SENSOR[1]] = escena_
    h = np.zeros(full)
    h[r0:r0 + SENSOR[0], c0:c0 + SENSOR[1]] = psf
    b = np.fft.irfft2(np.fft.rfft2(v) * np.fft.rfft2(np.fft.ifftshift(h)), s=full)
    b = b[r0:r0 + SENSOR[0], c0:c0 + SENSOR[1]]
    b = b / b.max()
    return np.clip(b + rng.normal(0, RUIDO, b.shape), 0, None)


def psnr(recon, ref):
    """PSNR en dB tras ajustar la escala (la reconstrucción no tiene unidades)."""
    a = np.sum(recon * ref) / np.sum(recon * recon)
    mse = np.mean((a * recon - ref) ** 2)
    return 10 * np.log10(1 / mse), np.clip(a * recon, 0, 1)


def main():
    os.makedirs(SALIDA, exist_ok=True)
    rng = np.random.default_rng(SEMILLA)
    x = escena()
    dibujo = posiciones_dibujo(rng)
    psf_dibujo = dibujar_psf([(px, py, DIAMETRO_UM, 1.0, 0.0) for px, py in dibujo])

    errores = [0, 6, 12, 25, 50, 100, 200]
    filas = []
    for e in errores:
        psf_mano = mano(dibujo, np.random.default_rng(SEMILLA + e), e)
        b = tomar(x, psf_mano, rng)
        p_dib, _ = psnr(admm(b, psf_dibujo), x)
        p_man, _ = psnr(admm(b, psf_mano), x)
        filas.append((e, p_dib, p_man))
        print(f"error {e:4d} µm: con PSF del dibujo {p_dib:5.1f} dB | con PSF medida {p_man:5.1f} dB")

    # Caso "mano real": 50 µm de error, diámetros y formas irregulares, un agujero
    # que no atravesó y un pinchazo de más.
    psf_real = mano(dibujo, np.random.default_rng(99), 50, realista=True)
    b = tomar(x, psf_real, rng)
    p_dib, r_dib = psnr(admm(b, psf_dibujo), x)
    p_man, r_man = psnr(admm(b, psf_real), x)
    print(f"mano real: con PSF del dibujo {p_dib:5.1f} dB | con PSF medida {p_man:5.1f} dB")

    for nombre, img in (("mano_real_psf_dibujo.png", r_dib), ("mano_real_psf_medida.png", r_man)):
        Image.fromarray((np.clip(img, 0, 1) * 255).round().astype(np.uint8)).save(os.path.join(SALIDA, nombre))

    with open(os.path.join(SALIDA, "error_de_mano.csv"), "w") as f:
        f.write("error_posicion_um,psnr_psf_dibujo_db,psnr_psf_medida_db\n")
        for e, a, c in filas:
            f.write(f"{e},{a:.2f},{c:.2f}\n")
        f.write(f"mano_real_50um,{p_dib:.2f},{p_man:.2f}\n")

    # Figura
    def recorte_psf(p):
        m = int(RADIO_ZONA_UM / PIXEL_UM) + 20
        cy, cx = SENSOR[0] // 2, SENSOR[1] // 2
        return p[cy - m:cy + m, cx - m:cx + m]

    fig = plt.figure(figsize=(13, 9.2))
    paneles = [
        (x, "Escena"),
        (recorte_psf(psf_dibujo), "Máscara dibujada\n(PSF que cree la máquina)"),
        (recorte_psf(psf_real), "Máscara perforada a mano\n(PSF real)"),
        (b, "Lo que registra el sensor"),
        (r_dib, f"Reconstruida con la PSF del dibujo\n{p_dib:.1f} dB"),
        (r_man, f"Reconstruida con la PSF medida\n{p_man:.1f} dB"),
    ]
    for i, (img, titulo) in enumerate(paneles):
        ax = fig.add_subplot(3, 3, i + 1)
        ax.imshow(img, cmap="gray", vmin=0, vmax=img.max() if i in (1, 2, 3) else 1)
        ax.set_title(titulo, fontsize=10)
        ax.axis("off")
    ax = fig.add_subplot(3, 1, 3)
    e_arr = np.array([f[0] for f in filas])
    ax.plot(e_arr, [f[2] for f in filas], "o-", color="#1f6f5c", label="PSF medida de la placa real")
    ax.plot(e_arr, [f[1] for f in filas], "o-", color="#b5452f", label="PSF del dibujo")
    ax.axvspan(50, 100, color="0.9", zorder=0)
    ax.text(70, 14.6, "grosor de\nun cabello", ha="center", va="center", fontsize=9, color="0.35")
    ax.set_xscale("symlog", linthresh=6)
    ax.set_xlim(0, 230)
    ax.set_xticks(e_arr)
    ax.set_xticklabels([str(e) for e in e_arr])
    ax.set_xlabel("Error típico de posición de cada agujero (µm)   ·   1 píxel = 12,4 µm")
    ax.set_ylabel("Calidad (PSNR, dB)")
    ax.legend(frameon=False)
    ax.grid(alpha=0.3)
    fig.suptitle("El error de la mano: 24 agujeros de 0,15 mm en aluminio, a 2 mm del sensor", fontsize=12)
    fig.tight_layout()
    fig.savefig(os.path.join(SALIDA, "error_de_mano.png"), dpi=110)


if __name__ == "__main__":
    main()
