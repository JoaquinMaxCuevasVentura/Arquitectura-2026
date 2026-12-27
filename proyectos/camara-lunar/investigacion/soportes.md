# Qué puede recibir la imagen además del papel fotográfico

27-12-2026. Responde a la pregunta de Joaco sobre la hoja de entrada: si la cianotipia u otro material puede reemplazar al papel fotográfico.

## La respuesta corta

**La cianotipia sí es pertinente, pero no dentro de la cámara para una fachada.** Le falta sensibilidad: el estenopo de Jayri entrega una fracción de luz tan chica que una fachada al sol pediría de días a años. Sirve en otros dos lugares, y en los dos dice algo que el papel no dice:

1. **Como capa de abajo de la placa.** El negativo de papel se copia por contacto al sol sobre cianotipia. La toma sigue siendo de plata y lo hallado queda en hierro, azul. Entra un tercer mineral.
2. **Para escribir el recorrido del sol.** El disco del sol sí tiene luz suficiente. Dos o tres semanas alrededor de un solsticio, en una lata o en una cámara fija, podrían dejar la línea del sol en azul sin nada de plata.

**Dentro de la cámara, la alternativa más útil es otro material de plata.** El papel positivo directo da una imagen única, sin negativo. La película radiográfica acorta la toma y es barata. La emulsión líquida permite recibir la imagen sobre tela, vidrio, metal o piedra.

## La cuenta

A f/183, con [`calcular.py`](../ensayos/07_soportes/calcular.py). No incluye la falla de reciprocidad, que alarga las tomas de más de unos segundos.

| Soporte en la cámara | Índice usado | A pleno sol | Fachada clara en sombra | ¿Entra en la P6? |
|---|---|---|---|---|
| Papel RC multigrado (el de base) | 3 a 6 | 17 a 34 s | 1 a 2 min | Sí |
| Positivo directo Harman | 1 a 3 | 34 s a 2 min | 2 a 7 min | Sí. Una hoja de 4 × 5″ rinde 2 |
| Película radiográfica sensible al verde | 5 a 100 | 1 a 21 s | 4 s a 1,5 min | Sí, con la espuma más gruesa. Conviene medir cada caja: los índices que se leen son muy dispares |
| Emulsión líquida sobre papel o tela | 1 a 2 | 1 a 2 min | 3 a 7 min | Sí, si el soporte mide menos de 2 mm |
| Cianotipia | 0,0002 a 0,001 | 28 h a 6 días sin noche | 5 a 24 días sin noche | Entra, pero no registra una fachada |

Para la cianotipia hay una segunda cuenta, más pesimista. Una copia por contacto recibe el sol de lleno. El estenopo entrega a la hoja 1/269.000 de eso, así que juntar la misma dosis pediría 12 años de días de sol. Las dos cuentas no coinciden porque una busca un rastro apenas visible y la otra una copia con todos sus tonos. Llevan a la misma decisión.

El sol es otra cosa. Su imagen mide medio milímetro y tiene un tercio de la luz directa. Se mueve, así que cada punto recibe unos 36 segundos por día. Cerca de un solsticio la huella se repite unos 24 días casi sobre la misma línea y junta unos 9 minutos: el orden de una copia clásica por contacto.

## Los candidatos, uno por uno

### Cianotipia

