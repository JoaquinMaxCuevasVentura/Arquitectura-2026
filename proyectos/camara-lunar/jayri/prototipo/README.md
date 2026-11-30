# Jayri P4 · prototipo de taller

Jayri es una cámara de papel con *shift*: el estenopo sube 10 mm para encuadrar una fachada sin inclinar la cámara. La revisión P4 conserva la forma del P3, que viene de las cuatro referencias, y devuelve la plancha: un óvalo que gira sobre un poste fijo en el frente y tiene un lugar propio donde descansar. La lectura de cada referencia está en [`../referencias.md`](../referencias.md) y el historial de P1 a P3 en [`../../revision_codex.md`](../../revision_codex.md).

![Jayri P4 con la bocina elevada y la plancha abierta, estacionada abajo a la derecha](P4.jpg)

![Jayri P4 desde atrás: respaldo estriado, pomos hexagonales y soporte doblado](P4-atras.jpg)

![P3 con tapa, P4 con la plancha cerrada y abierta](comparacion_P3_P4.jpg)

[Planos, seis láminas A4](planos-P4.pdf) · [STEP, STL y DXF de juntas](fabricacion.zip) · [Maqueta Blender](P4.blend) · [Compras y cuenta geológica](compras.md) · [Manifiesto de la revisión](revision.json)

## Piezas

| | Pieza | Color en PETG | Qué hace |
|---|---|---|---|
| A | Núcleo | Negro mate | Cámara oscura, marco del papel con muescas de borde, insertos, nivel y líneas de mira |
| B | Frente | Claro | Placa redondeada (R6) con cuatro Allen M3 × 8 a ras. Guía de la corredera. Lleva el poste de la plancha y el dibujo grabado de su lugar |
| C | Corredera y bocina | Negro mate | Lleva el estenopo en el dorso y el cráter-bocina de Ø33 que sobresale |
| D | Plancha | Negro mate | Óvalo de 37 × 47 que gira 90° sobre el poste de B. Cerrada, tapa la bocina en las dos alturas; abierta, descansa abajo a la derecha, fuera del haz. Lleva terciopelo en el dorso |
| E | Respaldo | Negro | Lengüeta abajo, dos pomos arriba y estrías para encontrarlo a oscuras |
| K | Soporte | Gris | Placa doblada bajo y al costado del núcleo, con 3 mm de ranura de sombra. Lleva la tuerca del trípode |
| P | Pomo del pasador | Negro | Moleteado, Ø9 × 6, pegado a la cabeza del pasador Ø2 |
| Q | Pomos del respaldo (×2) | Negro | Hexagonales, de 11 mm entre caras, pegados sobre tornillos M3 × 10 |
| F | Portamáscaras | Negro | Placa de banco para la ruta sin lente (todavía no se monta en el cuerpo) |

La envolvente es de unos 111 × 114 × 77 mm, sin pomos. La fijación del trípode es imperial (1/4-20 UNC). El STEP contiene A–E, K, el estenopo G, el papel H y los pomos colocados. Los STL de cada pieza vienen en mm.

## Montaje

1. **Probeta primero.** Imprimir un tramo de la guía de B con un trozo de C, un inserto y la lengüeta de E con su ranura. Medir en frío con el PETG del mismo lote y probar el piloto Ø4,4 con el inserto realmente comprado. La guía prevé 0,25 mm por lado. Mirar una pared a contraluz.
2. **Estenopo.** Agujerear una lámina de aluminio de 10 × 10 mm (de lata de gaseosa) y desbarbarla. Medir el agujero en dos direcciones con un escáner a 2.400 ppp y luz detrás: el objetivo es Ø0,33 ±0,02. Pegarlo por los bordes en el dorso de C.
3. **Núcleo y soporte.**
   1. Insertar nueve roscas M3 en A (cuatro delante, dos detrás arriba y tres abajo) y una más en el poste de B.
   2. Meter la tuerca 1/4-20 en K por su canal lateral.
   3. Atornillar K bajo A con tres Allen M3 × 10 desde abajo.
   4. Pegar el nivel de burbuja Ø12 en su alojamiento superior.
4. **Frente.**
   1. Cortar las juntas con los DXF a escala 1:1.
   2. Meter C en B desde atrás y atornillar B a A con cuatro Allen M3 × 8, que quedan a ras.
   3. Pegar el pomo P en el pasador Ø2 (4,7 mm útiles bajo la cabeza) y atar el pasador al soporte.
