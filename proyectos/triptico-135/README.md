# Tríptico 135

Una cámara estenopeica para hacer **una fotografía con tres rollos de 35 mm**. Al revelar aparecen tres negativos distintos. Una escalera, una línea de techo o el borde de un cerro puede empezar en uno y continuar en el siguiente. Las perforaciones y dos interrupciones de 2 mm dejan ver cómo se construyó la imagen.

T0 es una primera propuesta de diseño industrial y mecánica. «Tríptico 135» es un nombre de trabajo. [Cuaderno de diseño en PDF, con sección y carta a escala natural](diseno-T0.pdf) · [Conjunto STEP en milímetros](Triptico-135-STEP.zip)

![Simulación CAD. Vista frontal con el obturador abierto y el mando de avance sobre el hombro derecho](vistas/camara.jpg)

## De Monteau a este prototipo

En *The Battlefield Pinhole Camera*, Steven Monteau dispuso tres películas de 35 mm detrás de un estenopo para obtener una imagen próxima al 4 × 5 pulgadas. Usó cartón, un eje de recogida, tres mandos de rebobinado y un obturador deslizante. La referencia que da origen a este proyecto es esa exposición simultánea. Aquí las tres tiras se apoyan en un mismo plano mecanizable, el avance se fija por perforaciones y cada negativo recibe una marca de identidad en su margen. [Artículo de Udi Tirosh, 13 de agosto de 2015](https://www.diyphotography.net/the-battlefield-pinhole-camera/)

El ancho del cuerpo lo determinan los rollos laterales. Dos cartuchos de alimentación comparten posición en X y el del medio se retrasa 28 mm. Así caben las puntas de los tres ejes aunque las películas pasen a sólo 1 mm entre cantos. Los hombros oblicuos siguen el paso entre esos depósitos y la cámara central. En el frente, una placa clara hace de guía del obturador. Sus tres trazos cortos señalan las alturas de las franjas. La lengüeta sobresale para poder encontrarla al tacto con la cámara ya encuadrada.

## La imagen y la exposición

| Cota o resultado | Valor nominal |
|---|---:|
| Envolvente del cuerpo con mando | 269 × 140,2 × 94,5 mm |
| Ventana de cada tira | 133 × 34 mm |
| Distancia entre centros de tiras | 36 mm |
| Campo total, incluidas las dos juntas | 133 × 106 mm |
| Estenopo a emulsión | 72 mm |
| Lámina del estenopo | 0,05 mm de espesor, abertura Ø0,37 mm |
| Número f y ángulos horizontal / vertical | f/195 · 85,5° / 72,7° |
| Avance y separación entre tomas sucesivas | 142,5 mm y 9,5 mm |

El diámetro calculado para luz de 550 nm con el criterio adoptado es 0,367 mm. La iluminación geométrica ideal en la esquina más lejana es un 17 % de la central, unos 2,5 pasos de caída. Es visible en un cielo uniforme y conviene medirla antes de decidir si interesa al proyecto. El portachapa sale desde el frente para ensayar otra lámina. [Estudio de difracción de Klaus Mielenz, NIST](https://www.nist.gov/publications/diffraction-limit-lensless-imaging)

Para una primera salida propongo tres rollos de la misma emulsión y sensibilidad. Una lectura de 1/125 s a f/16 da aproximadamente 1,18 s a f/195 antes de la corrección por reciprocidad del fabricante. Después de esa primera prueba se pueden mezclar emulsiones. Los tres materiales compartirán siempre una sola duración.

## Un mando, tres tensiones

![Simulación CAD del respaldo retirado. Los tres tramos planos de película, sus perforaciones y las bobinas receptoras](vistas/transporte.jpg)

1. **Medir en la película.** La mano gira la perilla negra del eje medidor. Debajo hay tres coronas con 30 dientes, una por tira. Al volver el índice de latón a su marca se han contado 30 perforaciones de paso nominal 4,75 mm. El primer prototipo se dimensiona para película de ese paso. Medir diez intervalos en los rollos de prueba antes de tornear el rodillo. [Referencia de paso y forma de perforación](https://pub.smpte.org/latest/st56/st0056-2005_stable2015.pdf)
2. **Recoger sin tirar del negativo.** Dos ruedas tangentes bajo la capota tienen radios efectivos de 31,2 y 8 mm. La segunda gira en sentido contrario y 3,9 veces más rápido que la primera. Con un núcleo receptor de radio 6,2 mm puede recoger un 6,6 % más de longitud de la que entrega el medidor. Tres juntas tóricas permiten que las bobinas patinen de forma independiente a medida que crecen los rollos. La presión entre ruedas y el par de cada junta son ajustes de banco.
3. **Abrir y cerrar.** La placa frontal contiene una hoja cautiva con 17 mm de recorrido. Un imán y dos testigos de acero retienen las posiciones de abierto y cerrado. Los topes reciben el esfuerzo del dedo al final de cada recorrido. Una vuelta de avance por exposición sigue siendo una acción del fotógrafo. La T0 permite volver a exponer el mismo cuadro.
4. **Reconocer cada toma.** El borde de cada ventana tiene una, dos o tres pequeñas muescas. La tira inferior de la cámara recibe la parte alta de la escena por la inversión estenopeica. Al escanear, conservar las perforaciones y usar una carta asimétrica para establecer la orientación de cada cara. La lámina 4 muestra el resultado esperado sobre una **carta simulada**.

## Cargar, exponer y revelar

Preparar los tres cartuchos con sus colas accesibles y marcar los chasis I, II y III. En una bolsa de cambio, abrir el respaldo mediante sus cuatro fijaciones M3 y asentar los cartuchos en las cunas. La emulsión mira al estenopo. Llevar cada tira sobre su ventana, engranar el mismo borde en su corona y meter la cola en la ranura de su bobina. Quitar la holgura con película de descarte. Los tres presores de respaldo apoyan sobre la base de la película y se ajustan por separado.

Cerrar, montar en trípode y avanzar hasta que las tres colas veladas hayan pasado. Usar la marca de índice común como origen de cada toma. Si sólo quedan 1,45 m útiles tras descontar colas, entran diez imágenes completas al paso elegido. Terminar al llegar al final del rollo más corto. La T0 reserva la descarga para la bolsa de cambio. Con el obturador cerrado, abrir el respaldo, liberar las tres tiras del medidor y rebobinar cada una en su cartucho de origen con una llave suelta. Esto evita tres mandos exteriores y tres pasos de luz adicionales.

Para el laboratorio, pedir **revelado sin corte**. El corte automático en cuadros de 24 × 36 rompería las panorámicas. Digitalizar o copiar cada sección de 133 mm con su margen. Al montar el tríptico, la continuidad de una diagonal sirve para distinguir un error de avance de la interrupción prevista entre bandas.

## Material y fabricación

Propongo carcasa y respaldo en PETG negro opaco, interior negro mate y placa frontal de aluminio satinado. El latón aparece en el mando del tiempo y el índice de avance. Para el primer banco usar superficies de guiado pulidas y presores de aluminio o acero con cantos redondeados. Los dientes se dimensionan sobre perforaciones reales. El alojamiento del trípode admite tuerca metálica 1/4-20 UNC y el respaldo cierra sobre lengüeta y asiento para junta continua. Imprimir el cuerpo monolítico requiere una cama que admita sus 269 mm de ancho más los márgenes de impresión.

El STEP es un estudio de montaje. Incluye el hueco óptico, los alojamientos de cartuchos, la transmisión, los presores, la lámina y los tramos planos de película. Las juntas tóricas se representan comprimidas. La sección del cuaderno completa el recorrido curvo ideal hasta la bobina. Las dimensiones de los cartuchos, el apriete del rodamiento inferior, la dureza de las juntas, la fijación de ruedas y mandos, los tornillos y la compresión de los presores se deben cerrar con piezas reales. El cuerpo facilita retirar el eje receptor por arriba para dar servicio a los tres cubos con plano de arrastre.

## Prueba de taller que decide la revisión siguiente

| Ensayo | Cómo hacerlo | Objetivo inicial |
|---|---|---|
| Transporte | Cargar tres tiras de descarte. Marcar un cero común y avanzar diez cuadros con las bobinas a distinto diámetro. Medir tras cada vuelta | 142,5 ± 0,5 mm por cuadro y desfase entre tiras ≤ 0,5 mm. Perforaciones enteras, sin bucles ni rayas |
| Registro | Medir la emulsión en el centro y los extremos de cada ventana con los tres presores montados. Fotografiar la carta con una diagonal | Diferencia de plano ≤ 0,3 mm y continuidad de la diagonal al restituir las dos juntas |
| Estanqueidad | Dejar película virgen con obturador cerrado al sol y revelar un tramo junto a un testigo guardado en oscuridad | Densidad comparable al testigo junto a tapa, ejes y obturador |
| Exposición | Medir el agujero en dos ejes. Fotografiar una pared uniforme sobre trípode y una fachada con tres tiempos (½, 1 y 2 veces el corregido) | Comparar caída centro–esquina, nitidez por franja y repetibilidad de la apertura manual |

**Verificación digital.** El conjunto STEP contiene 40 piezas. El script comprueba los 780 pares de sólidos e interferencias nominales, cinco posiciones del obturador, ambos topes, 27 rayos desde fuera de la cámara hasta las tres ventanas y los mismos rayos con la hoja cerrada. Dos rayos adicionales prueban las juntas opacas. Para tres radios receptores comprueba tangencia, ángulo de abrazo y separación del cuerpo. Los resultados son simulaciones geométricas. La prueba con película determina la viabilidad de la recogida y la calidad fotográfica.

Desde esta carpeta, con CadQuery 2.7, Blender 4.3 y ReportLab:

```bash
python verificar.py
python camara.py /tmp/triptico-cad
blender -b --python-exit-code 1 -P renderizar.py -- /tmp/triptico-cad vistas
python laminas.py diseno-T0.pdf
```
