# Jayri de litio · la cámara de dos capas

La ruta de adquisición P5-C guarda el intervalo del Hall, el alcance al abrir, la lectura del MLX y la carga por toma. También prepara el calco violeta para la mesa de vidrio. [Uso en la Pi, cableado y límites de la prueba](../unica/revision_compacta.md#de-la-tapa-al-acta).

> **Desde el 30-11-2026 la parte de litio vive dentro de la cámara única [P5](../unica/README.md).** Este software calcula e imprime su tira. Los borradores LA–LD de más abajo quedan como antecedente.

La versión de litio **no es una cámara digital**. Es la propuesta de Joaco, la *cámara de esgrafiado*, una respuesta directa a Paragraphica y al método de los pasteles al óleo de *Cosecha de piedras*. Una cámara o una IA aplanan en una sola superficie lo que registró la luz y lo que impuso el cálculo. Jayri los separa en dos capas que nunca se mezclan solas:

- **Abajo, lo hallado.** Una huella pobre del lugar, casi ciega. Puede ser el negativo de plata del [P3](../prototipo/README.md), un ojo de **doce píxeles** (un estenopo y 4 × 3 fotodiodos, como los ~12 px del pie de la lámina de *Contenida*) o un ojo **térmico** de 32 × 24 (MLX90640), que ve calor y materia, no caras.
- **Encima, la propuesta de la máquina.** Lo que la máquina supone que hay ahí, calculado sin luz: el terreno, las cumbres, el sol y la luna aunque estén detrás de un cerro o bajo tus pies, y hacia dónde quedan la plata (Cerro Rico) y el litio (Salar de Uyuni). Va en **línea punteada violeta** sobre una capa opaca de cera, grafito o pastel.
- **El gesto.** La placa no sale terminada: sale cubierta. La mano **raspa** (esgrafía) o **despega** (*décollage*) la capa de la máquina y decide qué le cree a la hipótesis y qué destapa de la huella.

![Visor de esgrafiado: la placa del Illimani con varias pasadas raspadas; debajo aparecen los doce píxeles](muestras/visor_raspado.jpg)

El cuerpo con sensor y máscara del primer intento quedó archivado en [`L1_sin_lente/`](L1_sin_lente/README.md): recreaba una cámara digital.

## Lo que ya funciona

El software corre sin red y sin hardware. Los proyectos de los que se tomó cada idea están en [análogos](../../investigacion/analogos.md).

| Archivo | Qué hace |
|---|---|
| [`software/datos.py`](software/datos.py) | Lo que la cámara sabe sin luz: horizonte calculado con el terreno (SRTM, teselas de La Paz en `software/terreno/`) y la curvatura de la Tierra; sol y luna con su fase, en aymara cuando es *jayri* o *urt'a*; distancia y rumbo al Cerro Rico y al Salar de Uyuni |
| [`software/acta.py`](software/acta.py) | Escribe el **acta** de la toma en castellano. Si algún día se sueña una imagen con un modelo, prepara también la indicación en inglés, que se imprime junto al acta |
| [`software/capas.py`](software/capas.py) | Arma las dos capas **en la misma geometría**, con cruces de registro: la del ojo de doce píxeles, la del ojo térmico o la del P3 (55 mm, 60 × 80, *shift* 0 o +10). La capa de encima sale de cuatro maneras: PNG para el visor; `encima_plotter.svg` hecho con vpype, donde cada punto es un golpe de pluma y el texto va en letra Hershey; `encima_estencil.pdf` en A4 a escala 1:1 para una impresora de esténcil (M08F o TP88), que en papel de tatuaje sale violeta; y `encima.svg` para ver o estarcir |
| [`software/jayri_litio.py`](software/jayri_litio.py) | La toma: con `--simular` usa escenas de prueba; en la Pi lee GNSS, orientación, aire y los doce fotodiodos. **La parte de la Pi no se probó en hardware** |
| [`software/probar_litio.py`](software/probar_litio.py) | Pruebas: terreno, luna, ida y vuelta de la proyección en las tres geometrías, separación de capas, GNSS, plotter, esténcil y ojo térmico |
| [`../../ensayos/06_esgrafiado/`](../../ensayos/06_esgrafiado/README.md) | Visor para raspar o despegar en la pantalla. **Registra cada incisión de la mano** en JSON y la reproduce igual al píxel. Incluye cómo hacer la placa a mano |
| [Herramientas](../../investigacion/herramientas_litio.md) | Los repositorios que reunió Joaco, verificados, y qué se hizo con cada uno |

```bash
python software/jayri_litio.py --simular todas
```

```bash
python software/probar_litio.py
```

Las pruebas comprueban que, desde el centro de La Paz, el Illimani forma el horizonte a 41 km y 3,6°, que el Huayna Potosí queda tapado por el borde de El Alto, y que con *shift* +10 el borde de arriba de la placa de plata ve 42,3°, como el P3.

### Cuatro placas de muestra

Cada carpeta tiene el acta, las dos capas y un `esgrafiado.html` que se abre con doble clic y se raspa con el dedo o el ratón.

| Placa | Momento | Qué propone la máquina |
|---|---|---|
| [Illimani](muestras/illimani/esgrafiado.html) | 18-06-2027, 18:30 | La luna llena sale junto al Illimani, tres días antes del Willkakuti. El Mururata queda detrás de un cerro y el sol bajo tus pies |
| [Illimani, en plata](muestras/illimani_plata/esgrafiado.html) | El mismo momento | La misma propuesta en la geometría del P3 con *shift* +10, para registrarla sobre la copia del negativo. Abajo queda el lugar de la copia de plata: se carga el escaneo con el botón "Abajo…" |
| [Illimani, térmica](muestras/illimani_termica/esgrafiado.html) | El mismo momento | Abajo, el ojo térmico simulado: cielo a unos −20 °C, terreno a la temperatura del aire y la luna como un píxel apenas más tibio |
| [Plata y litio](muestras/plata_y_litio/esgrafiado.html) | 08-12-2026, 10:00 (*jayri*) | Mirando al sur-sudeste, el Cerro Rico a 429 km y el Salar de Uyuni a 410 km, los dos dentro del cuadro y detrás del horizonte |
| [Bajo tierra](muestras/bajo_tierra/esgrafiado.html) | 09-12-2026, 00:00 (*jayri*) | Mirando al suelo: la luna nueva y el sol a 46° y 50° bajo tus pies. Los doce píxeles casi no ven nada y la máquina los dibuja igual |

El acta de la placa del Illimani en plata:

```
Viernes 18 de junio de 2027, 18:30 (hora de Bolivia).
Lugar: cerca de La Paz, -16,4957, -68,1336, a 3.647 m.
Miras al este-sudeste (116°), 0° hacia arriba. Alcance: 60 km.
Ves el Illimani (6.371 m en el terreno), a 41 km, 3,6° sobre el horizonte.
Detrás del cerro, sin verse, está el Mururata, a 35 km.
Luna: urt'a (luna llena), 100 % iluminada, 14,1 días.
La luna está 7° sobre el horizonte, dentro del cuadro.
El sol está 6° bajo el horizonte, a tu espalda.
La plata (el Cerro Rico de Potosí) queda a 429 km, al sudeste, dentro del cuadro, detrás del horizonte.
El litio (el Salar de Uyuni) queda a 410 km, al sur, 55° a la derecha, detrás del horizonte.
```

El acta dice "6.371 m en el terreno" porque el modelo de elevación, con píxeles de unos 150 m, redondea la cumbre del Illimani (6.438 m). La máquina declara lo que supone con los datos que tiene.

Los doce píxeles y las temperaturas de las muestras son **simulados**: salen de un modelo grueso de cielo, terreno, sol y luna, no de una medición. Hasta tener el ojo, la capa de abajo es una prueba del flujo, no un hallazgo.

**Por qué ojos pobres y no una cámara degradada.** Una cámara buena reducida por software vio todo antes de olvidarlo. Doce fotodiodos o un MLX90640 no pueden ver más: a 3 m una cara cubre poco más de 2 píxeles térmicos. La renuncia a mirar está en el sensor y no en un filtro ([herramientas](../../investigacion/herramientas_litio.md)).

## Borradores de forma

Cuatro volumetrías a partir de las referencias de diseño nuevas: el círculo sobre el cuadrado y el brazo con pivote de los bocetos, el cubo blanco con pomo de aluminio y tres puntos, y el disco de aluminio con palanca de la Olympus O-Product. Se generan con [`borradores/borradores.py`](borradores/borradores.py) y el renderizador de las alternativas.

![Cuatro borradores de Jayri de litio](borradores/borradores.jpg)

| | Idea | Dónde está la placa | Ojo | Medidas (mm) |
|---|---|---|---|---|
| **LA · Disco y brazo** | La cámara dibuja. Un plato de aluminio, que desborda el cuadrado, gira la placa encerada, y un brazo con pivote en la esquina la puntea en violeta. Es un plotter polar: la línea sale punteada porque la pluma golpea | En el plato del frente | Arriba a la izquierda, con tres puntos | 128 × 133 × 54 |
| **LB · Placa O** | El cuerpo de L1 (aletas y soporte doblado) con un disco de aluminio por frente, tres bocas y una palanca que cierra el ojo. La plancha vuelve como palanca | Afuera, en el taller | En el disco, junto a una luna de tinta electrónica | 146 × 82 × 55 |
| **LC · Cubo blanco** | Solo sabe y escribe: el ojo en un anillo de aluminio, tres puntos y un pomo cilíndrico. Atrás, toda la cara es tinta electrónica con el acta | Afuera, en LD | Al centro | 81 × 93 × 50 |
| **LD · Tornamesa** | El taller de LC. Plato horizontal con la placa, brazo con pivote y pluma violeta, y un nicho donde se apoya la cámara para pasarle el acta | En el plato | El de LC | 200 × 115 × 160 |

**Recomendación: LC + LD.** Separan *tomar* de *dibujar*, como la plata separa la cámara del cuarto oscuro. Así la cámara es chica y gasta poco litio en la calle. La placa se arma en orden en el taller: lo hallado, la capa opaca, la propuesta y la mano. LA es el objeto más fuerte, una cámara que entrega la placa cubierta en el acto, pero exige llevar placas ya encimadas sobre su huella y un plotter dentro del cuerpo. LB conserva el cuerpo de L1 que había elegido Joaco. LC toma casi literal la referencia del cubo blanco: si se desarrolla, hay que alejarla.

## Hardware previsto (nada comprado ni probado)

| Para | Componente | Nota |
|---|---|---|
| Calcular | Raspberry Pi Zero 2 W | Bs 400 en AWERS (código 03848, según la lista de Codex) |
| Dónde | Módulo GNSS por UART (NEO-6M o NEO-M8N) | La antena tiene que ver el cielo: debajo de la tapa de arriba, en plástico |
| Hacia dónde | BNO055 (rumbo e inclinación con fusión a bordo) | Más simple que calibrar un magnetómetro suelto; hay que calibrarlo lejos de hierro |
| Aire | BME280 | Temperatura y presión para el acta |
| El ojo | Estenopo de 0,2 mm a 20 mm (óptimo de Mielenz: 0,19) y 12 fotodiodos (BPW34) en 4 × 3, leídos con tres ADS1115 | Da un campo de unos 58° × 45° con píxeles de unos 15°. Hay que medir la sensibilidad en penumbra |
| El ojo térmico | MLX90640BAB (32 × 24, 55° × 35°) por I²C | Alternativa al de doce: ve de noche. `Sensores.termica()` lo lee; sin probar |
| La salida violeta | Impresora térmica A4 de esténcil (Phomemo M08F o TP88) y papel hectográfico de tatuaje | Driver `M-Wham/m08f-printer`: `m08f print encima_estencil.pdf` |
| Litio | Celda 18650 recuperada, cargador y elevador, e INA219 | El INA219 mide la carga que gasta cada toma. **Falta escribirla en el acta** |
| El acta | Tinta electrónica de 2,9" (LC) o el visor del taller | Pendiente |
| El taller (LD) | Dos motores paso a paso (plato y brazo), un micro servo que hace golpear la pluma y una pluma violeta | Pendiente de diseño |

## Cuenta geológica

La capa de encima es casi gratis en litio: calcular el horizonte y la luna lleva segundos en la Pi. El gasto está en llevar la cámara encendida esperando la fijación del GNSS. Si algún día la propuesta se sueña con un modelo de imágenes en la propia Pi (OnnxStream corre SDXL Turbo en una Zero 2 en unos 29 minutos, según su autor), cada imagen movería del orden de una décima de gramo de litio entre los electrodos de la celda (estimado con unos 3 W durante 29 minutos: 0,44 Ah, unos 115 mg de litio). Esa cifra tendría que ir en el acta. Ver [análogos](../../investigacion/analogos.md).

## Pendiente

- Armar el ojo de doce píxeles y medirlo con luz real.
- Escribir en el acta la carga de cada toma (INA219) y los gramos de litio que movió.
- Decidir entre LC + LD, LA o LB y modelarla de verdad, con verificación.
- Probar a mano las capas opacas (cera, grafito, pastel al óleo, témpera con jabón) y las tres maneras de poner el violeta (plotter, estarcido, papel carbónico violeta). Ver el [ensayo 6](../../ensayos/06_esgrafiado/README.md).
- Traer calles, ríos y topónimos de OpenStreetMap (con `overpy`, desde una computadora con red) y proyectarlos. Por ejemplo, el Choqueyapu embovedado bajo el centro ([herramientas](../../investigacion/herramientas_litio.md)).
- Probar si la tinta hectográfica del esténcil se transfiere a cera, pastel o grafito.
