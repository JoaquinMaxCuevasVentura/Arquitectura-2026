# Jayri P2 · prototipo de taller

Jayri usa el desplazamiento del estenopo para encuadrar una fachada con la cámara nivelada. El frente facetado se mantiene fijo. Dentro de él se mueven el cráter y la hoja del obturador. Al cerrar la hoja, su pestaña queda abajo. Al abrirla, la pestaña queda al costado y la concavidad queda a la vista. La costilla quebrada prolonga la base, protege el costado y ofrece un paso para el fiador del pasador.

[Planos técnicos, seis láminas A4](planos-P2.pdf) · [STEP, seis STL y dos DXF de juntas](fabricacion.zip) · [Maqueta editable de esta revisión](P2.blend) · [Compras, proveedores y cuenta geológica](compras.md)

![Jayri P2 en estado elevado y abierto. La hoja pivotante se aparta del cráter. Arriba se ven el alojamiento del nivel y las líneas de mira.](P2.jpg)

## Revisión P2 (30-11-2026)

P2 conserva la arquitectura de P1 y corrige su uso real. Cada cambio y su comprobación están en [`../../revision_codex.md`](../../revision_codex.md).

- **Respaldo sin herramientas.** E engancha abajo con una lengüeta y se cierra arriba con dos tornillos moleteados, en lugar de cuatro tornillos M3 por hoja.
- **Hoja D imprimible.** Pasa de 0,05 mm de juego a 0,6 mm, con un reborde de laberinto en C que deja 0,2 mm por encima.
- **Caja sin bultos.** Los refuerzos de los insertos ya no asoman sobre la tapa superior.
- **Nivel de burbuja Ø12** en la cara superior.
- **Líneas de mira grabadas:** el campo horizontal arriba, el vertical en las dos alturas a la izquierda.
- **Muescas de borde** en el marco del papel: dos en el lado −Y y una en el lado −X. Cada negativo lleva su código y su orientación: en el positivo bien orientado quedan dos marcas arriba y una a la derecha.

Lo que sigue es la guía de taller de P1, actualizada donde P2 cambia algo.

## Qué cambió y por qué

| Hallazgo en el concepto | Decisión en P1 | Alcance comprobado |
| --- | --- | --- |
| La palanca del render dejaba indefinido qué superficie interceptaba la luz. | Hoja D de Ø41 que gira sobre C, ranura de 90° y perno de tope. El cierre cubre una boca útil Ø35. | En tres alturas, nueve rayos por altura pasan al abrir y chocan con D al cerrar. Las fugas oblicuas y la fricción requieren ensayo con papel. |
| La leva ilustrada carecía de una transmisión completa hasta C. | Guía capturada por B y pasador extraíble con dos asientos separados 10 mm. El cráter, la máscara simple y D se desplazan juntos. | Se revisaron 15 estados nominales de las cinco piezas impresas, por intersección de sólidos. La repetibilidad del asiento queda a medir. |
| El aro conceptual para trípode ofrecía unos 1,2 mm de rosca, menos de un paso completo (1,27 mm). | Tuerca de acero 1/4-20 UNC retenida en el pie. Insertos M3 con refuerzos locales Ø10,5 soportan los desmontajes: en P2 son seis, cuatro delante y dos detrás arriba. | Hay un canal lateral para introducir la tuerca y alojamientos independientes para los insertos. Probar la longitud del tornillo del trípode y la resistencia de la base. |
| El espesor de papel, el presor y la posición de la espuma afectaban la distancia de registro. | A apoya la emulsión contra un marco a 55 mm. E comprime la hoja con un presor independiente. Dos juntas reemplazables tienen contornos DXF. | Se comprobó la geometría nominal. Papel, espuma y adhesivo reales determinan planitud, compresión y rozamiento. |
| El metal de las referencias aparecía antes de resolver cómo se fabricaría. | Núcleo, costilla, frente y disco como sólidos imprimibles en PETG opaco. El vacío lateral de 11 mm se usa para el fiador y para tomar el canto. | [Vista en gris](volumen.jpg) para comparar masas y vacíos. Probar el alcance de los dedos en una impresión a escala. |
| La maqueta inicial de Blender y las láminas podían divergir. | Las vistas seccionan el B-Rep. Blender importa las siete piezas ya posicionadas del STEP exportado, trabaja a escala métrica y conserva sus nombres. | Un manifiesto identifica el STEP, los generadores, el PDF, las imágenes y el archivo Blender de la revisión. [Manifiesto](revision.json) |

## Qué llevar al taller

