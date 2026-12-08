"""Dibuja los recuadros del manifest sobre cada original -> despiece/<id>.jpg"""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent.parent
m = json.loads((ROOT / "manifest.json").read_text())
out = ROOT / "despiece"; out.mkdir(exist_ok=True)
font = ImageFont.load_default(size=34)
for c in m["collages"]:
    im = Image.open(ROOT / c["archivo"]).convert("RGB")
    d = ImageDraw.Draw(im)
    for e in c["elementos"]:
        col = (0, 90, 255) if e["accion"] == "buscar" else (255, 140, 0)
        d.rectangle(e["bbox"], outline=col, width=5)
        x, y = e["bbox"][:2]
        d.rectangle([x, y, x + 40, y + 42], fill=col)
        d.text((x + 9, y + 2), e["id"], fill="white", font=font)
    im.save(out / f'{c["id"]}.jpg', quality=88)
    print(out / f'{c["id"]}.jpg')
