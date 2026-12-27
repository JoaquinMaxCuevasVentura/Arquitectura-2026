# Ensayo 1: latas solarigráficas en La Paz

Es el primer ensayo de la ruta 2, el mojón solar. Es el más barato de todos y el que más tarda en dar resultado, así que conviene empezarlo cuanto antes. Los cálculos salen de [`geometria_lata.py`](geometria_lata.py): las alturas del sol se calcularon con la biblioteca `ephem` para La Paz, a 16,5° S y 3.640 m.

## Antes de empezar: el sol de La Paz no es el de las guías

Casi todas las guías de solarigrafía se escriben para Europa, donde el sol del mediodía está bajo y siempre hacia el mismo lado. En La Paz el sol del verano pasa casi por encima de la cabeza: el 21 de diciembre llega a **83° hacia el sur**. En marzo llega a 74° hacia el norte y en junio a 50° hacia el norte.

![Recorrido del sol en La Paz y campo de cada lata](sol_la_paz_y_campo_de_lata.png)

El gráfico muestra tres curvas, una por fecha: el recorrido del sol sobre el horizonte. El contorno gris es lo que alcanza a ver la lata: solo la parte de cada curva que cae dentro del contorno queda grabada en el papel.

Porcentaje del recorrido diario del sol que queda grabado:

| Lata | Mirando al | 21 dic | 20 mar | 21 jun |
|---|---|---|---|---|
| A. Lata 10 × 12 cm, agujero al medio | norte | **0%** | 17% | 59% |
| A | sur | 70% | 0% | 0% |
| B. Lata 10 × 12 cm, agujero arriba (*shift*) | sur | 79% | 0% | 0% |
| B | este | 28% | 30% | 44% |
| C. Tubo PVC 110 mm × 25 cm, agujero arriba (*shift*) | norte | **0%** | 39% | **100%** |
| C | sur | **87%** | 0% | 0% |

La tabla deja tres conclusiones:

1. **Entre noviembre y febrero, una lata que mira al norte no graba nada**, porque en esos meses el sol recorre la mitad sur del cielo. Para una exposición que empiece ahora hay que mirar al **sur**. Si lo que se busca es el amanecer o el atardecer sobre una fachada, hay que mirar al **este** o al **oeste**.
2. **El *shift* sirve para algo concreto.** Subir el agujero sin inclinar la lata deja ver un sol más alto y mantiene rectas las verticales de los edificios. Con el agujero al medio, la lata ve hasta 31° de altura en el centro de la imagen. Con el agujero arriba ve hasta 48°, y el tubo largo hasta 66°.
3. **El sol del mediodía de diciembre, a más de 80°, no lo graba ninguna de estas latas.** Habría que inclinarlas, y entonces se tuercen las verticales. Ese hueco en las curvas es una marca del trópico: queda en la imagen como un vacío.

## Fechas

| Exposición | Desde | Hasta | Mirando al |
|---|---|---|---|
| Prueba corta | Esta semana | Una semana después | sur |
| **Un *phaxsi*** (un ciclo lunar, de luna nueva a luna nueva) | 7-01-2027, 16:24 | 6-02-2027, 11:56 | sur |
| El siguiente | 6-02-2027, 11:56 | 8-03-2027, 05:29 | este u oeste: al mediodía el sol cruza de un lado al otro |
| Medio año | 7-01-2027 | 21-06-2027 | norte: graba a partir de marzo |

Las horas de luna nueva están en hora de Bolivia.

## Materiales

- **Latas:** latas de conserva limpias de unos 10 cm de diámetro y 12 cm de alto, con tapa que cierre bien. Para el mojón largo, un tubo de PVC sanitario de 110 mm cortado a 25 cm, con dos tapas.
- **Papel:** papel fotográfico blanco y negro RC, de cualquier marca. Sirve vencido.
- **Estenopo:** un trozo de lata de gaseosa (es más rígido y prolijo que el papel aluminio de cocina), una aguja fina y lija al agua de grano 600 a 1000.
- **Para armar y sellar:** pintura negra mate en aerosol, cinta aisladora negra y un taladro con broca de 5–6 mm.
- **Para instalar:** alambre o precintos y un sobre de sílica gel por lata.
- **Para transportar:** una bolsa negra opaca para el papel.
- **Escáner:** uno plano, para leer el papel al final.

## Medidas

| | A | B | C |
|---|---|---|---|
| Diámetro interior × alto | 10 × 12 cm | 10 × 12 cm | 10,4 × 25 cm |
| Altura del agujero (desde el fondo) | 6 cm | 11 cm | 23 cm |
| Estenopo (óptimo de Mielenz) | 0,43 mm | 0,43 mm | 0,44 mm |
| Papel para un campo de ±75° | 26 × 12 cm | 26 × 12 cm | 27 × 25 cm |
| Papel para un campo de ±45° (más fácil) | 16 × 12 cm | 16 × 12 cm | 16 × 25 cm |