La envolvente del conjunto impreso, elevado y abierto, es de unos **107 × 112 × 72 mm**, sin cabezas comerciales ni fiador. En P2 hay seis insertos M3: cuatro delante y dos detrás arriba. La fijación del trípode es imperial. El conjunto STEP contiene A–E, G y H. Los STL A–E se importan por pieza en mm. F tiene su propio STEP y STL. El CAD omite tornillos, pasador y espumas comerciales. Conservar las medidas reales de esos componentes en la bitácora. [Láminas JY-P2](planos-P2.pdf)

1. **Imprimir una probeta de guía e inserto.** Empezar con el PETG negro del lote de producción y medir en frío. Ensayar el piloto Ø4,4 con el inserto realmente comprado. La guía prevé 0,25 mm por lado. Probar una muestra a contraluz. En A, orientar la impresión con la cámara abierta hacia arriba si el laminador permite sostener el borde frontal y retirar cada soporte por la abertura trasera. Mantener limpias las caras de guía y pulir las rebabas.
2. **Medir y preparar la abertura.** Agujerear una lámina de 10 × 10 mm, desbarbar y medir en dos direcciones con microscopio o escáner calibrado y luz transmitida. Objetivo Ø0,33 ±0,02 y espesor 0,02–0,04 mm. Pegar por los bordes en el dorso de C. El espesor del adhesivo y la lámina requieren comprobación en todo el recorrido.
3. **Armar el frente.** Insertar las seis roscas M3 (cuatro delante, dos detrás arriba), alojar la tuerca de trípode y pegar el nivel de burbuja Ø12 en su alojamiento superior. Retener la tuerca cerrando el acceso lateral. Cortar los sellos con los perfiles DXF a escala 1:1. Introducir C desde el dorso de B y fijar B a A. Instalar D **desde el frente**, pasar el M2 × 6 por su arandela y ajustar sobre el piloto roscado de C. Sentir ambos topes sin forzar el perno. Colocar pasador Ø2 con 4,7 mm útiles bajo cabeza y fiador.
4. **Ajustar las juntas y el respaldo.** El fondo de la junta frontal queda a 0,85 mm de la cara corredera, el posterior admite 0,70 mm comprimidos. Para espuma gruesa, probar alternativas hasta que B/E asienten y C deslice. En P2, la hoja D queda a 0,6 mm de la corona y a 0,2 mm del reborde de laberinto. Medir el giro y la luz rasante con la hoja cerrada. Para papel de 0,24 mm, el presor de E debe llenar aproximadamente 1,01 mm una vez comprimido.
5. **Cargar y exponer.** Bajo la luz de seguridad adecuada, cargar una hoja de 64 × 84 mm con la emulsión contra el marco de 60 × 80. Enganchar la lengüeta de E en la ranura de la base, cerrar E y apretar a mano los dos tornillos moleteados. Encuadrar con las líneas de mira y nivelar con la burbuja. Sobre el trípode nivelado, cerrar D, retirar el pasador, empujar el borde de C y volver a insertar el pasador. Abrir y cerrar D para la toma. Cualquier cambio de altura se hace con D cerrado.

### Apilamientos y conjunto crítico

| Cierre dimensional | Nominal | Extremos propuestos para la probeta |
| --- | --- | --- |
| Ancho de alojamiento menos ancho de C | 44,50 − 44,00 = 0,50 de juego total | Si ambas anchuras se obtienen a ±0,10, quedan 0,30–0,70 mm. Medir en tres alturas antes de lijar. |
| Profundidad útil menos espesor de C | 3,30 − 3,00 = 0,30 axial total | Para ±0,06 en cada dimensión quedan 0,18–0,42 mm, antes de película o cinta. Estas tolerancias son objetivos de ajuste en taller. |
| Apoyo de papel menos plano de lámina | 55,00 mm | Objetivo montado ±0,35. Medir en ambas alturas con calza testigo y regla de profundidad. La inclinación se mide en las cuatro esquinas. |
| Borde de D sobre boca de C al cerrar | (41 − 35) / 2 = 3,00 mm de solape radial nominal | Registrar luz oblicua y resistencia de giro. El cono, un disco plano y una intersección ideal de rayos dejan abiertas las reflexiones y las fugas laterales. |

**Esquema de la opción con leva para metal.** El mando de altura mueve una excéntrica con 5 mm de excentricidad. Un pin excéntrico en una ranura horizontal solidaria a C absorbe el desplazamiento lateral. Para la media vuelta entre extremos, el alzado nominal es `y = 5 × (1 − cos θ)` mm, con 0, 5 y 10 mm a 0°, 90° y 180°. Dimensionar la longitud útil de la ranura para la excursión horizontal de 5 mm más el diámetro del pin y holguras, según el tramo angular usado. Prever topes de C, ajuste de precarga y acceso al eje. D conserva su propio pivote y tope para que el cambio de altura con la hoja cerrada mantenga protegido el papel. Diámetro de pin, ejes, espesores de chapa, variante de material y posición del mando quedan por definir con el taller. El modelo entregado prueba la solución por pasador.

