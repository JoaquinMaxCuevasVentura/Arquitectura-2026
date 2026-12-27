# Jayri · borradores de alternativas formales

Fecha: 30-11-2026. Son seis direcciones de forma en borrador. Cada una tiene dos cuerpos: la versión de **papel**, con estenopo y plancha, y su hermana **digital**, con Raspberry Pi y sin estenopo. Son volumetrías para comparar masas, gestos y familias, no piezas de taller.

Todas respetan el mismo núcleo:

- **Papel:** cámara oscura de 69 × 90 mm, papel de 64 × 84 a 55 mm del estenopo, 10 mm de *shift* y carga por detrás.
- **Digital:** lugar para la cámara HQ (38 × 38 mm), una Pi Zero 2 W (65 × 30 mm) y una celda 18650.

![Seis alternativas, papel y digital](alternativas.jpg)

Se regeneran con [`alternativas.py`](alternativas.py) (CadQuery) y [`render_alternativas.py`](render_alternativas.py) (Blender o `bpy`).

## Las seis direcciones

| | Idea | Dónde vive la plancha (papel) | Cómo es la digital | Referencias |
|---|---|---|---|---|
| **A · Bloque y soporte** | La línea de P3: frente claro, núcleo negro y soporte gris doblado. | Óvalo oscuro sobre un poste fijo en el frente. Tapa la bocina en las dos alturas y gira 90° hasta estacionarse abajo a la derecha, sobre un nicho rehundido que marca su lugar. | Caja apaisada: aletas a la izquierda, placa clara con montura moleteada a la derecha y el mismo soporte doblado | 1, 2, 3 y 4 repartidas |
| **B · Losa** | Un solo volumen claro de radios grandes, con un bloque escalonado y un rehundido vertical. | Disco dentro de un nicho circular del bloque, como el botón de la referencia 1. | Losa vertical y angosta: el anillo de la montura arriba, tangente al contorno, y el disparador en el rehundido de abajo | 1 |
| **C · Caja de cine** | Caja negra en dos zonas: aletas y montura. Allen visibles y pomo arriba. | Placa que corre en dos rieles. Abierta, se estaciona sobre las aletas. | La referencia 2 casi literal. Las aletas son un disipador real para la Pi | 2 |
| **D · Bocina** | Cuerpo mínimo y una bocina grande que manda, con pomos hexagonales. | Visera abatible en el borde superior de la bocina, como un párpado. | Cuerpo chico con bocina de parasol | 4 |
| **E · Fase** | El frente es un disco claro, una **luna llena**. La plancha es un disco oscuro, una **luna nueva** (*jayri*), que la eclipsa. | Corre por un surco circular grabado en el disco. A medio camino dibuja las fases sobre la bocina. | El mismo disco frente a la montura. La tapa se estaciona sobre el surco | Concepto y nombre |
| **F · Pirca** | Volumen en talud, nicho trapezoidal, dintel y plinto, como en un muro de piedra o un mojón. | Losa trapezoidal que sube y baja dentro del nicho, como una puerta de piedra. | Plataforma baja en talud con la montura en el nicho | Concepto del mojón, no las referencias |

## Comparación

| | A | B | C | D | E | F |
|---|---|---|---|---|---|---|
| Papel (ancho × alto × fondo, mm) | 125 × 118 × 84 | 110 × 112 × 77 | 126 × 122 × 78 | 86 × 132 × 111 | 108 × 108 × 76 | 132 × 128 × 74 |
| Fidelidad a las referencias | Alta, repartida | Alta en la 1 | Alta en la 2 | Alta en la 4 | Media | Baja: sale del concepto |
| Gesto de la plancha | Giro de 90° | Giro hacia un nicho | Deslizamiento | Abatimiento | Recorrido en arco | Deslizamiento vertical |
| Hermandad entre papel y digital | Fuerte (soporte, placa clara) | Fuerte (losa) | Fuerte (caja negra) | Media | **Muy fuerte (el disco)** | Fuerte (talud) |
| Lectura del concepto lunar | Indirecta | Indirecta | Ninguna | Indirecta | **Directa** | Ninguna (lee el mojón) |
| Dificultad de taller en PETG | Media | Alta (radios grandes, bloque) | Media (rieles) | Alta (bocina grande y visera) | Media (surco y disco grande) | Baja |
| Riesgo | Se lee como suma de piezas | Formas blandas que piden metal o resina | Copia de la referencia 2 | Visera frágil y voluminosa | Disco de Ø108 con mucho voladizo | Folklorizar: el propio seminario lo advierte |

## Recomendación

- **Para seguir trabajando: A.** Ya está modelada y verificada en el CAD, así que P4 (papel) y L1 (digital) se desarrollan en esta línea.
- **De E se toma una idea:** el **surco** que dibuja el recorrido de la plancha. P4 lo graba en el frente, junto al nicho, para que la plancha tenga un lugar legible aunque esté cerrada.
- **La alternativa con más proyecto es E · Fase.** Es la única donde el gesto de la cámara cuenta el nombre: cerrar es poner la luna nueva delante. Si te convence, el siguiente paso es llevar P4 y L1 a esa forma. Los mecanismos (poste, plancha con terciopelo, montura roscada y cartucho) se trasladan tal cual.
- **C sirve como control.** Muestra cuánto de la referencia 2 se puede tomar sin que la cámara sea una copia.
