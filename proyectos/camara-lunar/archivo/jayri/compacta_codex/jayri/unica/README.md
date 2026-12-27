# Jayri P5 · una sola cámara de plata y litio

La revisión **P5-C** desarrolla el husillo, la carga trasera y la instrumentación de la P5. Incluye una variante térmica y una de calco a mano a escala natural. [Ver comparación, planos, STEP, renders y pruebas](revision_compacta.md).

Es la propuesta de Joaco: en vez de dos cámaras, **una sola que hace las dos capas en la misma toma**.

- **Lo hallado, en plata.** Arriba está el núcleo óptico del [P3](../prototipo/README.md): estenopo a 55 mm de un papel de 60 × 80, *shift* de 0 a +10, bocina cónica y tapa concéntrica.
- **La propuesta de la máquina, en litio.** Abajo, una imprenta térmica de 80 mm saca por una ranura la **tira** con lo que la máquina supone que hay ahí. Va a escala 1:1 con el negativo y lleva dos agujeros de registro.
- **El ojo pobre.** Junto al estenopo, un sensor térmico de 24 × 32 píxeles registra calor y materia. Va al colofón de la tira, no a la imagen.
- **La mano.** La punta para raspar viene sujeta al costado. La bandeja recibe la copia de plata, la capa opaca y la tira violeta.

Es un **estudio de volumen con componentes**, verificado. Todavía no es una pieza de taller: las cotas de los componentes son de catálogo o supuestas, y todas están marcadas A MEDIR.

![Jayri P5: de cerca, con la bandeja y la tapa en la mesa, desde atrás, e interior con el mecanismo, el rollo, la Pi y las celdas](P5.jpg)

Se generan con [`unica.py`](unica.py) y se verifican con [`verificar_unica.py`](verificar_unica.py), en CadQuery 2.7. Los renders salen con el renderizador de las [alternativas](../alternativas/render_alternativas.py).

## Una toma

1. **Cargar a oscuras** el papel de 60 × 80. La puerta de atrás se abre hacia abajo sobre una bisagra y cierra arriba con un pestillo.
2. **Sobre el trípode, nivelar** y elegir la altura del *shift* con el pomo derecho.
3. **Elegir el alcance** con el pomo izquierdo: hasta dónde nombra la máquina, de la calle a la cordillera.
4. **Quitar la tapa.** Empieza la exposición de plata. Un sensor Hall detecta el imán de la tapa, y la máquina anota la hora y lee el GNSS, el rumbo y la inclinación, el aire y el ojo térmico.
5. **Poner la tapa.** Termina la exposición. La máquina calcula la propuesta para ese lugar, esa dirección, esa altura de *shift* y ese tiempo, y **la imprime**. La tira se arranca contra el borde dentado de la ranura y queda sobre la base.
6. **En el taller:**
   - revelar el negativo y copiarlo por contacto;
   - poner la copia en la bandeja y cubrirla con cera, pastel o grafito;
   - transferir la tira violeta con sus agujeros en los pernos;
   - **raspar con la punta** ([ensayo 6](../../ensayos/06_esgrafiado/README.md)).

El botón del medio hace una toma **solo de litio**, sin plata, o reimprime la última tira.

## Cómo se leyó la exploración de Joaco

| Imagen | Qué se tomó | Qué se adaptó o se dejó |
|---|---|---|
| **1 · Placa blanca, núcleo negro, soporte doblado y tira sobre la placa encerada** | Es la base de la P5, porque sigue la línea del P3. Se tomaron el frente blanco, el núcleo negro, el soporte gris doblado con su ranura de sombra, la tira que sale bajo el frente hacia la base, la placa encerada con la punta y el cordón trenzado (carga por USB-C en la base, todavía sin modelar) | El aro negro pintado del frente es acá la bocina con su tapa: no se agregó un aro decorativo. Los pomos hexagonales pasan a ser cilindros de aluminio, porque ahora son diales y no tornillos |
| **2 · Disco de aluminio con manivela** | El botón moleteado (pasa a ser el botón de arriba) y la ventana cuadrada chica (pasa a ser el ojo térmico) | La manivela sugiere un avance de película, y la P5 no tiene rollo de plata que avanzar: se dejó. El disco queda para la versión metálica |
| **3 · Caja ancha de aluminio** | Los dos pomos cilíndricos con el botón al medio, la punta sujeta al costado, la ranura de salida abajo y el estenopo de metal visible en el fondo del cono | La brida con cuatro tornillos ya está en el frente del P3, como cuatro Allen a ras |
| **4 · Caja blanca con cono rehundido y ventana de sensor** | La ventana del sensor junto al estenopo y el pestillo, que pasa a cerrar la puerta de atrás | El marco abierto de la base se llena: en la P5 la base del soporte guarda el litio |