![Excéntrica y corredera de la variante metálica en tres posiciones](leva.svg)

**Terminación industrial.** Un frente B mecanizado admite facetas planas y tornillos accesibles desde una sola cara; las guías traseras exigen un segundo amarre. Un cráter torneado por separado necesita asiento y unión a la corredera que mantengan el plano de la lámina. Definir su concentricidad en relación con la garganta y ennegrecer el cono interior. Para A metálico, separar costilla de núcleo y medir radio interior, espesor y recuperación antes de cortar el desarrollo de chapa. Los DXF entregados son patrones de espuma.

## Ensayos de aceptación

| Ensayo | Procedimiento y criterio propuesto |
| --- | --- |
| Movimiento y agarre | Hacer 20 ciclos de altura y apertura sobre trípode. Marcar la posición en un blanco. Verificar 10,0 ±0,2 mm entre asientos y que abrir D no desenganche C. Probar con mano desnuda y guante. Anotar dónde apoyan los dedos, si rozan G o si la fuerza desplaza el encuadre. |
| Luz parásita | En cada altura, exponer **con D cerrado** el frente, la costilla y la junta trasera a una lámpara durante 10 min. Revelar junto con una tira del mismo lote guardada a oscuras. Escanear juntas con niveles fijos. Rechazar cualquier banda localizada repetible que supere tres desviaciones del ruido de la tira. |
| Campo y exposición | Negativo centrado y elevado, misma fachada, luz y revelado. El borde superior pasa teóricamente de +36,0° a +42,3°. En la esquina más alejada se esperan 2,17 EV de pérdida geométrica ideal a +10. Añadir una pared uniforme para distinguir sombras de viñeteo. [Bitácora](../../ensayos/03_fachada_con_shift/README.md) |
| Tiempo inicial | Con Ø0,33 y 55 mm se trabaja a f/167. Como aproximación, con lectura de 1/125 s a f/8 e ISO 100 y papel supuesto EI 6, resultan 58 s antes de corregir reciprocidad. Probar 29/58/116 s, mismo lote y luz. Estimar sensibilidad y reciprocidad con esa emulsión y revelador. |
| Fijación | Apretar a mano sobre la zapata real. Verificar que la tuerca apoye y que el tornillo no haga fondo. Fotografiar una marca antes y después de los 20 ciclos. Comprobar desplazamiento y fisuras del pie o de los alojamientos de insertos. |

## Qué demuestran las dos imágenes

El pulgar corresponde a una reconstrucción ADMM con una captura y una PSF de cinta del conjunto **TapeCam de LCAV/EPFL**. La fachada y la placa «perforada a mano» corresponden a una simulación con 24 agujeros nominales de Ø0,15 mm. Reejecutamos el programa del proyecto con la semilla publicada y el CSV coincidió en todas las filas. Para esa escena y esa realización, el PSNR pasó de **11,65 a 16,53 dB** usando la PSF de la máscara perturbada. En el barrido a 50 µm, otra realización, el par fue **13,47/15,64 dB**. La cifra de 12,4 µm corresponde al muestreo efectivo del ensayo. El píxel nativo del sensor HQ es de 1,55 µm. [Ensayo reproducible y procedencia](../../ensayos/02_sin_lente_en_computadora) · [LenslessPiCam](https://github.com/LCAV/LenslessPiCam)

**Primer contraste físico.** Montar una máscara marcada en F sobre tres apoyos y dos espigas. Medir distancia placa–sensor, empezar con el objetivo de 2 mm sólo si la montura concreta lo permite. Capturar en RAW el punto, el oscuro y una escena, y repetir tras tres remontajes. Comparar la misma captura reconstruida con PSF propia y de diseño, y medir centroide y energía de borde. La herramienta local también acepta un diseño de agujeros en CSV para calcular su patrón aproximado de Fresnel. [Procedimiento y comando de análisis](../../.agents/skills/jayri-psf-bench/SKILL.md)

**Piloto solar en paralelo.** En La Paz, el mediodía del solsticio de diciembre llega a unos 83° hacia el sur. Con la cámara nivelada, +42,3° deja fuera ese tramo. Comparar dos latas A/B iguales mirando al sur con agujeros a 6 y 11 cm desde el fondo. Reservar otra A para una semana de control de lluvia y un tubo largo C para el ciclo estacional al norte. El papel solarigráfico se digitaliza antes de cualquier procesado químico. La ruta de dibujo por cámara oscura o barrido con escáner sigue abierta si el resultado más interesante es el registro del tiempo. [Geometría y calendario del ensayo local](../../ensayos/01_latas_solarigraficas/guia.md) · [Comparación de las tres rutas](../../investigacion/rutas.md)
