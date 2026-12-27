# Ensayo 5: parpadeo y pliegue

Este ensayo prueba dos operaciones de Ken Jacobs sobre imágenes de Jayri (ver [`../../concepto/marco.md`](../../concepto/marco.md), decisión 5):

- **Parpadeo (*Capitalism: Slavery*, 2006).** Dos fotos fijas tomadas desde puntos de vista apenas distintos, alternadas rápido, producen volumen sin que nada se mueva.
- **Pliegue (*Disorient Express*, 1996).** Una imagen partida y espejada en cuatro aplana la profundidad: el avance hacia el fondo se vuelve un dibujo que se abre sobre la superficie.

## Cómo se usa

Abre [`visor.html`](visor.html) en el navegador, con doble clic: no necesita instalar nada ni conexión a internet.

- **Imágenes.** Elige un par incluido o carga dos imágenes propias, con los botones o arrastrándolas al lienzo.
- **Modos:** parpadeo A↔B, fundido, diferencia |A − B|, o una sola imagen.
- **Frecuencia:** de 0,5 a 24 Hz. Hay una opción para meter un instante de negro entre cuadros, como un obturador.
- **Alinear B sobre A.** Se mueve B con los controles o con las flechas del teclado, de a 1 px. En el parpadeo estéreo, el corrimiento horizontal elige qué plano queda quieto.
- **Pliegue en cuatro.** Se elige el punto de pliegue y una deriva que lo hace moverse con el tiempo. Se combina con cualquier modo.
- **Dirección con parámetros**, por ejemplo `visor.html?a=foto1.jpg&b=foto2.jpg&hz=6&modo=parpadeo`, para dejar una pieza armada.

**Advertencia:** el parpadeo entre 3 y 30 Hz puede provocar crisis en personas con epilepsia fotosensible. Si se muestra a público, hay que avisar.

## Pares incluidos

| Par | Qué muestra |
|---|---|
| Error de la mano: PSF del dibujo / PSF medida | Las dos reconstrucciones del caso "mano real" del [ensayo 2](../02_sin_lente_en_computadora/README.md). En parpadeo, la imagen salta entre lo que la máquina cree y lo que la mano hizo: la grilla de ventanas queda quieta y el cielo hierve |
| Paper Print: original / vuelta por el papel | El cuadro 07 de la prueba del [ensayo 4](../04_paper_print/README.md), antes y después de imprimirse y fotografiarse con celular. Sin corrimiento, el parpadeo deja ver solo la pérdida: grano, contraste y los rayos finos de la estrella |
| Jayri P3 en estéreo (modelo archivado) | Dos renders de la cámara desde 397 mm de distancia, separados 13,2 mm en horizontal (1/30 de la distancia). Alternados a 4–8 Hz, el cuerpo gana volumen, aunque ninguna de las dos imágenes se mueva. Los genera [`par_estereo_jayri.py`](par_estereo_jayri.py) con Blender |

## Lo que esto dice sobre el *shift*

El par de tomas del [ensayo 3](../03_fachada_con_shift/README.md), con el estenopo a 0 y a +10 mm, **no** produce volumen.

- **Por qué no:** la base vertical es de 10 mm, así que una fachada a 10 m se corre 0,055 mm en el papel. Eso es seis veces menos que el desenfoque del estenopo.
- **Qué se ve en parpadeo:** la imagen entera sube y baja. Es un "pliegue" del encuadre, no profundidad.
- **Cómo conseguir volumen:** hacen falta dos tomas separadas en horizontal alrededor de 1/30 de la distancia, es decir, unos 30 cm para una fachada a 10 m. Esa separación da 1,65 mm en el papel. Falta el riel para correr la cámara esa distancia.

## Sobre P5LIVE e hydra

La investigación proponía [P5LIVE](https://github.com/ffd8/P5LIVE) o [hydra](https://github.com/hydra-synth/hydra) para el parpadeo en vivo. Los dos existen y son buenos entornos de *live coding*, con licencia AGPL-3.0. Este visor hace lo que el proyecto necesita sin depender de ellos y sin conexión. Para una presentación en vivo con código, hydra sigue siendo una opción.
