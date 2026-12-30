#!/usr/bin/env python3
"""Divide el PDF de pliegos en páginas sueltas: cubierta, interior en orden y contracubierta. Uso: paginas.py pliegos.pdf paginas.pdf"""
import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import NameObject, RectangleObject

w = PdfWriter()
w.append(PdfReader(sys.argv[1]))
pls = list(w.pages)
W, H = float(pls[0].mediabox.width), float(pls[0].mediabox.height)
orden = [(0, 1)] + [(i, m) for i in range(1, len(pls)) for m in (0, 1)] + [(0, 0)]
n = len(pls)
for i, m in orden:
    w.add_blank_page(W / 2, H)
    p = w.pages[-1]
    for k in ("/Contents", "/Resources", "/Annots", "/Group"):      # las dos mitades comparten contenido, imágenes y fuentes
        if k in pls[i]:
            p[NameObject(k)] = pls[i].raw_get(k)
    caja = RectangleObject((m * W / 2, 0, (m + 1) * W / 2, H))
    for k in ("mediabox", "cropbox", "trimbox", "bleedbox", "artbox"):
        setattr(p, k, caja)
for _ in range(n):
    w.remove_page(0)
w.add_metadata({"/Title": "Aguadepiedra / Caput lupinum. Cuaderno de investigación visual"})
w.write(sys.argv[2])
print(len(w.pages), "páginas")
