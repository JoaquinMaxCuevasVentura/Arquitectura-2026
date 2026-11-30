"""Reconstrucción de imágenes sin lente por ADMM con variación total.

Modelo de la cámara: la medición b es la convolución de la escena v con la
huella de luz de la máscara (PSF), recortada al tamaño del sensor:

    b = C (h * v) + ruido

Se resuelve

    min_v  1/2 ||C (h * v) - b||^2  +  tau ||grad v||_1   con  v >= 0

separando variables como en Antipa et al., "DiffuserCam: lensless single-exposure
3D imaging", Optica 5(1), 2018. Implementación propia, solo con numpy.
"""

import numpy as np


def _pad(x, shape):
    """Centra x dentro de un arreglo de ceros de tamaño shape."""
    out = np.zeros(shape, dtype=x.dtype)
    r0 = (shape[0] - x.shape[0]) // 2
    c0 = (shape[1] - x.shape[1]) // 2
    out[r0:r0 + x.shape[0], c0:c0 + x.shape[1]] = x
    return out


def _crop(x, shape):
    """Recorta el centro de x al tamaño shape."""
    r0 = (x.shape[0] - shape[0]) // 2
    c0 = (x.shape[1] - shape[1]) // 2
    return x[r0:r0 + shape[0], c0:c0 + shape[1]]


def _grad(v):
    return np.stack([np.roll(v, -1, 0) - v, np.roll(v, -1, 1) - v])


def _grad_adj(u):
    return (np.roll(u[0], 1, 0) - u[0]) + (np.roll(u[1], 1, 1) - u[1])


def admm(medicion, psf, n_iter=100, mu1=1e-6, mu2=1e-5, mu3=4e-5, tau=1e-4):
    """Reconstruye un canal.

    medicion y psf: arreglos 2D del mismo tamaño (el del sensor).
    La psf se normaliza por su norma y la medición por su máximo.
    Devuelve la escena estimada, del tamaño del sensor.
    """
    b = medicion.astype(np.float64)
    b = b / b.max()
    h = psf.astype(np.float64)
    h = h / np.linalg.norm(h)

    sensor = b.shape
    full = (2 * sensor[0], 2 * sensor[1])  # dominio ampliado: evita bordes circulares

    H = np.fft.rfft2(np.fft.ifftshift(_pad(h, full)))
    Hc = np.conj(H)

    def conv(x):
        return np.fft.irfft2(np.fft.rfft2(x) * H, s=full)

    def conv_adj(x):
        return np.fft.irfft2(np.fft.rfft2(x) * Hc, s=full)

    lap = np.zeros(full)
    lap[0, 0] = 4
    lap[0, 1] = lap[1, 0] = lap[0, -1] = lap[-1, 0] = -1
    PtP = np.real(np.fft.rfft2(lap))

    CtC = _pad(np.ones(sensor), full)
    Ctb = _pad(b, full)
    v_den = mu1 * np.abs(H) ** 2 + mu2 * PtP + mu3

    v = np.zeros(full)
    u = np.zeros((2,) + full)
    x = np.zeros(full)
    w = np.zeros(full)
    xi = np.zeros(full)
    eta = np.zeros((2,) + full)
    rho = np.zeros(full)

    Hv = conv(v)
    Pv = _grad(v)
    for _ in range(n_iter):
        z = Pv + eta / mu2
        u = np.sign(z) * np.maximum(np.abs(z) - tau / mu2, 0)
        x = (xi + mu1 * Hv + Ctb) / (CtC + mu1)
        w = np.maximum(rho / mu3 + v, 0)
        num = mu3 * w - rho + _grad_adj(mu2 * u - eta) + conv_adj(mu1 * x - xi)
        v = np.fft.irfft2(np.fft.rfft2(num) / v_den, s=full)
        Hv = conv(v)
        Pv = _grad(v)
        xi += mu1 * (Hv - x)
        eta += mu2 * (Pv - u)
        rho += mu3 * (v - w)

    return _crop(np.maximum(v, 0), sensor)


def para_mostrar(img, gamma=2.2, percentil=99.5):
    """Normaliza un arreglo (2D o RGB) a 8 bits para guardarlo como PNG."""
    img = np.maximum(img, 0)
    tope = np.percentile(img, percentil)
    img = np.clip(img / tope, 0, 1) ** (1 / gamma)
    return (img * 255).round().astype(np.uint8)
