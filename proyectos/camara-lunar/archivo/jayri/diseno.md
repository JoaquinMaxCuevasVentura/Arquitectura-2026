# Jayri · Concepto formal y funcional de la versión metálica

Este documento conserva la intención de diseño de la primera maqueta. La revisión P1 introduce una corredera por pasador, una hoja exterior y juntas dimensionadas. [Consultar el prototipo de taller vigente](prototipo/README.md)

Jayri se construye visualmente a partir de un frente facetado de aluminio y una costilla lateral que se quiebra hacia delante al subir. Entre la costilla y el núcleo negro queda un **vacío pasante de unos 11 mm**. El núcleo contiene la cámara oscura y el respaldo. La costilla lleva la base y deja un paso para la correa.

![Jayri en tres cuartos con cráter de aluminio, tambor superior y una costilla plegada separada por un vacío](jayri-frente.jpg)

## Qué toma de las referencias

| Rasgo de las imágenes | Decisión para Jayri |
| --- | --- |
| Metal claro recortado con un rehundido que se lee como una sombra | El frente se recorta con dos chaflanes. Un canal vertical profundo aloja la corredera y deja ver su recorrido. |
| Cuerpo negro con uniones visibles y mandos concentrados arriba | El núcleo oscuro se distingue de la estructura clara. El tambor estriado se acciona desde arriba con un dedo. |
| Dos planos separados y un costado con un quiebre oblicuo | La costilla se pliega alrededor de la base y se une al núcleo mediante un puente posterior. El quiebre se lee en la silueta y el vacío atraviesa el lateral. |
| Apertura cóncava torneada y mandos mecánicos de metal | La luz entra por el fondo de un cráter metálico rehundido. Una palanca corta de acero tiene un pequeño índice de latón. |

## Cómo se usa

1. **Cargar.** Retirar la tapa posterior y colocar una hoja de papel fotográfico blanco y negro de 64 × 84 mm, con la emulsión hacia el estenopo. El marco define un área útil vertical de **60 × 80 mm**. El presor mantiene la hoja plana. La carga se hace bajo la luz de seguridad adecuada para el papel.
2. **Encuadrar.** Apoyar la base o montarla en el trípode y nivelar el cuerpo. Un tambor superior mueve una leva excéntrica de 5 mm. Media vuelta lleva el cráter, el estenopo y la palanca de 0 a **+10 mm**. Dos topes fijan las posiciones y el respaldo conserva su orientación.
3. **Exponer.** Girar la palanca corta junto al cráter. Acciona un sector opaco en el cartucho. El mecanismo viaja con la corredera y se puede accionar en las dos posiciones.

![Frente y corte a escala relativa con el vacío lateral, el recorrido del estenopo y el papel a 55 mm](funcionamiento.svg)

## Geometría de partida

| Elemento | Cota nominal |
| --- | --- |
| Envolvente con tambor y base | 108 mm de ancho × 126 mm de alto × 72 mm de profundidad |
| Distancia de estenopo a emulsión | 55 mm |
| Estenopo y cráter | Ø0,33 mm en una lámina reemplazable, al fondo de un cráter de unos Ø41 mm |
| Corredera y boca fija | Corredera de 44 × 69 mm, boca de 32 × 42 mm y al menos 8,5 mm de solape vertical en ambos topes |
| Cobertura centrada ideal | 57° horizontal × 72° vertical |
| Centro del encuadre al subir 10 mm | Aproximadamente 10,3° hacia arriba |

El paso de luz se resolvió en sección. Para la esquina más exigente, el rayo necesita menos de 8 mm de radio libre en la boca del cráter. El respaldo y la corredera llevan un doble rebaje opaco. La costilla queda fuera de la cámara oscura, de modo que su apertura lateral forma parte de la estructura exterior.

![Vista posterior con la costilla de perfil, la hoja fijada al cuerpo y la tapa separada](jayri-respaldo.jpg)

## Qué se prueba primero

El volumen se puede fabricar en MDF y polímero negro para comprobar el gesto de los mandos y el apoyo sobre la base. La primera prueba fotográfica comprueba tres cosas. La leva debe repetir la altura sin holgura visible. El sector y el respaldo deben sellar la luz. Las esquinas deben recibir luz tanto a 0 como a +10 mm.

La maqueta volumétrica muestra los componentes y su relación espacial. La leva, el sector y las juntas requieren desarrollo mecánico y pruebas físicas antes de fijar sus tolerancias. [Escena editable de Blender](jayri.blend) · [Código del modelo](modelo.py) · [Protocolo de fachada](../../ensayos/03_fachada_con_shift/README.md)
