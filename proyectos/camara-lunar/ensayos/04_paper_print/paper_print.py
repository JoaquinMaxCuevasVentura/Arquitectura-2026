"""Paper Print: pasar una serie de imágenes por el papel y volver.

Como los Paper Prints anteriores a 1912, cuando las películas se registraban
copiadas cuadro por cuadro en tiras de papel, este programa hace dos cosas:

  imprimir   Arma pliegos imprimibles (PNG y un PDF a tamaño real) con los
             cuadros dispuestos en tiras, con perforaciones, numeración y
             leyenda de borde. Cada pliego lleva cuatro marcadores ArUco en las
             esquinas y un manifiesto JSON con la posición de cada cuadro en mm.

  recuperar  Lee el escaneo o la foto de los pliegos impresos, encuentra los
             marcadores, endereza cada pliego y recorta los cuadros. Opcionalmente
             vuelve a armar un video.

Ejemplos:
  python paper_print.py imprimir --cuadros carpeta/ --salida pliegos/
  python paper_print.py imprimir --video toma.mp4 --cada 6 --salida pliegos/
  python paper_print.py recuperar --manifiesto pliegos/manifiesto.json \
      --escaneos escaneo_01.jpg escaneo_02.jpg --salida recuperados/ --video-salida vuelta.mp4

Requiere numpy, opencv-python-headless (5.x o 4.7+) y pillow.
"""

import argparse
import json
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

DICCIONARIO = cv2.aruco.DICT_4X4_250
PAPELES = {"A4": (210.0, 297.0), "A3": (297.0, 420.0), "carta": (215.9, 279.4)}
MARCADOR_MM = 14.0
MARGEN_MM = 8.0


def fuente(tam_px):
    for ruta in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "/Library/Fonts/Arial.ttf", "C:/Windows/Fonts/arial.ttf"):
        if os.path.exists(ruta):
            return ImageFont.truetype(ruta, tam_px)
    return ImageFont.load_default(size=tam_px)


def leer_cuadros(args):
    """Devuelve una lista de (nombre, imagen RGB uint8)."""
    cuadros = []
    if args.video:
        cap = cv2.VideoCapture(args.video)
        i = 0
        while True:
            ok, bgr = cap.read()
            if not ok:
                break
            if i % args.cada == 0:
                cuadros.append((f"{os.path.basename(args.video)}#{i}", bgr[..., ::-1].copy()))
            i += 1
        cap.release()
    else:
        nombres = sorted(n for n in os.listdir(args.cuadros)
                         if n.lower().endswith((".png", ".jpg", ".jpeg", ".tif", ".tiff")))
        for n in nombres:
            cuadros.append((n, np.asarray(Image.open(os.path.join(args.cuadros, n)).convert("RGB"))))
    if args.max:
        cuadros = cuadros[:args.max]
    if not cuadros:
        sys.exit("No se encontraron cuadros.")
    return cuadros


def esquinas_marcadores(ancho, alto):
    """Centro de cada marcador (mm), en orden: sup-izq, sup-der, inf-der, inf-izq."""
    m = MARGEN_MM + MARCADOR_MM / 2
    return [(m, m), (ancho - m, m), (ancho - m, alto - m), (m, alto - m)]