## Qué tiene adentro (A MEDIR)

| Lugar | Componente | Nota |
|---|---|---|
| Núcleo | Cámara oscura del P3 (69 × 90 × 55), corredera con bocina, lámina del estenopo de plata o latón | El camino óptico es el del P3, sin cambios |
| Bolsillo del frente, sellado | MLX90640BAB girado 90°: 24 × 32 píxeles en 35° × 55°, vertical como el papel | Va fuera de la cámara oscura, porque cualquier fuga de luz vela el papel |
| Bolsillo superior | Módulo GNSS bajo 1 mm de PETG | Necesita ver el cielo |
| Arriba | Encoder del alcance (pomo izquierdo), mecanismo del *shift* (pomo derecho) y pulsador | El *shift* por pomo, con husillo o excéntrica, **queda por diseñar**. El P3 usa un pasador |
| Módulo de la imprenta (96 × 44 × 66) | Mecanismo térmico de 80 mm (576 puntos, 203 dpi), rollo de Ø 30, Raspberry Pi Zero 2 W, BNO055 y BME280 | La ranura mide 82 × 1,6 mm y tiene borde de corte dentado |
| Base del soporte (el litio) | Dos 18650 en serie (7,4 V), cargador 2S, reductor a 5 V, INA219 y tuerca 1/4-20 | La impresora pide picos de corriente; la Pi va con 5 V del reductor |
| Afuera | Punta para raspar y perforar, con dos grapas; bandeja de aluminio con un rebaje de 60 × 80 y dos pernos a ±33 mm | |

Mide **134 × 186 × 104 mm** con el soporte y la punta. El P3 mide 125 × 118 × 84.

## Lo que se verificó

`python verificar_unica.py`:

- **Encajes.** No hay interferencias entre 15 piezas y 9 componentes, con la corredera abajo y arriba.
- **Plata.** Los 18 rayos del estenopo a las esquinas, los bordes y el centro del papel pasan libres en las dos alturas. El GNSS y el ojo térmico quedan fuera de la cámara oscura.
- **Ojo térmico.** Ve sus 35° × 55° completos, sin tocar el frente, la bocina (abajo o arriba), los pomos, el soporte ni la punta.
- **Tira.** Pasa libre por la ranura, sin rozar el módulo ni el borde de corte.
- **Registro.** Los pernos de la bandeja están a ±33 mm, donde la tira imprime sus agujeros. Las dos medidas salen de la misma constante del software (`capas.TIRA`).

## El software ya la sostiene

`jayri_litio.py` y `capas.py` ([Jayri de litio](../digital/README.md)) generan, para una toma en la geometría `plata`, la tira de 80 mm:

- arriba, la propuesta a escala 1:1 con las cruces y los dos agujeros de registro;
- una línea de corte;
- el colofón: el acta (con la duración de la exposición), lo que vio el ojo térmico como una grilla de 24 × 32 y la línea del litio.

Sale como `tira.png` y como `tira.bin`, listo para mandar a la impresora por ESC/POS. Las pruebas comprueban que el ESC/POS vuelve idéntico. Ejemplo: [la tira del Illimani](../digital/muestras/illimani_plata/tira.png).

## Riesgos que hay que ensayar antes del taller

1. **El papel de esténcil en una impresora de 80 mm.** El papel hectográfico de tatuaje tiene varias capas y es más grueso que el de recibos, así que puede no pasar o no transferir. Plan B: papel térmico común, con los puntos en negro, que se perforan con la punta y se estarcen en violeta. Por eso la punta perfora además de raspar.
2. **El ancho del mecanismo.** Muchos de 80 mm miden más de los 84 mm que deja el módulo. Si no entra, el módulo crece.
3. **La energía.** Medir los picos de corriente de la impresora y la autonomía con dos celdas.
4. **La luz parásita.** El ojo térmico y el GNSS van en bolsillos fuera de la cámara oscura. Hay que probarlo con papel sin exponer a pleno sol.
5. **El tamaño en la mano.** Imprimir una maqueta de volumen, sin electrónica, antes de modelar la revisión de taller.
6. **Lo que falta en el software de la Pi:** leer el sensor Hall de la tapa (inicio y fin de la exposición) y el pomo del *shift*. Hoy la duración se pasa a mano y el disparo es el botón.

## Qué cambia en el proyecto

- La cámara de litio deja de ser un cuerpo aparte. Los borradores LA–LD y la recomendación LC + LD quedan como antecedente ([Jayri de litio](../digital/README.md#borradores-de-forma)).
- El P3 sigue siendo la referencia de taller del núcleo óptico, y la P5 lo envuelve.
- Cuando se cierre la forma, la P5 pasa al generador paramétrico de `prototipo/`, con planos y su propia verificación de rayos y estados.