- **Qué es.** Sales de hierro que el ultravioleta vuelve azul de Prusia. Se revela con agua, sin cuarto oscuro. Es sensible entre unos 300 y 400 nm ([Wikipedia](https://en.wikipedia.org/wiki/Cyanotype)). El estenopo ayuda en algo: no tiene vidrio que filtre el ultravioleta.
- **En cámara.** En [Photrio](https://www.photrio.com/forum/threads/pinhole-cyanotypes.31176) se cuentan tomas de 2 a 9 horas apenas visibles, y las [estimaciones de sensibilidad](https://www.photrio.com/forum/threads/iso-of-cyanotype-paper.180037) van de 0,0002 a 0,001. Make publicó una [cámara de cartón para cianotipia](https://makezine.com/projects/cardboard-cyanotype-camera).
- **Por contacto.** Según una [encuesta entre practicantes](https://www.alternativephotography.com/the-big-cyanotype-exposure-survey-results/), un negativo de papel pide de 1 a 5 minutos al mediodía de verano y de 10 a 30 por la tarde. En La Paz, a 3.600 m, el ultravioleta es más fuerte: empezar por la mitad.
- **Un detalle por probar.** El papel RC lleva una capa blanca que podría frenar el ultravioleta. No encontré una fuente que lo mida. Si el negativo RC no copia, hay tres salidas: escanear e imprimir en transparencia, encerar un negativo de papel baritado, o tomar en película radiográfica.
- **Fórmula de Ware.** El [nuevo cianotipo](https://mikeware.co.uk/mikeware/technical.html) es de 4 a 8 veces más rápido. Es la mejor candidata para el sol.
- **Virado con taninos.** El azul se vuelve pardo o negro con carbonato y luego té, ácido tánico o tanino de vino ([procedimiento](https://handprinted.co.uk/blogs/blog/toning-cyanotypes)). La **tara** boliviana es rica en taninos (Ibieta y Peñarrieta, *Revista Boliviana de Química* 38(1), 2021). No encontré a nadie que la haya usado para virar cianotipias, así que sería una prueba propia. **No mezclar cianotipia con ácidos fuertes ni con lavandina.** El ácido puede liberar un gas venenoso.

### Positivo directo

Papel que da un positivo en la cámara: la hoja que estuvo adentro es la obra. Cambia el proyecto de una manera interesante, porque **no hay copia**: raspar es raspar el original. Pide una exposición previa muy débil para bajar el contraste, y luz de seguridad roja. Harman lo vendió con su [kit estenopeico](https://www.freestylephoto.com/pdf/product_pdfs/harman/HarmanPinholeInstructions.pdf). Se consigue por temporadas.

### Película radiográfica

Es plata sobre plástico transparente, pensada para verse a contraluz. Se corta con luz roja y se raya con facilidad mientras está mojada: suele llevar emulsión en las dos caras. Al ser transparente es el mejor negativo para copiar en cianotipia. Quienes la usan en cámara publican índices de 5 a 100 ([Photrio](https://www.photrio.com/forum/threads/x-ray-film-and-photography.29196), [ensayos de D. W. Thomas](https://pbase.com/dw_thomas/xray_film_tests)). En La Paz habría que preguntar en proveedores de insumos médicos.

### Emulsión líquida

Gelatina con plata que se pinta con pincel y luz roja sobre casi cualquier cosa: papel de algodón, tela, vidrio, chapa. Según quienes la usan rinde un índice cercano a 1 ([Liquid Light](https://www.bhphotovideo.com/c/product/45029-REG/Rockland_LLE16_Liquid_Light_Photo_Emulsion.html), [Black Magic](https://www.freestylephoto.com/66152-Rollei-Black-Magic-Variable-Contrast-Liquid-Photo-Emulsion-300-ml)). Es la que más abre el proyecto como objeto: la placa podría ser una lámina de aluminio de lata, o un papel hecho a mano, y no una hoja de fábrica.

### Lo que dejaría para otra versión

- **Papel sin revelar** (solarigrafía). Ya está en el [ensayo 1](../ensayos/01_latas_solarigraficas/guia.md).
- **Calotipo y papel salado.** Papel de escribir con plata, hecho en casa. El calotipo histórico entra en tiempos de cámara, de segundos a decenas de minutos, pero usa nitrato de plata, que mancha y quema. Pide taller y ventilación.
- **Antotipia** con ayrampo, achiote o cochinilla. Es más lenta que la cianotipia. Solo por contacto.

## Qué haría yo

| Orden | Qué | Por qué |
|---|---|---|
| 1 | Papel RC en la cámara | Es el control. Sin él no se sabe si falla la cámara o el soporte |
| 2 | Cianotipia por contacto del primer negativo bueno, como capa de abajo | Es la respuesta a la pregunta, cuesta poco y se revela con agua. La placa pasa a tener plata, hierro y litio |
| 3 | Positivo directo, si se consigue | Decide si Jayri trabaja con copia o con original único |
| 4 | Cianotipia de Ware en una lata, del 9 de junio al 3 de julio de 2027 | Es el experimento más propio: el sol escrito en hierro |

El [ensayo 7](../ensayos/07_soportes/README.md) tiene el procedimiento de cada uno.

**Una advertencia de sentido.** El azul de la cianotipia es muy reconocible y puede volverse adorno. Aquí tiene un motivo: es la copia que la arquitectura y la ingeniería usaron durante un siglo para sus planos. Una fachada en cianotipia, con una propuesta de máquina encima, es un plano. Conviene que el proyecto lo diga así.

## Lo que no pude comprobar

- Las páginas de Photrio, Alternative Photography, Mike Ware, Handprinted, PBase y Make no se dejaron abrir desde este entorno. Lo que se cita viene del resumen del buscador. Hay que leerlas antes de comprar.
- No encontré proveedores ni precios en La Paz para positivo directo, emulsión líquida o película radiográfica.
- Los índices de emulsión líquida y de radiográfica son de usuarios, no de fabricantes.
- No se probó nada en un ejemplar.
