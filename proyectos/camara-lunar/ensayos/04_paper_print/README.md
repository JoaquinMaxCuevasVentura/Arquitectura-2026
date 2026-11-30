# Ensayo 4: Paper Print, pasar por el papel y volver

Antes de 1912, en Estados Unidos una película no se podía registrar como tal, así que se copiaba cuadro por cuadro en una tira de papel fotográfico y se depositaba como una serie de fotografías. Décadas después, esas tiras se volvieron a fotografiar sobre película, y así se salvaron cientos de películas tempranas (ver [`../../concepto/marco.md`](../../concepto/marco.md), decisión 8).

Esta herramienta hace ese viaje con cualquier serie de imágenes de Jayri:

- las tomas crudas sin lente;
- los escaneos sucesivos de un papel solarigráfico que se deteriora;
- los pares para parpadeo;
- o los cuadros de un video.

Cada paso por el papel deja huella, y esa huella se puede medir.

![Ida y vuelta por el papel](resultados/ida_y_vuelta.png)

## Cómo se usa

**1. Armar los pliegos.** Se puede partir de una carpeta de imágenes, que se ordenan por nombre, o de un video, tomando uno de cada N cuadros:

```bash
python paper_print.py imprimir --cuadros mis_cuadros/ --salida pliegos/ --titulo "Jayri"
```

```bash
python paper_print.py imprimir --video toma.mp4 --cada 6 --salida pliegos/ --bn
```

La salida tiene tres cosas:

- un PNG por pliego, a 300 ppp;
- un `pliegos.pdf` a tamaño real;
- un `manifiesto.json` con la posición en mm de cada cuadro.

Los pliegos son A4 por defecto (`--papel A3` y `--papel carta` también sirven). Cada cuadro mide 40 mm de ancho (`--ancho-cuadro`). Los cuadros van en tiras con perforaciones, numeración y leyenda de borde, como en la película.

**2. Imprimir al 100 %**, sin "ajustar a la página". Las cuatro esquinas, con sus marcadores cuadrados, tienen que quedar enteras en el papel.

**3. Escanear o fotografiar** los pliegos. Sirve un escáner plano o una foto con celular tomada de frente y con luz pareja. No hace falta que la hoja esté derecha.

**4. Recuperar los cuadros:**

```bash
python paper_print.py recuperar --manifiesto pliegos/manifiesto.json --escaneos escaneo_*.jpg --salida recuperados/ --video-salida vuelta.mp4
```

El programa reconoce cada pliego por sus marcadores, aunque los escaneos lleguen desordenados o la hoja esté girada o en perspectiva. Endereza cada cuadro en un solo paso de remuestreo y lo guarda con su tamaño original. Basta con que se vean dos de los cuatro marcadores. Con `--video-salida` arma otra vez el video con los cuadros recuperados.

Requiere Python 3 con `numpy`, `opencv-python-headless` y `pillow`.

## Prueba sin impresora

[`probar.py`](probar.py) hace todo el recorrido en la computadora:

1. Genera 24 cuadros de prueba: una luna que recorre sus fases, una estrella de Siemens para medir resolución y el número de cuadro.
2. Arma los pliegos.
3. Simula la impresión: ganancia de punto y papel no del todo blanco.
4. Simula dos lecturas:
   - **un escáner**, con la hoja girada 2,3°;
   - **una foto con celular**, con perspectiva, 75% de la resolución y luz despareja.
5. Recupera los cuadros y los compara con los originales.

| Lectura | Cuadros recuperados | Corrimiento medio (máx.) | Parecido con el original (PSNR) | Error en los marcadores |
|---|---|---|---|---|
| Escáner | 24 de 24 | 0,06 px (0,15) | 25,4 dB | 0,04 mm |
| Foto con celular | 24 de 24 | 0,34 px (0,51) | 22,8 dB | 0,08–0,09 mm |

El corrimiento está medido en píxeles del cuadro original, de 320 × 240 px. Lo que se pierde por el camino no es la posición, sino **grano, contraste y nitidez**: la estrella de Siemens pierde los rayos más finos del centro. Esa pérdida es justamente la huella del papel. Si se repite el viaje varias veces, se acumula: es la "amnesia material" del soporte.

## Para qué sirve en Jayri

- **Imprimir el ruido.** Las tomas crudas sin lente parecen ruido. Se imprimen, se escanean y se reconstruyen después. La pregunta es si el papel destruye la información que el cálculo necesita.
- **Series de deterioro.** Los escaneos del mismo papel solarigráfico en los días 0, 7, 30 y 90 se arman como una tira y se ven como película.
- **Pliegos como obra.** El pliego mismo, con sus perforaciones y su leyenda de borde, es una pieza que se puede exponer. Es el "Paper Print" de Jayri.

## Sobre las herramientas citadas en la investigación

En la búsqueda de GitHub del 30-11-2026, `jessenelson/paper-to-film`, `Film-and-Video-Lab/print-scanner`, `kitschpatrol/mov-to-print` y `cinely/kinograph` **no existen**. Por eso esta herramienta se escribió desde cero.

El escáner abierto de película cuadro a cuadro sí existe, pero bajo otro nombre: es [matthewepler/kinograph](https://github.com/matthewepler/kinograph). Sirve si algún día hay que escanear película física, no papel.