En solarigrafía el diámetro exacto del agujero importa menos que en una foto común: cualquier agujero entre 0,2 y 0,5 mm funciona. Para medirlo, escanea la plaquita a 2.400 ppp con luz detrás. A esa resolución cada píxel mide 0,0106 mm, así que un agujero de 0,4 mm ocupa unos 38 píxeles.

## Pasos

1. **Preparar la lata.** Píntala por dentro de negro mate, porque los reflejos velan el papel. Perfora la pared con la broca de 5–6 mm a la altura que indica la tabla.
2. **Hacer el estenopo.**
   1. Corta un cuadrado de 2 × 2 cm de lata de gaseosa y lija el centro hasta adelgazarlo.
   2. Marca un hoyuelo girando la aguja, sin atravesar. Lija el otro lado hasta que asome la punta y abre el agujero con la aguja.
   3. Quita las rebabas y mide el agujero.
   4. Pégalo por dentro, centrado sobre el agujero grande, con cinta negra.
3. **Poner el obturador.** Es un trozo de cinta aisladora negra pegado por fuera sobre el agujero. Dobla una punta para poder despegarla.
4. **Cargar el papel a oscuras.** Hazlo en un baño sin ventanas; una luz roja tenue no vela el papel blanco y negro.
   1. Pega el papel contra la pared opuesta al agujero, con la cara brillante (la emulsión) hacia el agujero, y sujétalo con cinta en los bordes.
   2. Agrega la sílica gel, cierra la tapa y sella la unión con cinta negra.
   3. Marca por fuera hacia dónde mira el agujero y la fecha.
5. **Instalar la lata.**
   1. Oriéntala con la brújula del celular; un error de 10° no cambia el resultado.
   2. Ponla **vertical**, con un nivel, para que las verticales salgan rectas.
   3. Átala con alambre a un poste, una reja o un muro. No puede moverse durante semanas.
   4. Diciembre a marzo es época de lluvias, así que agrega un alero de plástico sobre la tapa.
   5. Pégale una etiqueta que diga "Experimento fotográfico, por favor no tocar" con la fecha de retiro. Si el lugar no es tuyo, pide permiso.
6. **Destapar.** Despega el obturador y anota la fecha y la hora.
7. **Retirar.** Vuelve a tapar el obturador y lleva la lata cerrada. Ábrela a oscuras y guarda el papel en la bolsa negra.
8. **Escanear una sola vez.**
   1. Escanea con poca luz, en color, a 600 ppp y sin correcciones automáticas.
   2. En la computadora, invierte los colores, porque el papel es un negativo. Si la imagen sale al revés, gírala 180°; si sale espejada, voltéala.
   3. **El papel no se revela ni se fija, así que sigue siendo sensible:** cada escaneo lo vela un poco más. Fijarlo con fijador lo estabiliza, pero borra buena parte de la imagen y de los colores. Si lo haces, que sea después de escanear.

## Después del escaneo: el papel que se apaga

El papel sin fijar sigue cambiando con la luz. En vez de esconder ese deterioro, se registra (ver [`../../concepto/marco.md`](../../concepto/marco.md), decisión 2).

- **Serie de deterioro.** Se escanea el mismo papel los días 0, 7, 30 y 90, siempre con el mismo escáner, los mismos ajustes y sin correcciones automáticas. Entre escaneo y escaneo, el papel se guarda en un sobre en la oscuridad, con luz de cuarto común solo al sacarlo. Los cuatro escaneos se pueden armar como tira con la herramienta [Paper Print](../04_paper_print/README.md) o mirar en parpadeo con el [visor](../05_parpadeo/visor.html).
- **Variante enterrada (Reeves).** De una lata expuesta un *phaxsi*, el papel se escanea una vez y después se entierra durante otro ciclo lunar en un frasco de vidrio perforado, con tierra del mismo lugar donde estuvo la lata. Luego se saca, se seca a la sombra y se escanea otra vez. Que sea una sola hoja y que se recupere: la plata y la gelatina no deben quedar en el suelo.

## Tanda sugerida

| # | Lata | Mira al | Exposición | Qué se prueba |
|---|---|---|---|---|
| 1 | A | sur | Una semana, desde ya | Sellado, lluvia y cuánto quema el sol de altura en pocos días |
| 2 | A | sur | Un *phaxsi*: del 7 ene al 6 feb | La exposición de un ciclo lunar, sin *shift* |
| 3 | B | sur | Un *phaxsi*: del 7 ene al 6 feb | El mismo lugar con *shift*; se compara con la 2 |
| 4 | C | norte | Del 7 ene al 21 jun | El mojón largo: los arcos van apareciendo desde marzo |

## Registro

Copia esta tabla y llénala lata por lata. Sin estos datos, las imágenes no se pueden comparar.

| # | Lugar | Coordenadas | Mira al | Altura del agujero | Estenopo medido | Inicio (fecha y hora) | Fin | Observaciones |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
