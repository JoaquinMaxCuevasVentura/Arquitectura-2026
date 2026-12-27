# Jayri P6, primera versión · archivada

> **No imprimir.** La auditoría del 27-12-2026 encontró que esta versión recortaba las esquinas de la imagen con el estenopo arriba, dejaba un paso de luz por el frente, tenía el soporte partido en dos sólidos y un pestillo que no retenía. La reemplaza la [P6.1](../../../jayri/p6/README.md). El paquete se llama ahora `fabricacion_P6_NO_IMPRIMIR.zip` para que nadie lo lleve a un taller por error.

Es la versión que eligió Joaco el 01-12-2026: **una sola cámara, sin impresora y sin electrónica**. Sale de la P5-C de Codex (rama `codex/jayri-p5-compacta`) sin la base de la imprenta, con la óptica del P3 y los acabados de sus imágenes de referencia.

La cámara hace la capa de plata. La propuesta de la máquina y el raspado siguen el [ensayo 6](../../../ensayos/06_esgrafiado/README.md), hechos a mano y fuera de la cámara.

![Jayri P6: de frente con la tapa en la mesa, desde atrás con la puerta cerrada, con la puerta abierta y desde arriba](P6.jpg)

[STEP y STL](fabricacion_P6_NO_IMPRIMIR.zip) · [Generador](p6.py) · [Verificación](verificar_p6.py)

## Qué cambió respecto de lo que viste

| Punto | Cómo quedó |
|---|---|
| **Sin impresora ni electrónica** | No hay base de imprenta, Pi, baterías, GNSS, ventana térmica, sensor de tapa ni botón. El frente queda limpio: la bocina y los cuatro Allen |
| **Un solo pomo arriba** | El pomo de aluminio sube el estenopo por un husillo M4 × 0,7, de 0 a 10 mm, en 14,3 vueltas. Arriba lo acompañan el nivel de burbuja y las líneas de mira |
| **Un cierre sutil** | Un **pestillo de corredera** (10 × 4 mm, estriado para el pulgar) va embutido al ras en el canto superior de la puerta. Cerrado, su borde queda delante de un diente escondido bajo un **alero fino** del núcleo, y la puerta no puede girar. Corrido 10 mm hacia el centro, la puerta se abre. El alero es además una ranura de sombra que tapa la luz sobre el canto de la puerta. No sobresale nada de la silueta |
| **La pieza gris lateral, como en el P3 pero más cerrada y con función** | El brazo vuelve al ancho del P3 (42 mm) y se dobla arriba, a Y = 36: el ala mide 20 mm y se abre 25° (en el P3 eran 40°). Sube 4 mm sobre el núcleo y tiene un **ojal pasante de 16 × 4,5 mm** para colgar la cámara con una dragonera; por ahí pasa también el cordón de la tapa |
| **Sin punta ni grapas** | Se quitaron del costado: la punta para raspar es una herramienta de taller, no de la cámara |
| **La altura del *shift* se lee sin dar vuelta la cámara** | Una ventanilla en el costado del núcleo, del lado del soporte y delante de su brazo, muestra el índice del carro sobre una regla de 1 mm, con marcas largas en 0, 5 y 10 |
| **La puerta no choca** | Se abre 90° hacia abajo sobre su bisagra sin tocar el soporte, comprobado cada 5°. La base del soporte termina donde termina el núcleo |
| **Lo impreso es lo que aprobaste** | Las imágenes anteriores de Jayri estaban espejadas respecto del sólido. Ahora la P6 se espeja al exportar, así que el STEP, los STL y estas imágenes coinciden: soporte y pomo a la derecha mirando de frente. El renderizador se corrigió y ya no espeja |

Se mantienen:
- el frente hueso con la bocina y los cuatro Allen a ras;
- la tapa concéntrica con su oreja para el cordón;
- el núcleo y la puerta negros, con estrías para encontrar la puerta a tientas;
- el presor con espuma;
- el soporte gris doblado, a 3 mm del núcleo y con la tuerca del trípode bajo el estenopo.

## Una toma

1. **Cargar a oscuras.** Correr el pestillo con el pulgar y bajar la puerta. Apoyar la hoja de 64 × 84 con la emulsión hacia el estenopo hasta sentir el marco; la media luna ayuda a sacarla. Subir la puerta y volver a correr el pestillo.
2. **Nivelar y encuadrar** en el trípode con el nivel y las líneas de mira.
3. **Elegir la altura** con el pomo y leerla en la ventanilla. Para comparar dos tomas, llegar siempre a la altura desde abajo, así el juego del husillo no cambia la cota.
4. **Exponer** quitando la tapa. Anotar la hora, la duración, el rumbo y la altura del *shift*. Con esos datos se calcula después la propuesta de la máquina para esa placa (`jayri/digital/software/`).
5. **Revelar y copiar,** y después hacer la capa opaca, pasar el violeta y raspar ([ensayo 6](../../../ensayos/06_esgrafiado/README.md)).

## Verificado

`python verificar_p6.py` (CadQuery 2.7):

- **Encajes:** 14 piezas válidas y sin interferencias en tres estados: el *shift* en 0 y en 10 con la tapa puesta, y la puerta abierta para cargar.
- **Plata:** 18 rayos del estenopo a las esquinas, los bordes y el centro del papel pasan libres en las dos alturas.
- **Shift:** el carro apoya en los topes del frente en 0 y en +10, y el índice queda dentro de la ventanilla.
- **Puerta y pestillo:** con el pestillo corrido, la puerta abre 90° sin tocar nada. Con el pestillo cerrado, 1° de giro ya lo hace chocar con el diente.
- **Pieza gris lateral:** el ala mide 20 mm y se abre 25° sobre un brazo de 42 mm, y el ojal atraviesa la placa de lado a lado.
- **Lado:** el brazo del soporte y el pomo quedan a la derecha mirando de frente.
- **Impresión:** todas las piezas entran en una cama de 250 × 210.
- **Medidas:** 110 × 122 × 83 mm con soporte, pomo y tapa. El P3 medía 125 × 118 × 84.

## Qué se compra

| Componente | Nota |
|---|---|
| Varilla roscada M4 de acero inoxidable, tuerca M4 de latón y dos collares | El husillo del *shift*. Los collares van a cada lado del techo; el de abajo se monta por la ventana lateral |
| Pasador de Ø2 para la bisagra | |
| Insertos M3 (×6), Allen M3 × 8 (×4) y M3 × 10 (×2) | Los Allen del frente quedan a ras; los M3 × 10 unen el soporte con el núcleo |
| Tuerca 1/4-20 UNC | Se mete desde arriba en la base antes de atornillar el núcleo |
| Nivel de burbuja de Ø12 | |
| Espuma de 1–2 mm para el presor, terciopelo para la tapa, cordón y una dragonera | Probar el espesor de la espuma con el papel elegido |
| Lámina de plata o latón de 0,05–0,1 mm | Estenopo de 0,33 mm ([idea de la lámina de plata](../prototipo/README.md)) |

## Pendiente

- **Láminas de taller** (secciones y cotas), como las del P3.
- **Una probeta del pestillo y del husillo** antes de imprimir el cuerpo entero. El pestillo engancha 0,4 mm bajo el diente y corre en una guía en T con 0,5 mm de techo: hay que probar si el PETG lo sostiene o si conviene hacerlo en latón.
- **Un ensayo de estanqueidad:** papel sin exponer al sol, mirando la ventanilla de la regla, el canal del husillo, el canto bajo el alero y la puerta.
- **Una maqueta** para probar el tamaño en la mano.
