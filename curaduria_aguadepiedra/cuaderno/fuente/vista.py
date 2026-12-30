#!/usr/bin/env python3
"""Vista general de los pliegos sobre gris. Uso: vista.py pliegos.pdf salida.jpg (necesita pdftoppm)"""
import glob, subprocess, sys, tempfile
from PIL import Image
with tempfile.TemporaryDirectory() as d:
    subprocess.run(["pdftoppm", "-r", "62", "-png", sys.argv[1], d + "/s"], check=True)
    ims = [Image.open(f).convert("RGB") for f in sorted(glob.glob(d + "/s-*.png"))]
    w, h = ims[0].size; C, m, g = 4, 70, 34
    filas = -(-len(ims) // C)
    hoja = Image.new("RGB", (2 * m + C * w + (C - 1) * g, 2 * m + filas * h + (filas - 1) * g), (201, 200, 196))
    for k, im in enumerate(ims):
        hoja.paste(im, (m + (k % C) * (w + g), m + (k // C) * (h + g)))
    hoja.save(sys.argv[2], quality=86); print(hoja.size)
