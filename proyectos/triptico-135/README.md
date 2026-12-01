# Tríptico 135

Una cámara estenopeica para hacer **una fotografía con tres rollos de 35 mm**. Al revelar aparecen tres negativos distintos. Una escalera, una línea de techo o el borde de un cerro puede empezar en uno y continuar en el siguiente. Las perforaciones y dos interrupciones de 2 mm dejan ver cómo se construyó la imagen.

La T0 la desarrolló Codex. La **T1** es la revisión vigente ([qué se encontró y qué se cambió](revision_T0.md)). «Tríptico 135» es un nombre de trabajo.

[Cuaderno de diseño en PDF, con sección y carta a escala natural](diseno-T1.pdf) · [Conjunto STEP en milímetros](Triptico-135-STEP.zip)

![Simulación CAD. Vista frontal con el obturador abierto: el mando de avance queda a la derecha del fotógrafo y los tres mandos de rebobinado, a su izquierda](vistas/camara.jpg)

## De Monteau a este prototipo

En *The Battlefield Pinhole Camera*, Steven Monteau dispuso tres películas de 35 mm detrás de un estenopo para obtener una imagen próxima al 4 × 5 pulgadas. Usó cartón, un eje de recogida, tres mandos de rebobinado y un obturador deslizante ([artículo de Udi Tirosh, 13 de agosto de 2015](https://www.diyphotography.net/the-battlefield-pinhole-camera/)). Aquí:

- las tres tiras se apoyan en un mismo plano mecanizable;
- el avance se fija por perforaciones;
- cada negativo recibe una marca de identidad en su margen;
- como en la cámara de Monteau, cada rollo vuelve a su cartucho con su propio mando.

El ancho del cuerpo lo fijan los rollos laterales. Los cartuchos de arriba y de abajo comparten posición en X, y el del medio se retrasa 28 mm. Así caben las puntas de los tres ejes aunque las películas pasen a solo 1 mm entre cantos. Los hombros oblicuos siguen el paso entre esos depósitos y la cámara central. En el frente, una placa clara hace de guía del obturador: sus tres trazos cortos señalan las alturas de las franjas, y la lengüeta sobresale para encontrarla al tacto con la cámara ya encuadrada.

## La imagen y la exposición

| Cota o resultado | Valor nominal |
|---|---:|
| Envolvente con mandos, bisagra y pomos | 269 × 153,4 × 95,5 mm |
| Ventana de cada tira | 133 × 34 mm |
| Distancia entre centros de tiras | 36 mm |
| Campo total, incluidas las dos juntas | 133 × 106 mm |
| Estenopo a emulsión | 72 mm |
| Lámina del estenopo | 0,05 mm de espesor, abertura Ø0,37 mm |
| Número f y ángulos horizontal / vertical | f/195 · 85,5° / 72,7° |
| Avance y separación entre tomas sucesivas | 142,5 mm y 9,5 mm |

El diámetro calculado para luz de 550 nm es 0,367 mm ([Mielenz, NIST](https://www.nist.gov/publications/diffraction-limit-lensless-imaging)). La iluminación geométrica en la esquina más lejana es un 17 % de la central, unos 2,5 pasos de caída. Conviene medirla antes de decidir si interesa al proyecto. El portachapa sale desde el frente para ensayar otra lámina.

Para una primera salida, tres rollos de la misma emulsión y sensibilidad. Una lectura de 1/125 s a f/16 da unos 1,18 s a f/195, antes de la corrección por reciprocidad del fabricante.

## Un mando, tres tiras

![Simulación CAD con el respaldo retirado: los tres cartuchos y sus mandos de rebobinado a la izquierda, las tres tiras y, a la derecha, el medidor y las bobinas](vistas/transporte.jpg)

1. **Medir en la película.** El mando mueve un eje con tres pernos, y cada perno arrastra la corona dentada de una tira (30 dientes por vuelta, paso de 4,75 mm). Cada vuelta, el mando cae en un retén de bola: 142,5 mm por toma. Medir diez intervalos de perforación en los rollos de prueba antes de tornear las coronas ([referencia de paso](https://pub.smpte.org/latest/st56/st0056-2005_stable2015.pdf)).
2. **Recoger sin tirar del negativo.** Un engranaje de módulo 1,6 (39 dientes sobre el medidor y 10 sobre el receptor) hace girar el receptor 3,9 veces más rápido y en sentido contrario. Con un núcleo de radio 6,2 mm recoge un 6,6 % más de lo que entrega el medidor. Tres juntas tóricas dejan patinar cada bobina por separado a medida que crece el rollo.
3. **Mantener la tira en su carril.** Nervios de 0,8 mm en la entrada y la salida de la ventanilla separan las tiras. Cada presor flota sobre dos flejes de acero y aprieta la base de su película.
4. **Abrir y cerrar.** La placa frontal tiene una hoja cautiva con 17 mm de recorrido. Un imán y dos testigos de acero retienen las posiciones de abierto y cerrado. La cámara permite volver a exponer el mismo cuadro.
5. **Reconocer cada toma.** El borde de cada ventana tiene una, dos o tres pequeñas muescas. La tira inferior recibe la parte alta de la escena por la inversión estenopeica. La lámina 4 muestra el resultado esperado sobre una **carta simulada**.

## Cargar, exponer, rebobinar

1. **Cargar con luz tenue,** sin bolsa:
   - bajar el respaldo sobre su bisagra;
   - apoyar los tres cartuchos con el carrete hacia arriba y la emulsión hacia el estenopo;
   - llevar cada tira sobre su ventana, engranar el borde en su corona y meter la cola en la ranura de su bobina;
   - cerrar con los dos pomos.
2. **Avanzar dos vueltas** hasta que pasen las colas veladas. Si quedan 1,45 m útiles, entran diez tomas completas. Termina el rollo más corto.
3. **Rebobinar.** Tirar del mando de avance: sube 4 mm, las tres coronas quedan libres y el receptor se desacopla. Girar cada mando de rebobinado hasta que la cola se suelte de su bobina. El mando de la tira de abajo gira al revés que los otros dos, porque baja por un par de engranajes. Recién entonces abrir el respaldo, a la luz.

![Simulación CAD desde atrás: respaldo con dos pomos y bisagra abajo, tres mandos de rebobinado y el mando de avance bajo su capota](vistas/atras.jpg)

Para el laboratorio, pedir **revelado sin corte**: el corte automático en cuadros de 24 × 36 rompería las panorámicas. Digitalizar cada sección de 133 mm con su margen. Al montar el tríptico, la continuidad de una diagonal permite distinguir un error de avance de la interrupción prevista entre bandas.

## Material y fabricación

- **Cuerpo:** PETG negro opaco, interior negro mate, en **tres piezas** (61, 149 y 59 mm de ancho) unidas con ocho espigas, para que entre en una cama de 250 mm.
- **Respaldo:** mide 269 mm, así que no entra en esa cama. Puede hacerse en chapa de aluminio de 3 mm o en dos mitades con solape.
- **Frente:** placa de aluminio satinado.
- **Coronas, ejes y engranajes:** torneados o metálicos. Los dientes de 1,4 mm son frágiles en PETG.
- **Herrajes:** flejes de acero de 0,3 mm, tuerca 1/4-20 UNC y fieltro en los pasos de los ejes.

El STEP es un estudio de montaje con **70 piezas**. Quedan por cerrar con piezas reales: el largo real del cartucho (el modelo reserva 54 mm), el perfil de evolvente de los dientes, la precarga de los flejes, los apoyos del eje corto de rebobinado y un seguro que mantenga el mando arriba mientras se rebobina.

## Prueba de taller que decide la revisión siguiente

| Ensayo | Cómo hacerlo | Objetivo inicial |
|---|---|---|
| Transporte | Cargar tres tiras de descarte, marcar un cero común y avanzar diez cuadros con las bobinas a distinto diámetro | 142,5 ± 0,5 mm por cuadro, desfase entre tiras ≤ 0,5 mm, sin bucles ni rayas |
| Rebobinado | Al terminar, desembragar y rebobinar las tres tiras | Cada tira entra completa en su cartucho sin mover a las otras |
| Registro | Medir la emulsión en el centro y los extremos de cada ventana con los flejes montados. Fotografiar una carta con una diagonal | Diferencia de plano ≤ 0,3 mm y continuidad de la diagonal |
| Estanqueidad | Película virgen con el obturador cerrado al sol, comparada con un testigo guardado en oscuridad | Densidad comparable junto a la tapa, los ejes, los mandos y el obturador |
| Exposición | Medir el agujero en dos ejes. Pared uniforme y fachada con tres tiempos (½, 1 y 2 veces el corregido) | Caída centro–esquina, nitidez por franja y repetibilidad |

**Verificación digital** (`verificar.py`):

- 70 piezas y 2415 pares sin interferencias;
- cinco posiciones del obturador;
- 27 rayos libres al abrir y bloqueados al cerrar, y dos juntas opacas;
- el desembrague: la rueda sale del engrane, y cada corona queda arrastrada abajo y libre arriba;
- engranajes en fase y con las holguras de norma;
- 0,9 mm de margen para cartuchos de 54 mm;
- piezas del cuerpo imprimibles;
- tangencia de la recogida con tres radios de bobina.

Son simulaciones geométricas: la prueba con película decide.

Desde esta carpeta, con CadQuery 2.7, Blender 4.3 (o `bpy`) y ReportLab:

```bash
python verificar.py
```

```bash
python camara.py /tmp/triptico-cad
```

```bash
blender -b --python-exit-code 1 -P renderizar.py -- /tmp/triptico-cad vistas
```

```bash
python laminas.py diseno-T1.pdf
```
