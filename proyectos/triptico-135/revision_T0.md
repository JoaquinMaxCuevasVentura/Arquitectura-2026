# Revisión de la T0 y cambios de la T1

Fecha: 01-12-2026. La T0 la desarrolló Codex (rama `codex/triptico-135`, 30-11-2026). Se revisó el código y se ejecutó su verificación: pasa (40 piezas, 780 pares, 27 rayos). Se revisaron también el PDF y las vistas.

**Lo que está bien y se conserva:** la idea (Monteau con tres rollos sobre un plano común), la óptica, la ventanilla con dos juntas de 2 mm, el medidor de 30 perforaciones por vuelta, las bobinas con embragues de junta tórica, el obturador de hoja con imán y la verificación por rayos. Los números ópticos son correctos:

- f/195 con un estenopo de 0,37 mm a 72 mm; el diámetro de Mielenz da 0,367;
- un campo de 85,5° × 72,7°;
- una caída de 2,5 EV en la esquina;
- 1,18 s a partir de una lectura de 1/125 a f/16;
- 142,5 mm por toma: diez tomas en 1,45 m.

## Hallazgos

| # | Gravedad | Hallazgo | Evidencia | En la T1 |
|---|---|---|---|---|
| 1 | Importante | **Las vistas están espejadas.** `renderizar.py` pasa (x, y, z) a (x, z, y), una reflexión: se veía el mando a la derecha mirando de frente, y en el sólido está a la izquierda (a la derecha del fotógrafo, como en cualquier cámara). El STEP es correcto; las imágenes mostraban el objeto al revés | El determinante de esa transformación es −1; por eso el script tenía que invertir las normales | **Corregido:** se usa (−x, z, y), una rotación, y ya no se invierten normales |
| 2 | Importante | **Poco margen para el cartucho.** Se reservaron 50 mm por cartucho, con el extremo del carrete incluido, y quedaban 0,4 mm hasta el techo. No se pudo consultar la norma ISO 1007 (no se pudo descargar); un cartucho con su carrete puede medir más | Cartucho superior centrado en Y = 36, con el techo interior en 61,4 | **Corregido:** el largo es un parámetro (54 mm), el cuerpo sube de ±64 a ±66,5 y queda 0,9 mm de margen verificado. **Hay que medir cartuchos reales** |
| 3 | Importante | **Presores rígidos.** Unos tacos fijos los sostenían a 0,02 mm sobre una película de 0,14 mm, así que la tira se traba o no se aprieta | Tacos de Z = 72,86 a 76 entre el presor y el respaldo | **Corregido:** cada presor flota sobre dos flejes curvos de acero de 0,3 mm. La precarga se ajusta en el banco |
| 4 | Importante | **Sin guías laterales.** Hay 1 mm entre los cantos de las tiras y un solo borde dentado por tira, así que una tira puede montarse sobre la vecina | La ventanilla no tenía nervios | **Corregido:** nervios de 0,8 mm en la entrada y la salida de la ventanilla, en cada junta y en los bordes de afuera, fuera del área de imagen |
| 5 | Importante | **Transmisión por fricción.** El tiro de las tres bobinas depende de la presión entre ruedas | Dos ruedas lisas tangentes | **Corregido:** engranajes de módulo 1,6 (39 y 10 dientes, corrimientos de −0,4 y +0,4). Los radios primitivos y la distancia entre ejes no cambian, y el único deslizamiento queda en las juntas tóricas |
| 6 | Importante | **La carga y la descarga en bolsa de cambio,** y además rebobinar las tres tiras con una llave suelta dentro de la bolsa. Es lo más difícil de la T0 en uso real | Texto de "Cargar, exponer y revelar" | **Corregido:** rebobinado dentro de la cámara. El medidor ahora es un eje con tres pernos y tres coronas independientes. Al tirar 4 mm del mando de avance, cada corona gira libre y la rueda sale del engrane. Hay tres mandos de rebobinado a la izquierda (el de la tira de abajo sube por un par 1:1 de 17 dientes). Se carga con luz tenue y se abre a la luz |
| 7 | Moderada | **Cuatro fijaciones M3 en el respaldo,** que hay que manejar dentro de la bolsa | — | **Corregido:** bisagra abajo y dos pomos moleteados arriba |
| 8 | Moderada | **Sin retén por vuelta:** el cuadro se cuenta a ojo con el índice | — | **Corregido:** retén de bola y resorte bajo el mando. **Pendiente:** un contador de tomas |
| 9 | Moderada | **El cuerpo no entra en una impresora.** Es de una sola pieza y mide 269 mm de ancho | El propio README lo advertía | **Corregido:** el cuerpo se divide en tres piezas (61, 149 y 59 mm de ancho) con ocho espigas. **Pendiente:** el respaldo sigue midiendo 269 mm; puede ser de chapa de aluminio de 3 mm o de dos mitades con solape |
| 10 | A ensayar | **Luz por los ejes.** Los ejes tienen 0,4 mm de holgura radial al pasar el techo; la capota ayuda pero no sella | — | Fieltros en los tres pasos de rebobinado. La prueba de estanqueidad de la T0 sigue valiendo |
| 11 | A ensayar | La caída de 2,5 EV en la esquina es propia del plano recto y el gran angular | cos⁴ de 49,7° | Sin cambio. Un plano curvo la reduciría, pero doblaría las líneas de las fachadas |
| 12 | Nota | Dientes de 1,4 mm: frágiles en PETG | — | Como decía la T0: las coronas van torneadas o en metal |

## Lo que no se tocó

La óptica, la ventanilla, las juntas, el obturador, el frente, el paso del medidor, las bobinas y la carta de lectura siguen como en la T0.

## Verificación de la T1

`python verificar.py`:

- **Encajes:** 70 piezas y 2415 pares sin interferencias, contando las tres piezas del cuerpo, las espigas, los flejes, la bisagra, los pomos, el retén y el rebobinado.
- **Desembrague:** el eje, la rueda y el mando suben 4 mm sin tocar nada, y la rueda sale del engrane. Cada corona queda arrastrada con el eje abajo y gira libre con el eje arriba (probado a 8°, 45° y 120°).
- **Engranajes:** los dos pares están en fase, sin cruce de dientes. Los corrimientos suman cero y la holgura de fondo es de 0,25 módulos.
- **Luz:** los 27 rayos siguen libres al abrir y bloqueados al cerrar, y las dos juntas siguen opacas.
- **Recogida:** con tres radios de bobina se mantienen la tangencia y el abrazo.
- **Margen del cartucho:** 0,9 mm.
- **Impresión:** las tres piezas del cuerpo entran en una cama de 250 × 210.

## Pendiente para la T2

- Medir cartuchos reales y ajustar `CARTUCHO_LARGO`.
- Un contador de tomas: una rueda de Ginebra de 10 posiciones movida por el eje.
- Un seguro que deje el mando arriba durante el rebobinado, por ejemplo con un cuarto de vuelta en bayoneta.
- Un respaldo imprimible o de chapa.
- El perfil de evolvente real de los engranajes.
- Los apoyos del eje corto de rebobinado entre los dos cartuchos de abajo.
- Medir la luz por los ejes y la fuerza de los flejes con película de descarte.