def imprimir(args):
    cuadros = leer_cuadros(args)
    ancho, alto = PAPELES[args.papel]
    dpi = args.dpi
    px = dpi / 25.4
    alto0, ancho0 = cuadros[0][1].shape[:2]
    aspecto = alto0 / ancho0

    # Tira: perforación (5 mm) | cuadro | perforación (5 mm). Entre tiras, 4 mm.
    perf = 5.0
    cw = args.ancho_cuadro
    ch = cw * aspecto
    tira = cw + 2 * perf
    sep_v = 3.0
    x0 = MARGEN_MM
    y0 = MARGEN_MM + MARCADOR_MM + 4
    y1 = alto - MARGEN_MM - MARCADOR_MM - 4
    columnas = int((ancho - 2 * MARGEN_MM + 4) // (tira + 4))
    filas = int((y1 - y0 + sep_v) // (ch + sep_v))
    por_pliego = columnas * filas
    if por_pliego == 0:
        sys.exit("El cuadro no entra en el pliego: reduce --ancho-cuadro.")
    pliegos = (len(cuadros) + por_pliego - 1) // por_pliego
    if pliegos * 4 > 250:
        sys.exit("Demasiados pliegos para los marcadores disponibles (máx. 62).")
    sobra = ancho - 2 * MARGEN_MM - (columnas * tira + (columnas - 1) * 4)
    x0 += sobra / 2

    os.makedirs(args.salida, exist_ok=True)
    dic = cv2.aruco.getPredefinedDictionary(DICCIONARIO)
    f_chica = fuente(max(int(2.2 * px), 8))
    f_borde = fuente(max(int(2.0 * px), 8))
    manifiesto = {"papel": args.papel, "papel_mm": [ancho, alto], "dpi": dpi,
                  "marcador_mm": MARCADOR_MM, "cuadro_px": [ancho0, alto0],
                  "titulo": args.titulo, "pliegos": []}
    imagenes = []
    for p in range(pliegos):
        hoja = Image.new("RGB", (round(ancho * px), round(alto * px)), "white")
        d = ImageDraw.Draw(hoja)
        marc = []
        for k, (cx, cy) in enumerate(esquinas_marcadores(ancho, alto)):
            ident = 4 * p + k
            lado = round(MARCADOR_MM * px)
            img = cv2.aruco.generateImageMarker(dic, ident, lado)
            mx, my = round((cx - MARCADOR_MM / 2) * px), round((cy - MARCADOR_MM / 2) * px)
            hoja.paste(Image.fromarray(img).convert("RGB"), (mx, my))
            # Esquinas reales tras redondear a píxeles de impresión (sup-izq, sup-der, inf-der, inf-izq).
            esq = [(mx, my), (mx + lado, my), (mx + lado, my + lado), (mx, my + lado)]
            marc.append({"id": ident, "esquinas_mm": [[u / px, v / px] for u, v in esq]})
        d.text((round((MARGEN_MM + MARCADOR_MM + 4) * px), round(MARGEN_MM * px)),
               f"{args.titulo}  ·  pliego {p + 1}/{pliegos}  ·  {dpi} ppp  ·  imprimir al 100 %",
               fill="black", font=f_chica)
        registro = []
        for i in range(por_pliego):
            n = p * por_pliego + i
            if n >= len(cuadros):
                break
            col, fila = divmod(i, filas)
            tx = x0 + col * (tira + 4)
            ty = y0 + fila * (ch + sep_v)
            # Perforaciones a los lados, como en la película.
            for lado_x in (tx + 1.2, tx + tira - perf + 1.2):
                paso = 4.75
                yy = ty
                while yy + 2.8 <= ty + ch:
                    d.rounded_rectangle([lado_x * px, yy * px, (lado_x + 2.6) * px, (yy + 2.8) * px],
                                        radius=0.5 * px, fill=(30, 30, 30))
                    yy += paso
            nombre, img = cuadros[n]
            im = Image.fromarray(img)
            if args.bn:
                im = im.convert("L").convert("RGB")
            fx, fy, fw, fh = round((tx + perf) * px), round(ty * px), round(cw * px), round(ch * px)
            hoja.paste(im.resize((fw, fh), Image.LANCZOS), (fx, fy))
            d.text(((tx + perf) * px, (ty + ch + 0.3) * px), f"{n + 1:03d}", fill="black", font=f_borde)
            registro.append({"n": n + 1, "origen": nombre, "x_mm": fx / px, "y_mm": fy / px,
                             "ancho_mm": fw / px, "alto_mm": fh / px})
        # Leyenda de borde vertical, como el edge lettering de la película.
        leyenda = Image.new("RGB", (round((alto - 2 * MARGEN_MM - 2 * MARCADOR_MM - 8) * px),
                                    round(2.8 * px)), "white")
        ImageDraw.Draw(leyenda).text((0, 0), f"{args.titulo.upper()}  ·  PAPER PRINT  ·  "
                                     f"CUADROS {registro[0]['n']:03d}–{registro[-1]['n']:03d}",
                                     fill=(90, 90, 90), font=f_borde)
        leyenda = leyenda.rotate(90, expand=True)
        hoja.paste(leyenda, (round((ancho - MARGEN_MM + 1.5) * px) - leyenda.width,
                             round((MARGEN_MM + MARCADOR_MM + 4) * px)))
        ruta = os.path.join(args.salida, f"pliego_{p + 1:02d}.png")
        hoja.save(ruta, dpi=(dpi, dpi))
        imagenes.append(hoja)
        manifiesto["pliegos"].append({"pliego": p + 1, "archivo": os.path.basename(ruta),
                                      "marcadores": marc, "cuadros": registro})
    imagenes[0].save(os.path.join(args.salida, "pliegos.pdf"), save_all=True,
                     append_images=imagenes[1:], resolution=dpi)
    with open(os.path.join(args.salida, "manifiesto.json"), "w") as f:
        json.dump(manifiesto, f, indent=1, ensure_ascii=False)
    print(f"{len(cuadros)} cuadros en {pliegos} pliego(s) {args.papel}, {por_pliego} por pliego "
          f"({columnas} tiras × {filas}). Salida en {args.salida}")


def recuperar(args):
    with open(args.manifiesto) as f:
        man = json.load(f)
    por_id = {}
    for pl in man["pliegos"]:
        for m in pl["marcadores"]:
            por_id[m["id"]] = (pl["pliego"], m["esquinas_mm"])
    detector = cv2.aruco.ArucoDetector(cv2.aruco.getPredefinedDictionary(DICCIONARIO),
                                       cv2.aruco.DetectorParameters())
    os.makedirs(args.salida, exist_ok=True)
    w0, h0 = man["cuadro_px"]
    recuperados = {}
    informe = []
    for ruta in args.escaneos:
        gris = cv2.imread(ruta, cv2.IMREAD_GRAYSCALE)
        color = cv2.imread(ruta, cv2.IMREAD_COLOR)
        if gris is None:
            print(f"No se pudo leer {ruta}")
            continue
        esquinas, ids, _ = detector.detectMarkers(gris)
        if ids is None:
            print(f"{ruta}: no se encontraron marcadores")
            continue
        por_pliego = {}
        for c, i in zip(esquinas, ids.ravel()):
            if int(i) in por_id:
                pl, esq_mm = por_id[int(i)]
                # OpenCV da las esquinas con el centro del píxel en coordenadas enteras.
                por_pliego.setdefault(pl, []).append((c.reshape(4, 2) + 0.5, esq_mm))
        for pl, pares in por_pliego.items():
            if len(pares) < 2:
                print(f"{ruta}: pliego {pl} con {len(pares)} marcador(es); hacen falta al menos 2")
                continue
            src = np.concatenate([p[0] for p in pares]).astype(np.float32)
            dst = np.array([q for p in pares for q in p[1]], np.float32)  # en mm
            H, _ = cv2.findHomography(src, dst, cv2.RANSAC, 0.3)  # escaneo -> mm del pliego
            proy = cv2.perspectiveTransform(src.reshape(-1, 1, 2), H).reshape(-1, 2)
            err = float(np.sqrt(((proy - dst) ** 2).sum(1)).mean())
            informe.append({"escaneo": os.path.basename(ruta), "pliego": pl,
                            "marcadores": len(pares), "error_reproyeccion_mm": round(err, 3)})
            hoja = next(h for h in man["pliegos"] if h["pliego"] == pl)
            recorte = args.recorte_mm
            for q in hoja["cuadros"]:
                x, y = q["x_mm"] + recorte, q["y_mm"] + recorte
                w, h = q["ancho_mm"] - 2 * recorte, q["alto_mm"] - 2 * recorte
                # mm -> píxel del cuadro (centro del píxel en coordenadas enteras): un solo remuestreo.
                A = np.array([[w0 / w, 0, -x * w0 / w - 0.5],
                              [0, h0 / h, -y * h0 / h - 0.5],
                              [0, 0, 1]])
                M = A @ H @ np.array([[1, 0, 0.5], [0, 1, 0.5], [0, 0, 1]])  # píxel del escaneo -> borde
                cuadro = cv2.warpPerspective(color, M, (w0, h0), flags=cv2.INTER_CUBIC,
                                             borderValue=(255, 255, 255))
                cv2.imwrite(os.path.join(args.salida, f"cuadro_{q['n']:03d}.png"), cuadro)
                recuperados[q["n"]] = cuadro
    with open(os.path.join(args.salida, "informe.json"), "w") as f:
        json.dump({"pliegos": informe, "cuadros_recuperados": len(recuperados)}, f, indent=1,
                  ensure_ascii=False)
    total = sum(len(p["cuadros"]) for p in man["pliegos"])
    print(f"{len(recuperados)} de {total} cuadros recuperados. "
          + " | ".join(f"pliego {r['pliego']}: {r['marcadores']} marcadores, "
                       f"error {r['error_reproyeccion_mm']} mm" for r in informe))
    if args.video_salida and recuperados:
        vw = cv2.VideoWriter(args.video_salida, cv2.VideoWriter_fourcc(*"mp4v"), args.fps, (w0, h0))
        for n in sorted(recuperados):
            vw.write(recuperados[n])
        vw.release()
        print(f"Video: {args.video_salida}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    a = sub.add_parser("imprimir", help="armar pliegos imprimibles")
    origen = a.add_mutually_exclusive_group(required=True)
    origen.add_argument("--cuadros", help="carpeta con imágenes (se ordenan por nombre)")
    origen.add_argument("--video", help="archivo de video")
    a.add_argument("--cada", type=int, default=1, help="con --video, tomar 1 de cada N cuadros")
    a.add_argument("--max", type=int, default=0, help="usar como máximo N cuadros")
    a.add_argument("--papel", choices=PAPELES, default="A4")
    a.add_argument("--dpi", type=int, default=300)
    a.add_argument("--ancho-cuadro", type=float, default=40.0, help="ancho de cada cuadro en mm")
    a.add_argument("--bn", action="store_true", help="imprimir en blanco y negro")
    a.add_argument("--titulo", default="Jayri")
    a.add_argument("--salida", required=True)
    r = sub.add_parser("recuperar", help="recortar los cuadros de los escaneos")
    r.add_argument("--manifiesto", required=True)
    r.add_argument("--escaneos", nargs="+", required=True)
    r.add_argument("--salida", required=True)
    r.add_argument("--recorte-mm", type=float, default=0.0, help="recortar este margen dentro de cada cuadro")
    r.add_argument("--video-salida")
    r.add_argument("--fps", type=float, default=12)
    args = ap.parse_args()
    imprimir(args) if args.orden == "imprimir" else recuperar(args)


if __name__ == "__main__":
    main()