5. **Respaldo.**
   1. Pegar los pomos Q sobre dos tornillos M3 × 10.
   2. Cortar el presor de espuma a 59 × 79 mm. Para papel de 0,24 mm, el presor tiene que llenar aproximadamente 1,01 mm una vez comprimido.
   3. Hay que ajustar dos espumas: la junta frontal tiene un fondo de 0,85 mm respecto de la cara de la corredera, y la trasera admite 0,70 mm comprimida.
6. **Plancha.**
   1. Pegar un terciopelo negro autoadhesivo de 1 mm, recortado al óvalo, en el dorso de la plancha.
   2. Montar la plancha en el poste con un M3 × 8 y una arandela ondulada, de modo que el perno de tope entre en la ranura del cubo.
   3. Comprobar que gira con un roce firme y queda donde se la deja. Si se mueve sola, usar un terciopelo más grueso o ajustar el tornillo.

## Uso

1. **Cargar.** A oscuras, poner una hoja de 64 × 84 mm con la emulsión contra el marco de 60 × 80. Enganchar la lengüeta de E en la ranura de K, cerrar E y apretar los pomos Q a mano.
2. **Nivelar y encuadrar.** Montar sobre trípode, centrar la burbuja y encuadrar con las líneas de mira: las de arriba marcan el campo horizontal, y las de la izquierda, el vertical en cada altura.
3. **Elegir la altura**, con la plancha cerrada: sacar el pasador, empujar C y volver a meter el pasador. La plancha tapa la bocina en las dos alturas.
4. **Exponer.** Girar la plancha con la pestaña hasta su lugar grabado, contar y volver a cerrarla. Con Ø0,33 a 55 mm se trabaja a f/167. Si una lectura da 1/125 s a f/8 e ISO 100, con papel de EI 6 salen unos 58 s antes de corregir la reciprocidad. Probar con 29, 58 y 116 s.
5. **Orientar el negativo.** En el positivo bien orientado, las muescas de borde dejan dos marcas arriba y una a la derecha.

## Apilamientos

| Cierre dimensional | Nominal | Qué medir en la probeta |
|---|---|---|
| Ancho del alojamiento menos ancho de C | 44,50 − 44,00 = 0,50 de juego total | Con ±0,10 por dimensión quedan entre 0,30 y 0,70. Medir en tres alturas antes de lijar |
| Profundidad útil menos espesor de C | 3,30 − 3,00 = 0,30 axial | Con ±0,06 por dimensión quedan entre 0,18 y 0,42, antes de la lámina y la cinta |
| Apoyo del papel menos plano de la lámina | 55,00 | Objetivo montado ±0,35. Medir en las dos alturas y en las cuatro esquinas |
| Plancha menos boca de la bocina | 0,8 en las dos alturas | El terciopelo de 1 mm llena el juego. Registrar la fuerza de giro y la luz rasante |

## Ensayos de aceptación

| Ensayo | Procedimiento y criterio |
|---|---|
| Movimiento | Hacer 20 ciclos de altura y 20 de plancha sobre trípode. Verificar 10,0 ±0,2 mm entre asientos y que girar la plancha no mueva el encuadre |
| Luz parásita | En cada altura, **con la plancha cerrada**, exponer el frente, el soporte y la junta trasera a una lámpara durante 10 minutos. Revelar junto con una tira del mismo lote guardada a oscuras. Rechazar cualquier banda que se repita |
| Campo | Un negativo centrado y otro elevado de la misma fachada, con la misma luz y el mismo revelado. El borde superior pasa de +36,0° a +42,3°, y la esquina más lejana pierde 2,2 EV a +10. Ver el [ensayo 3](../../ensayos/03_fachada_con_shift/README.md) |
| Fijación | Apretar sobre la zapata real del trípode. Comprobar que el tornillo no haga fondo y que K no se fisure en los insertos |

## Banco sin lente y versión metálica

- **Banco F.** Montar una placa marcada en F sobre tres apoyos y dos espigas, a la distancia que permita la montura real del sensor HQ, y calibrarla con la luna llena. El procedimiento de análisis de RAW está en [`../../.agents/skills/jayri-psf-bench/SKILL.md`](../../.agents/skills/jayri-psf-bench/SKILL.md), y la simulación del error de la mano, en el [ensayo 2](../../ensayos/02_sin_lente_en_computadora/README.md).
- **Versión metálica.** El concepto de Codex ([`../diseno.md`](../diseno.md)) reemplaza el pasador por una excéntrica con un pomo: con 5 mm de excentricidad, media vuelta da `y = 5 × (1 − cos θ)`, es decir, 0, 5 y 10 mm. Ver [`leva.svg`](leva.svg). Para mecanizar B se necesitan dos amarres, y la bocina torneada tiene que ser concéntrica con la garganta y quedar negra por dentro.
