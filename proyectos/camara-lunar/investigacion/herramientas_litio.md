# Herramientas para la cámara de dos capas

> Escrito el 30-11-2026, cuando la cámara llevaba impresora y sensor. De esta lista, la P6.1 usa **vpype** y nada más. Lo de impresoras, sensores y Raspberry Pi queda como antecedente.

Fecha: 30-11-2026. Son los repositorios que reunió Joaco para el cuerpo, las dos capas, la salida a la mano y el visor. Se verificaron con la búsqueda de GitHub: existencia, licencia y última actividad. La última columna dice qué hizo Jayri con cada uno.

## Verificación

| Para | Repositorio | Licencia | Qué se hizo |
|---|---|---|---|
| Cuerpo | `carolynz/poetry-camera-rpi` | — | Esa dirección no aparece en la búsqueda del 30-11-2026. El 27-12-2026 apareció [`bokito-studio/poetry-camera-rpi`](https://github.com/bokito-studio/poetry-camera-rpi), sin licencia declarada. No se comprobó si es el mismo proyecto o una copia |
| Cuerpo | `raspberrypi/picamera2` | BSD-2 | Se usó en L1. Para lo hallado se prefiere un sensor **pobre de verdad** a una cámara degradada por software (ver abajo) |
| Cuerpo | `nithishr/image_gen_experiments` | MIT | Referencia: una cámara virtual al estilo Paragraphica |
| Abajo | `bezineb5/temperature-camera` | MIT | Referencia para leer el **MLX90640**. Jayri suma la geometría `termica` (32 × 24, 55° × 35°) y lo lee con la biblioteca de Adafruit |
| Abajo | `makerportal/raspi-thermal-cam` | GPL-3.0 | Referencia, con la misma salvedad de licencia |
| Abajo | `makew0rld/didder` | GPL-3.0 | No hace falta por ahora: el tramado a 1 bit se resuelve en la impresora o con Pillow |
| Abajo | `evil-mad/stipplegen`, `plottertools/hatched` | LGPL-2.1, MIT | No se usan. Volver punteada la capa de abajo la confundiría con la de la máquina, y las dos capas no deben parecerse |
| Abajo | `ORB-HD/deface` | MIT | No hace falta con estos ojos (ver abajo). Queda anotado por si alguna vez se escanea una foto con gente |
| Encima | `DinoTools/python-overpy` | MIT | Pendiente. Desde aquí no se puede llegar a la Overpass API (la red del entorno la bloquea). Ver "Lo que falta" |
| Encima | `mvexel/overpass-api-python-wrapper` | sin licencia | Mejor `overpy`, que tiene licencia |
| Encima | `gboeing/osmnx` | MIT | Pendiente, igual que Overpass |
| Encima | `marceloprates/prettymaps` | **AGPL-3.0** | Mejor no incluirlo en el código de la cámara: la AGPL obliga a abrir todo el programa que lo use. Sirve como referencia |
| Encima | `piebro/plotting-maps` | MIT | Referencia del flujo de OpenStreetMap a plotter |
| Encima | `abey79/vpype` | MIT | **Adoptado.** `capas.svg_plotter` escribe el SVG para plotter con vpype: cada punto es un golpe de pluma, el texto va en letra Hershey de un solo trazo y hay cuatro capas (punteado, rayado, texto y registro) |
| Encima | `abey79/vsketch` | sin declarar en GitHub | No hace falta: el dibujo sale del cálculo, no de un boceto |
| Encima | `plottertools/vpype-js` | sin declarar en GitHub | Para un visor futuro en el navegador |
| Encima | `LoicGoulefert/occult` | MIT | Idea para después: que el terreno ocluya las líneas de la máquina en una capa aparte, como "lo que la máquina sabe que está tapado" |
| Encima | `rough-stuff/rough` | MIT | No se usa a propósito. La línea de la máquina no tiembla; el temblor lo pone la mano que raspa o calca |
| Salida | `M-Wham/m08f-printer` | MIT | **Adoptado como destino.** M08F: 203 dpi, A4, 1677 puntos útiles; su propio README pide imprimir PDF y no PNG. `capas.pdf_estencil` escribe un PDF A4 a escala 1:1 en negro puro, con opción de espejo |
| Salida | `xecaz/phomemo.tp88` | sin declarar en GitHub | Alternativa por Bluetooth para la TP88 (203 dpi, cabezal de 1728 puntos, espejo y modo tatuaje). Sin licencia declarada: usar, no copiar |
| Salida | `vivier/phomemo-tools`, `transcriptionstream/phomymo` | GPL-3.0, sin licencia | Para el ticket del acta en una M02 o similar |
| Salida | `python-escpos/python-escpos` | MIT | Para el colofón en una impresora de recibos ESC/POS |
| Salida | `evil-mad/axidraw`, `joansalasoler/vpype-gscrib` | GPL-2.0, GPL-3.0 | El SVG para plotter ya entra en vpype; `vpype-gscrib` lo pasa a G-code para un plotter casero o la tornamesa LD |
| Visor | `paperjs/paper.js` | sin declarar en GitHub (MIT en su sitio) | No hace falta: el visor usa el lienzo nativo |
| Visor | `Masth0/ScratchCard`, `tarymee/maskcard` | MIT, sin licencia | El visor ya hacía lo mismo con `destination-out`. Además, ahora **registra cada incisión** en JSON, como propuso Joaco |

## Tres decisiones

**1. La pobreza tiene que ser material, no un filtro.** Una cámara buena reducida por software a 12 o 768 píxeles vio todo antes de olvidarlo: el cuadro completo existió en memoria. En cambio, doce fotodiodos detrás de un estenopo, o un MLX90640, no pueden ver más. Por eso no hace falta `deface`. A 3 m, una cara cubre unos 4°, poco más de 2 píxeles del sensor térmico, y en el ojo de doce cabe entera en un píxel de 15°. La renuncia a mirar está en el sensor y no en una promesa del software.

**2. El ojo térmico es el más cercano a *jayri*.** Ve sin luz: funciona de noche, registra calor y materia, y apenas ve la luna. Una luna llena ocupa cerca del 8 % de un píxel, así que entibia un poco el cielo y nada más. La muestra [`illimani_termica`](../archivo/jayri/digital/muestras/illimani_termica/esgrafiado.html) muestra el cielo del Altiplano a unos −20 °C, el terreno a la temperatura del aire y la luna como un píxel apenas más tibio. Es una simulación, no una medición.

**3. El violeta sale de una impresora de esténcil.** El papel hectográfico de tatuaje imprime en violeta y transfiere por contacto. Con una M08F, la capa de la máquina se imprime en violeta a escala 1:1 y se pasa sobre la capa opaca. Es la misma tinta de las copias en carbónico y de los sellos. No hace falta plotter para la primera placa.

## Lo que falta

- **OpenStreetMap.** Con red, en la computadora de Joaco: consultar con `overpy` las calles, ríos, linderos y topónimos alrededor de la toma y guardarlos para usarlos sin red. Así la máquina puede proyectar en perspectiva lo que el mapa dice que hay ahí. Por ejemplo, el **río Choqueyapu**, que en el centro de La Paz corre embovedado bajo la calle. La máquina lo dibujaría punteado aunque nadie lo vea: otra cosa que está pero no se ve.
- Probar si la tinta hectográfica se transfiere a cera, a pastel al óleo y a grafito, y si se raspa junto con la capa opaca.
- Hacer el primer golpe de pluma real: velocidad, presión y tinta.
