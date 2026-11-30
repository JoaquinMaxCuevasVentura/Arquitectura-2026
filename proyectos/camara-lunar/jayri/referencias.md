# Jayri · lectura de las cuatro referencias formales

Fecha: 30-11-2026. Las cuatro imágenes las eligió Joaco como referencias formales. **No están en el repositorio**, porque son fotos y renders de terceros y el repositorio es público. Aquí se describen con palabras. Si se quieren guardar, conviene enlazar a sus fuentes o tenerlas en una carpeta privada.

![P2 frente a P3](prototipo/comparacion_P2_P3.jpg)

## Qué aporta cada referencia y qué hace cada revisión

| | 1 · Bloque de aluminio con empuñadura y anillo de filtro | 2 · Cuerpo negro de cámara de cine | 3 · Bloque blanco en un soporte doblado | 4 · Estenopeica de 35 mm en metal |
|---|---|---|---|---|
| **Rasgos concretos** | Un solo volumen de aristas blandas. Un segundo volumen escalonado con un rehundido donde se aloja un botón redondo. El anillo óptico, tangente al contorno. Ningún tornillo a la vista | Núcleo negro. El frente en dos zonas: aletas verticales y montura. Tornillos Allen visibles en cajeras. Un pomo moleteado arriba. Tapa de montura concéntrica con anillo de agarre | Bloque claro sostenido por una placa gris doblada. Entre los dos, una ranura que deja ver un núcleo negro. El soporte se quiebra en diagonal arriba. Un cable trenzado | Un cráter cónico que **sobresale** del frente, con el estenopo al fondo. Dos pomos hexagonales arriba. Metal mecanizado |
| **Cómo lo tradujeron P1 y P2** | Frente "facetado" con chaflanes de arista viva (los chaflanes no están en la referencia) y un cuerpo de cajas sin radios. El rehundido aparecía como la ventana del frente | Núcleo oscuro, sí. Los tornillos, como agujeros simples. Sin aletas ni pomo: la altura se elegía con un pasador desnudo. En lugar de tapa, una hoja que gira | Una costilla delgada con un vacío de 11 mm, del mismo color que el cuerpo y parte de la misma pieza. Se lee como un asa | Cráter rehundido detrás del frente y **tapado por la hoja D**, el elemento más visible de la cámara, que no viene de ninguna referencia |
| **Qué hace P3** | Frente con esquinas R6 y chaflán de 0,8. Núcleo con aristas R3. La ventana de la bocina queda como un canal rehundido que muestra la carrera del *shift* | Allen M3 a ras en cajeras. Estrías en el respaldo E, que sirven para encontrarlo a oscuras. Pomo moleteado P en el pasador. **Tapa D concéntrica y moleteada** en lugar de la hoja | **Soporte K como pieza aparte**, gris: base de toda la profundidad y un brazo de 6 mm separado 3 mm del núcleo por una ranura de sombra. Se quiebra a 40° desde Y = 34. Un cordón ata la tapa D al soporte, como eco del cable | La bocina sobresale 9 mm más: boca de Ø30 a 12 mm del estenopo, siempre a la vista. Pomos hexagonales Q sobre los tornillos del respaldo, que asoman por encima de la tapa |
| **Queda abierto** | La referencia es un solo material y una sola superficie, y Jayri sigue siendo un ensamble de placas. En una versión mecanizada, B y A podrían ser una sola pieza | El cambio de altura sigue siendo un pasador. Un pomo que gire una excéntrica, como en el concepto metálico de Codex ([`prototipo/leva.svg`](prototipo/leva.svg)), sería más fiel | En la referencia, el soporte va **detrás** del bloque. En Jayri va al costado, porque detrás está la puerta del papel | El metal. En PETG, la bocina es negra mate porque así lo pide la óptica: en la referencia brilla, y en Jayri ese brillo daría reflejos dentro del cono |

## Por qué la tapa en lugar de la hoja (P3) y cómo volvió la plancha (P4)

La hoja D de P1 y P2 tenía tres problemas:

1. **No sale de ninguna referencia.**
2. **Tapa el cráter, que es el rasgo que aporta la cuarta referencia.**
3. **Sella mal:** la luz solo encuentra una rendija plana.

La tapa concéntrica resuelve las tres cosas. Es el gesto de la tapa de montura de la segunda referencia. Deja la bocina entera a la vista cuando se expone. Y abraza la bocina con un faldón de 5,5 mm forrado de terciopelo, la misma trampa de luz que usan los chasis de película. El juego, de 0,25 mm, es imprimible.

La pérdida es el gesto de girar una palanca. Joaco pidió conservarlo, así que en **P4** la plancha vuelve con dos cambios. Ahora gira sobre un poste fijo en el frente y no sobre la corredera, y cuando está abierta se estaciona fuera de la bocina, sobre un lugar grabado en el frente. Mantiene el sello de terciopelo de la tapa. Ver [`comparacion_P3_P4.jpg`](prototipo/archivo_P4/comparacion_P3_P4.jpg). Al final Joaco eligió el **P3 con tapa concéntrica**, que es la revisión vigente; el P4 quedó archivado.

## Color, material y acabado

En PETG, la lectura de las referencias depende de tres colores:

- **Frente B en claro**, por las referencias 1 y 3.
- **Núcleo, corredera, tapa, respaldo y pomos en negro mate**, por la referencia 2 y por la óptica.
- **Soporte K en gris**, por la referencia 3.

Imprimir todo en negro es más barato (un solo rollo), pero se pierde la separación entre bloque y soporte. Otra opción es imprimir K en negro y pintarlo con gris mate.

## Cómo revertir

P2, con la hoja D y la costilla, queda en el historial de Git (commit `924f3dd`). Las cotas de forma del P3 están todas en `prototipo/parametros.py`, en el bloque "P3": radios, bocina, tapa, estrías y soporte. Se pueden ajustar sin tocar la óptica.
