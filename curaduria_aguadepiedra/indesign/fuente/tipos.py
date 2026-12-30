#!/usr/bin/env python3
"""Convierte las fuentes web del cuaderno en TTF instalables. Todas tienen licencia SIL Open Font License 1.1."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

AQUI = Path(__file__).resolve().parent
WEB = AQUI.parent.parent / "cuaderno" / "fuente" / "tipos"
SAL = AQUI.parent / "Document fonts"
SAL.mkdir(exist_ok=True)


def nombres(f, familia, estilo, ps):
    n = f["name"]
    for i in (16, 17, 21, 22, 25):
        n.removeNames(nameID=i)
    basico = estilo in ("Regular", "Bold", "Italic")
    v = {1: familia if basico else f"{familia} {estilo}", 2: estilo if basico else "Regular", 3: f"{ps};cuaderno", 4: f"{familia} {estilo}", 6: ps}
    if not basico:
        v.update({16: familia, 17: estilo})
    for i, t in v.items():
        n.removeNames(nameID=i); n.setName(t, i, 3, 1, 0x409); n.setName(t, i, 1, 0, 0)


for archivo, familia, estilo, ps in (
        ("old-standard-tt-latin-400-normal", "Old Standard TT", "Regular", "OldStandardTT-Regular"),
        ("old-standard-tt-latin-400-italic", "Old Standard TT", "Italic", "OldStandardTT-Italic"),
        ("old-standard-tt-latin-700-normal", "Old Standard TT", "Bold", "OldStandardTT-Bold"),
        ("nothing-you-could-do-latin-400-normal", "Nothing You Could Do", "Regular", "NothingYouCouldDo")):
    f = TTFont(WEB / f"{archivo}.woff2"); f.flavor = None
    nombres(f, familia, estilo, ps); f.save(SAL / f"{ps}.ttf")
for estilo, peso in (("Regular", 400), ("SemiBold", 600), ("ExtraBold", 800)):
    f = instantiateVariableFont(TTFont(WEB / "archivo-latin-standard-normal.woff2"), {"wght": peso, "wdth": 87.5}); f.flavor = None
    f["OS/2"].usWeightClass, f["OS/2"].usWidthClass = peso, 4
    f["OS/2"].fsSelection = f["OS/2"].fsSelection & ~0x61 | (0x40 if peso == 400 else 0); f["head"].macStyle = 0
    if "STAT" in f:
        del f["STAT"]
    nombres(f, "Archivo SemiCondensed", estilo, f"ArchivoSemiCondensed-{estilo}"); f.save(SAL / f"ArchivoSemiCondensed-{estilo}.ttf")
print(*sorted(x.name for x in SAL.glob("*.ttf")), sep="\n")
