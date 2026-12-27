# Ensayo 3: fachada con *shift*

**Pregunta.** ¿Cuánto encuadre se gana hacia arriba al elevar 10 mm el estenopo, y cuánta luz pierde el borde que queda más lejos de él?

**Estado.** Ensayo propuesto, pendiente de fabricación y prueba de campo.

El [prototipo P3 de Jayri](../../archivo/jayri/prototipo/README.md) integra ambas alturas en una placa deslizante con pasador. Desde P2 tiene un nivel de burbuja en la cara superior y líneas de mira grabadas, arriba y a la izquierda, para nivelar y encuadrar sin visor. Para probar el P3 impreso, seguir su orden de montaje y usar la misma lámina en ambas posiciones. El montaje de banco descrito abajo usa dos frentes intercambiables para probar la geometría antes de fabricar la guía.

## Geometría inicial

| Variable | Valor para el ensayo |
| --- | --- |
| Área útil del papel, en vertical | 60 × 80 mm |
| Distancia perpendicular entre lámina y papel | 55 mm |
| Diámetro inicial del estenopo | ≈ 0,33 mm |
| Número f aproximado | 55 ÷ 0,33 ≈ f/167 |
| Campo centrado ideal para un motivo lejano | 57° horizontal × 72° vertical |
| Posiciones del estenopo desde el centro del papel | 0 y +10 mm en vertical |

Con el estenopo elevado, el rayo que llega al centro del papel mira unos **10° hacia arriba** (`atan(10/55)`). En la imagen orientada para verla derecha debería aparecer más fachada por arriba y menos suelo por abajo. Para un motivo lejano, el campo vertical teórico pasa de aproximadamente −36°/+36° a −29°/+42°. El plano del papel conserva su orientación vertical. La iluminación puede caer hacia los bordes, y un hueco grueso o estrecho delante o detrás de la lámina podría recortar el haz. El diámetro es un punto de partida para el ensayo. [Klaus D. Mielenz, *On the Diffraction Limit for Lensless Imaging*](https://www.nist.gov/publications/diffraction-limit-lensless-imaging)

## Montaje

1. Hacer una caja rígida con interior negro mate y un respaldo desmontable con rebaje solapado. Sujetar el papel plano, con la emulsión hacia el estenopo. Medir los 55 mm entre la lámina y la emulsión.
2. Preparar dos frentes de prueba, uno con asiento centrado y otro con el asiento 10 mm más alto. Usar el **mismo cartucho de lámina fina** en ambos para conservar el diámetro y la distancia al papel. Mantener los dos asientos a la misma profundidad. Abrir el paso alrededor de la lámina lo suficiente para que se vean las cuatro esquinas del papel a través del alojamiento antes de colocar el estenopo.
3. Añadir una tapa opaca que se pueda quitar y colocar sin mover la caja. Probar los dos montajes con el obturador cerrado. Cargar papel en oscuridad o bajo la luz de seguridad indicada por su fabricante, iluminar juntas y respaldo desde fuera y revelar esa hoja junto con una tira sin exponer. Repetir si aparecen zonas veladas.

## Tomas comparables

1. Elegir una fachada con bordes verticales claros y detalles cerca de la parte alta y baja del cuadro. Fijar la cámara en un apoyo estable y verificar con un nivel la verticalidad del respaldo y la horizontalidad de su borde superior. Marcar su posición antes de cambiar el frente.
2. Hacer una prueba centrada para fijar el tiempo de exposición con ese papel y esa luz. Usar el mismo lote, el mismo tiempo y el mismo revelado para las dos tomas. Si cambia la luz de la fachada, repetir el par.
3. Digitalizar ambas hojas con los mismos ajustes y registrar cualquier inversión tonal, sin recortar ni aplicar correcciones automáticas. Comparar el borde superior, la porción de suelo, el paralelismo de dos líneas verticales y la pérdida de luz en los bordes. Usar un plano de iluminación uniforme como toma adicional si hace falta distinguir viñeteo de sombras presentes en la fachada.

El ensayo se considera documentado con el par completo, el control de fugas y una nota sobre qué zonas aparecen, se pierden o se oscurecen al desplazar el estenopo. Si el nuevo encuadre aporta a la imagen y las esquinas siguen siendo legibles, se puede repetir el ensayo con la guía deslizante de Jayri y probar su sellado en todo el recorrido.

## Registro de toma

| Posición | Papel y revelado | Luz y tiempo | Observaciones / archivo |
| --- | --- | --- | --- |
| 0 mm | | | |
| +10 mm | | | |
| Control de fugas, 0 mm | | | |
| Control de fugas, +10 mm | | | |

## Lo que el par no es

Las dos tomas, a 0 y a +10 mm, parecen un par estéreo, pero no lo son.

- **Por qué no:** el estenopo sube 10 mm y el papel está a 55 mm, así que una fachada a 10 m se corre 0,055 mm en el papel. Eso es seis veces menos que el desenfoque del estenopo (0,33 mm).
- **Qué se ve en parpadeo:** en el [visor](../05_parpadeo/visor.html), el par no da volumen. Lo que se ve es el encuadre que sube y baja: un aplanamiento como el de *Disorient Express*, no la profundidad de *Capitalism: Slavery*.
- **Cómo conseguir volumen:** hacen falta dos tomas separadas en horizontal alrededor de 1/30 de la distancia, unos 30 cm para una fachada a 10 m (ver [`../../concepto/marco.md`](../../concepto/marco.md), decisión 5).

Las muescas de borde del marco del papel dejan tres marcas en el margen de cada negativo. Con ellas se orienta cada hoja al escanearla, antes de comparar el par. En el positivo bien orientado:

- las **dos marcas** quedan en el borde superior, a la derecha del centro;
- la **marca suelta** queda en el borde derecho, abajo.

Si la marca suelta aparece a la izquierda, la imagen está espejada.
