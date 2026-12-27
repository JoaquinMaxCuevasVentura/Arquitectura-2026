# Jayri no es una ventana

**Marco conceptual del proyecto.** Este documento parte de las notas del seminario *Aproximaciones filosóficas al cine experimental* (13 y 15 de agosto de 2026) y las convierte en decisiones de diseño y en ensayos. La regla es simple: cada tesis tiene que cambiar algo en la cámara, en su uso o en su archivo. Si no cambia nada, se queda como cita.

## La tesis en una frase

La imagen no es inmaterial. El cine fotoquímico estuvo hecho de plata y el digital depende del litio, y Bolivia está en el centro de esa historia: el Cerro Rico de Potosí y el Salar de Uyuni. Toda imagen además es trabajo, cuerpo y tiempo, y la transparencia de la pantalla los esconde.

Jayri puede hacer operativa esa tesis, porque el proyecto ya tiene sus dos cuerpos:

- **Jayri de plata.** El negativo de papel del prototipo P1/P2 y las latas solarigráficas. La imagen es plata que se ennegrece.
- **Jayri de litio.** El sensor sin lente, la Raspberry Pi y su batería. La imagen es un cálculo que consume energía.

Antes de usarla, conviene precisar la tesis, porque la versión exacta es más fuerte que la versión épica:

