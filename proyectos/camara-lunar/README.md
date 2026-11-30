# Jayri

*Jayri* es la luna nueva en aymara: la luna que está pero no se ve, y que solo recibe la luz del sol. Es una cámara sucesora de MUNA, con un punto de partida: **una imagen no es una ventana**. Está hecha de plata o de litio, de una mano, de un tiempo y de un cálculo, y la cámara muestra todo eso en vez de esconderlo.

![Jayri P4: frente redondeado, bocina elevada y plancha abierta en su lugar, con el soporte doblado al costado](jayri/prototipo/P4.jpg)

El proyecto tiene dos cuerpos que comparten caja y estenopo:

- **Jayri de plata.** Negativos de papel y latas solarigráficas: la imagen es plata que se ennegrece.
- **Jayri de litio.** Un sensor sin lente con una placa de aluminio perforada a mano: la imagen es un cálculo que solo se resuelve con la huella medida de esa mano.

## Mapa

| Para… | Ir a |
|---|---|
| Entender por qué la cámara es así | [Marco conceptual: Jayri no es una ventana](concepto/marco.md), con nueve decisiones que salen del seminario de cine experimental |
| El nombre y sus alternativas | [Propuestas de nombre](nombre/propuestas.md) |
| Las rutas técnicas y sus fuentes | [Tres rutas](investigacion/rutas.md) · [Referencias verificadas](investigacion/referencias_verificadas.md) |
| Fabricar el prototipo | [Jayri P4, guía de taller](jayri/prototipo/README.md) · [Planos](jayri/prototipo/planos-P4.pdf) · [STEP, STL y DXF](jayri/prototipo/fabricacion.zip) · [Compras y cuenta geológica](jayri/prototipo/compras.md) |
| Ver de dónde sale la forma | [Lectura de las cuatro referencias](jayri/referencias.md) · [Seis alternativas en borrador](jayri/alternativas/README.md) · [P2 / P3](jayri/prototipo/comparacion_P2_P3.jpg) · [P3 / P4](jayri/prototipo/comparacion_P3_P4.jpg) |
| Ver qué se cambió respecto de P1 | [Revisión de la intervención de Codex](revision_codex.md) |
| La versión digital, sin estenopo | [Jayri de litio · L1](jayri/digital/README.md): Raspberry Pi HQ con máscara en un cartucho roscado, Pi Zero 2 W y celda 18650 |
| Ver la versión metálica imaginada | [Concepto formal](jayri/diseno.md) |
| Trabajar con agentes (Codex) | [Criterios del proyecto](AGENTS.md) · [Entorno](entorno.md) |

## Ensayos

| Ensayo | Estado | Hallazgo principal |
|---|---|---|
| [1. Latas solarigráficas](ensayos/01_latas_solarigraficas/guia.md) | Guía lista; falta armarlas | En La Paz, **una lata que mira al norte no graba nada entre noviembre y febrero**, así que para empezar ahora hay que mirar al sur. Incluye la serie de deterioro del papel y la variante enterrada |
| [2. Sin lente, en la computadora](ensayos/02_sin_lente_en_computadora/README.md) | Hecho | Si se reconstruye con la PSF del dibujo, la imagen no desaparece: **se descompone**. La luna llena sirve para calibrar cada placa |
| [3. Fachada con *shift*](ensayos/03_fachada_con_shift/README.md) | Protocolo listo; falta imprimir P4 | El estenopo a +10 mm sube el borde superior del encuadre de 36° a 42°. El par no da volumen estéreo |
| [4. Paper Print](ensayos/04_paper_print/README.md) | Hecho y probado | Cualquier serie de imágenes se imprime en pliegos con perforaciones y marcadores y se recupera con 0,06 px de corrimiento medio desde un escáner y 0,34 px desde una foto de celular. Lo que se pierde por el camino es grano y contraste |
| [5. Parpadeo y pliegue](ensayos/05_parpadeo/README.md) | Hecho | Visor sin instalación, como Jacobs: alterna dos tomas o pliega una en cuatro |

## Próximos pasos

1. **Armar las latas** y exponerlas mirando al sur, de la luna nueva del 8 de diciembre a la del 7 de enero.
2. **Imprimir una probeta del P4**: la guía, la lengüeta y la plancha con su terciopelo sobre el poste y un trozo de bocina. Medir el juego real antes de imprimir el cuerpo entero.
3. **Calibrar una placa** con la luna llena del 23 de diciembre (21:28, hora de Bolivia), cuando haya sensor.
4. **Armar Jayri de litio (L1)**: medir la cámara HQ real, generar la rosca del cartucho y elegir el módulo de carga ([L1](jayri/digital/README.md)). Quedan pendientes un chasis con cortina para varias hojas y un riel estéreo.
5. **Elegir una dirección entre las [seis alternativas](jayri/alternativas/README.md)** y revisar la forma del P4 contra las referencias ([lectura](jayri/referencias.md)). Quedan abiertos tres puntos: el pomo con excéntrica, el soporte al costado en vez de detrás y la versión metálica.