- **La plata de Potosí y las emulsiones del siglo XX.** La conexión es genealógica, no una cadena de suministro trazable. Potosí fue sobre todo plata colonial. La plata de las películas y los papeles del siglo XX se compraba en el mercado mundial.
- **El litio de Uyuni.** Uyuni tiene unos 21–23 millones de toneladas de recursos, alrededor del 20% del mundo ([Mining.com](https://www.mining.com/?p=1197875); [CEDIB](https://www.cedib.org/wp-content/uploads/2026/06/Nuevo-Gobierno-Diferente-futuro-para-el-Litio.pdf)). Sin embargo, produjo apenas 948 t de carbonato en 2023 y unas 2.400–3.500 t en 2025, con la planta de Llipi muy por debajo de su capacidad ([Rumbo Minero](https://www.rumbominero.com/bolivia/ylb-3-500-toneladas-de-litio-y-83-961-toneladas-de-potasio-en-2025/); [Fastmarkets](https://www.fastmarkets.com/insights/bolivia-finally-enters-the-lithium-race/)). El litio de la batería de Jayri casi seguro **no** viene de Uyuni. Uyuni funciona hoy más como promesa que como fuente, y eso también es materia del proyecto.

La pregunta que la cámara puede responder con objetos, y no con discurso, es concreta: **¿de qué está hecha esta imagen, y quién y qué la hizo posible?**

## Nueve decisiones

### 1. Plata y litio: dos capas que no se mezclan

*Tesis: geología de los medios (Potosí y Uyuni).*

La idea inicial era un solo cuerpo con dos respaldos. No funciona, porque sin lente la máscara tiene que estar a 1–2 mm del sensor. Se probó entonces un cuerpo hermano con sensor ([L1, archivado](../archivo/jayri/digital/L1_sin_lente/README.md)), pero eso era rehacer una cámara digital. La forma que quedó viene de una propuesta de Joaco, la **cámara de dos capas** o de esgrafiado ([Jayri de litio](../archivo/jayri/digital/README.md)):

- **Abajo, lo hallado:** una huella pobre del lugar. Puede ser el negativo de plata del P3 o el ojo de doce píxeles de la cámara de litio.
- **Encima, la propuesta de la máquina:** lo que la máquina supone que hay ahí, calculado sin luz (terreno, cumbres, sol y luna, rumbo de la plata y del litio). Va en línea punteada violeta sobre una capa opaca.
- **La mano raspa.** La placa sale cubierta, y quien la hizo decide qué deja de la hipótesis y qué destapa de la huella.

Una cámara y un algoritmo aplanan en una sola superficie lo que registró la luz y lo que impuso el cálculo. Aquí las dos capas se fabrican por separado, en la misma geometría y con marcas de registro, y nunca se mezclan solas.

Después Joaco propuso el paso siguiente: **una sola cámara** ([P5](../archivo/jayri/unica/README.md)). La plata y el litio quedan en el mismo cuerpo y hacen sus capas en la misma toma: el estenopo expone el papel y la imprenta de abajo saca la tira violeta. El litio está en la base, a la vista de la cuenta geológica.

Al final Joaco eligió la [P6](../archivo/jayri/p6_primera/README.md): la cámara es solo de plata, sin impresora ni electrónica. El cálculo de la máquina se hace después, con los datos anotados de la toma, y la mano lo pasa a la placa y lo raspa. El litio queda fuera de la cámara.

Cada prototipo lleva además una **cuenta geológica**: qué material tiene cada pieza, de qué mineral viene y si su origen se conoce. Están el PETG (petróleo), el aluminio del estenopo (bauxita), la plata del papel, el silicio del sensor, el cobre de los cables y el litio de la batería. Mejorar la función también importa minerales. La primera idea para el respaldo del P2 eran imanes de neodimio, una tierra rara refinada casi toda en China. Se descartaron por geometría, pero de haberse usado, la cuenta tendría que haberlo dicho.

### 2. El soporte muere a la vista

*Tesis: Morrison, Reeves, Sharits; la ontología del cadáver fílmico.*

El papel solarigráfico no se revela ni se fija, así que sigue ennegreciéndose con cada escaneo. En vez de esconder ese deterioro, se mide:

- **Serie de escaneos:** el mismo papel se escanea los días 0, 7, 30 y 90 con ajustes fijos. La serie es la agonía del soporte, registrada.
- **Entierro (variante Reeves):** después de exponerse, un segundo papel se entierra en un frasco perforado durante un ciclo lunar en tierra de La Paz, y luego se escanea. Que sea una sola hoja y que se recupere: la gelatina y la plata no deben quedar en el suelo.

### 3. La calibración a la vista

*Tesis: China Girl, Landow, Genevieve Yue.*

La industria escondía su imagen de calibración en el laboratorio, y esa imagen era un rostro de mujer. La imagen de calibración de Jayri es la **luna llena** fotografiada a través de cada placa (ver el [ensayo 2](../ensayos/02_sin_lente_en_computadora/README.md)). Regla de archivo: **ninguna reconstrucción se publica sin su PSF, el número de su placa y la fecha de la luna que la calibró.**

Los negativos de papel llevan su propio "edge lettering", como en Landow: en el P2, el marco del papel tiene muescas que dejan marcas en el margen de cada negativo. Identifican la cámara y la orientación, así que el arriba de cada hoja deja de ser ambiguo.

### 4. No hay imagen sin modelo

*Tesis: transparencia de Bazin y Walton frente al materialismo; IA y "trabajo sin trabajador".*

La toma cruda de una cámara sin lente desmiente la transparencia: no se ve nada a través de ella hasta que un modelo físico, la PSF, la resuelve. La simulación del ensayo 2 lo muestra. Con la PSF del dibujo, que es lo que la máquina cree, la imagen no desaparece: **se descompone**.

Postura del proyecto: Jayri reconstruye con un modelo físico explícito (ADMM, unos 2 minutos de CPU), no con redes neuronales entrenadas. Cada píxel responde a una PSF medida. La restauración neuronal (*Deep Camera Obscura*) se usa solo como contraste crítico, para mostrar lo que la red inventa allí donde la luz no llegó.

### 5. La profundidad se fabrica

*Tesis: Ken Jacobs, Disorient Express y Capitalism: Slavery.*

El par de tomas con *shift* (0 y +10 mm) parece un par estéreo, pero no lo es. El estenopo se mueve 10 mm y la imagen está a 55 mm, así que una fachada a 10 m se corre apenas 0,055 mm en el papel. Eso es seis veces menos que el desenfoque del estenopo (0,33 mm).

Si se alternan en parpadeo, las dos tomas no dan volumen: dan un **corrimiento del plano**, la imagen que sube y baja. Es el aplanamiento de *Disorient Express*, no la profundidad de *Capitalism: Slavery*.

Para el volumen hace falta una base horizontal de alrededor de 1/30 de la distancia: unos 30 cm para una fachada a 10 m, lo que da 1,65 mm de desplazamiento en el papel. La propuesta es un **riel estéreo**: dos tomas con la misma Jayri, corrida 30 cm entre una y otra. El [visor de parpadeo](../ensayos/05_parpadeo/) alterna dos tomas cualesquiera a 1–24 Hz, y también pliega y espeja la imagen.

### 6. Mano y máquina

*Tesis: Brakhage y Snow, las dos muertes del sujeto cartesiano.*

El proyecto ya tiene los dos polos, y conviene nombrarlos así:

- **Por exceso de cuerpo:** placas perforadas a mano, cuyo error es la firma de quien las hizo, y la cámara oscura donde se calca la proyección (ruta 3a).
- **Por ausencia de cuerpo:** el mojón solarigráfico, que expone un ciclo lunar entero sin nadie, como *La Région Centrale* o el "mundo sin nosotros" de Daxa Miranda.

**Propuesta participativa, "una placa por persona".** En un taller, cada participante perfora y firma su propia placa. Todas se calibran la misma noche de luna llena. La imagen tomada con una placa solo se reconstruye con la PSF de esa mano, así que la imagen le pertenece a quien la perforó. El archivo de placas es un archivo de manos. Esto responde a la vez a "sobran pueblos" (Sanjinés y Ukamau, contra el "falta un pueblo" de Deleuze) y a los nombres que Varela devuelve a los extras de *Tooba*.

### 7. Calendario en vez de guion

*Tesis: Frampton, Ruiz y el cierre del seminario: inventar sistemas formales propios.*

Jayri no tiene guion. Tiene un **calendario lunar**:

- Las exposiciones van de luna nueva a luna nueva, es decir, un *phaxsi*.
- Las placas se calibran en luna llena, la *urt'a*.
- Los escaneos de deterioro caen en fechas fijas.

El calendario es astronómico y verificable. Ordena la obra igual que el abecedario ordena *Zorns Lemma*.

Advertencia que el propio seminario hace: **sin folklorizar.** Jayri usa el calendario de la luna, no escenifica rituales ajenos. Si alguna vez trabaja con una comunidad, el protocolo es el de esa comunidad.

### 8. Pasar por el papel

*Tesis: los Paper Prints anteriores a 1912.*

Antes de 1912, en Estados Unidos las películas no se podían registrar como tales, así que se copiaban cuadro por cuadro en tiras de papel fotográfico. La Biblioteca del Congreso recibió unas 6.000 ([LoC Magazine, 2019](https://webcf.waybackmachine.org/web/20220722183328/https:/loc.gov/lcm/pdf/LCM_2019_0102.pdf)). Décadas más tarde, Kemp Niver las volvió a fotografiar sobre película, y de ellas salió, por ejemplo, el material de *Tom, Tom, the Piper's Son* de Jacobs.

Jayri ya trabaja así: cada negativo de papel es un cuadro. La herramienta [Paper Print](../ensayos/04_paper_print/) hace el viaje completo en las dos direcciones:

1. Arma con cualquier serie de imágenes pliegos imprimibles con marcas de registro.
2. Recupera los cuadros a partir del escaneo de esos pliegos.

Cada paso por el papel deja pérdida y deformación, y esa pérdida se mide. Sirve para las tomas crudas sin lente (imprimir el "ruido"), para las series de deterioro y para los pares de parpadeo.

### 9. Reuso y contra-extracción

*Tesis: el ethos barroco (Echeverría, Sarduy, Botey) y el found footage de Varela.*

Preferir lo recuperado antes que lo nuevo, y decirlo en la lista de compras:

- **Para el estenopo:** aluminio de lata de gaseosa.
- **Para el papel:** papel fotográfico vencido.
- **Para la ruta 3b:** escáneres USB desechados.
- **Para el banco digital:** módulos de cámara recuperados.
- **Para el cuerpo:** sobrantes de filamento.
- **Para la batería:** celdas 18650 rescatadas de baterías de laptop. Solo con un probador de capacidad y un cargador con protección, porque una celda dañada puede incendiarse.

Así, la batería de Jayri de litio no suma extracción nueva.

## Qué cambia en el proyecto

| Decisión | Dónde queda | Estado |
|---|---|---|
| Muescas de borde en el marco del papel | `jayri/prototipo/cad.py` (desde P2) | Hecho en el CAD |
| Cuenta geológica de piezas | `jayri/prototipo/compras.md` | Hecho para P3 |
| Paper Print: imprimir y recuperar | `ensayos/04_paper_print/` | Hecho y probado con escaneo simulado |
| Visor de parpadeo y pliegue | `ensayos/05_parpadeo/` | Hecho |
| Serie de deterioro y entierro | `ensayos/01_latas_solarigraficas/guia.md` | Protocolo agregado |
| Plata y litio como dos capas de una placa | `jayri/digital/` y `ensayos/06_esgrafiado/` | Software y visor hechos, cuatro borradores de forma; falta el ojo de doce píxeles real |
| Riel estéreo | Accesorio | Pendiente |
| Taller "una placa por persona" | Propuesta | Pendiente |

## Lecturas que sostienen cada decisión

Peter Wollen, "'Ontology' and 'Materialism' in Film" (1976) · André Bazin, "Ontología de la imagen fotográfica" · Kendall Walton, "Transparent Pictures" (1984) · Genevieve Yue, *Girl Head* (2020) · Hannah Frank, *Frame by Frame* (2019) · Rosalind Krauss, "Video: The Aesthetics of Narcissism" (1976) · Annette Michelson sobre Vertov y Kubrick · R. Bruce Elder sobre Brakhage y Snow · Stanley Cavell, *The World Viewed* (1971) · Raúl Ruiz, *Poética del cine* · Vivian Sobchack, *The Address of the Eye* (1992) · Bolívar Echeverría, Severo Sarduy y Mariana Botey sobre el barroco. Las obras citadas son las de las notas del seminario.
