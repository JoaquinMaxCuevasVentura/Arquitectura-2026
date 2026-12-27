# Jayri de litio · L1 (archivado)

> **Archivado el 30-11-2026.** L1 recreaba una cámara digital, y la versión de litio pasó a ser la [cámara de dos capas](../README.md). Se conserva como ruta de hardware para el [ensayo 2](../../../../ensayos/02_sin_lente_en_computadora/README.md): sensor sin lente, máscara a 1–2 mm y calibración con la luna. Las rutas de abajo son relativas a esta carpeta.

Es la versión digital de Jayri. **No usa estenopo ni lente**: delante de un sensor Raspberry Pi HQ va una placa de máscara (aluminio perforado a mano, cinta adhesiva o una placa zonal impresa) a 1–2 mm del vidrio. La foto cruda parece ruido, y la imagen sale después, en la computadora, con la PSF de esa misma placa (ver el [ensayo 2](../../../../ensayos/02_sin_lente_en_computadora/README.md)).

![Jayri L1 de frente: aletas, placa clara con el cartucho moleteado y la tapa sobre la mesa](L1.jpg)

![Jayri L1 desde atrás: respaldo estriado, paso del USB-C y pomos hexagonales](L1-atras.jpg)

![Jayri L1 sin caja ni respaldo: Pi Zero 2 W con su almohadilla térmica, celda 18650, módulo de carga y pulsador](L1-interior.jpg)

[STEP y STL](fabricacion_L1.zip) · [Generador](cad_digital.py) · [Verificación](verificar_digital.py) · [Captura en la Pi](software/jayri_captura.py) · [Reconstrucción](software/reconstruir_toma.py)

## Por qué es un cuerpo aparte

El [marco](../../../../concepto/marco.md) pedía un solo cuerpo con dos respaldos, uno de papel y otro con sensor. **No funciona.** Sin lente, la máscara tiene que estar a 1–2 mm del sensor, y detrás de la caja oscura de la versión de papel el sensor solo vería la luz del estenopo. Por eso L1 es un cuerpo hermano, no un respaldo:

- comparte el lenguaje de la línea A de las [alternativas](../../alternativas/README.md): soporte doblado, placa clara, respaldo estriado y pomos hexagonales;
- y toma de la referencia 2 lo que en la versión de papel era solo forma: **las aletas disipan la Pi** y **la tapa concéntrica cubre la montura**.

## Piezas impresas

| | Pieza | Color | Qué hace |
|---|---|---|---|
| A | Caja | Negro | 120 × 64 × 40. Aletas en la zona izquierda: la Pi va pegada por dentro con una almohadilla térmica. Postes de la Pi, ranura de la microSD al costado, pasos del disparador, del LED y del interruptor |
| B | Frente | Claro | Placa redondeada con la montura: resalto Ø48 y rosca M36 × 2. Por detrás, cuatro postes M2,5 para la HQ |
| F | Cartucho de máscara | Negro | Tubo roscado con una bocina corta (de Ø40 a Ø12) y la ventana de 9 × 8 en el fondo. La placa de máscara (12 × 12) va pegada en el dorso. Su reborde moleteado hace de tope: **atornillado a tope, la máscara queda a 1,0 mm del vidrio**, y cada vuelta hacia afuera suma 2 mm |
| T | Tapa | Negro | Tapa concéntrica moleteada sobre el reborde del cartucho |
| E | Respaldo | Negro | Estriado, con lengüeta abajo, paso del USB-C y dos pomos hexagonales Q |
| K | Soporte | Gris | El mismo soporte doblado de la versión de papel, a 3 mm de la caja. Lleva la tuerca del trípode bajo el eje del sensor |
| P | Disparador | Negro | Pomo moleteado arriba que aprieta un pulsador |
| Q | Pomos (×2) | Negro | Hexagonales, sobre M3 × 10 |

## Componentes y cotas que hay que medir

Las cotas son nominales de catálogo o supuestos del diseño. **Hay que medirlas en las piezas compradas antes de imprimir.** Los volúmenes de control están en `cad_digital.py`, en la función `componentes()`.

| Componente | Cota en el CAD | Estado |
|---|---|---|
| Cámara Raspberry Pi HQ (IMX477, 4056 × 3040, píxel de 1,55 µm) | Placa de 38 × 38 × 1,6, agujeros M2,5 en un cuadrado de 30 × 30, sensor centrado. Vidrio a 1,6 mm de la cara del PCB | **A medir**: la altura del vidrio decide la distancia real de la máscara |
| Montura original de la HQ | Se retira, como hace LenslessPiCam, que pone su propia montura con topes para no rayar el sensor | **Confirmar** cómo está fijada y qué pasa con el filtro infrarrojo antes de desarmarla |
| Raspberry Pi Zero 2 W | Placa de 65 × 30, agujeros M2,5 en 58 × 23; procesador hacia las aletas | Catálogo; **medir** la altura de los conectores |
| Celda 18650 con protección | Ø18,6 × 69, acostada detrás de la Pi | Catálogo |
| Cargador y elevador a 5 V (TP4056 y elevador, o una placa "UPS" para la Zero) | Volumen de 25 × 20 × 7 con el USB-C hacia atrás | **A elegir y medir** |
| Pulsador, LED de 3 mm, interruptor deslizante, almohadilla térmica de 2–3 mm, cable de cámara para la Zero (22 a 15 pines) | Volúmenes y pasos en A | A comprar |
| Rosca M36 × 2 | Modelada como un agujero liso con 0,2 de juego | **Pendiente**: generar la hélice antes de imprimir (por ejemplo con el módulo de roscas de `cq_warehouse`) o reemplazarla por una bayoneta |

## Verificación

`python verificar_digital.py` (CadQuery 2.7) comprueba:

- **Encajes:** no hay interferencias entre las 9 piezas y los 7 componentes, con la máscara a 1, 2 y 4 mm del vidrio y con la tapa puesta.
- **Distancia de la máscara:** 1,0 mm con el cartucho a tope (el reborde apoya en la montura) y 2,0 mm con media vuelta afuera.
- **Campo:** un cono de ±35° desde el centro de la máscara sale sin tocar el cartucho ni el frente.
- **Calor:** la almohadilla térmica de 2,3 mm toca a la vez el procesador y la cara interior de las aletas.
- **Accesos:** la microSD entra por el costado y el USB-C pasa por el respaldo. El disparador baja 0,5 mm hasta el pulsador.

## Uso

1. **Montar una placa.** Pegar la placa de máscara en el dorso del cartucho y anotar su número.
2. **Elegir la distancia.** Atornillar el cartucho a tope y, para 2 mm, darle media vuelta hacia afuera.
3. **Calibrar con la luna llena.** Con la luna sola en el cuadro, un **toque largo** en el pomo prepara la PSF y el siguiente toque la toma. La próxima luna llena es el 24-12-2026 a las 01:28 UTC (la noche del 23 al 24 en Bolivia).
4. **Fotografiar.** Cada **toque corto** es una escena. El LED parpadea una vez por escena y tres por PSF.
5. **Reconstruir en la computadora** con la PSF de la misma placa.

En la Pi:

```bash
python3 software/jayri_captura.py --placa 03 --distancia 2.0
```

En la computadora:

```bash
python software/reconstruir_toma.py ESCENA.json PSF.json --salida reconstrucciones/
```

Cada toma deja tres archivos: el DNG, un JPG y un JSON. El JSON guarda la placa, la distancia, la fecha y la luna: iluminación, edad y fase, con *jayri* (luna nueva) y *urt'a* (luna llena) cuando corresponden. **`reconstruir_toma.py` se niega a reconstruir** si la PSF es de otra placa o de otra distancia, o si falta el registro de luna, que es la regla del proyecto. El flujo se probó aquí sin la Pi, con `--simular`: reconstruye con la PSF de la misma placa y rechaza la de otra ("placas distintas (03 y 07)").

## Compras y cuenta geológica

| Componente | Precio local |
|---|---|
| Raspberry Pi Zero 2 W | **Bs 400**, código 03848 en el catálogo de AWERS ([Raspberry y accesorios](https://descargas.sawers.com.bo/Raspberry_Y_Accesorios.pdf), según la lista de Codex) |
| Cámara HQ, celda 18650, cargador, cable de cámara, pulsador, LED, interruptor y almohadilla | **Pendiente**. Para la HQ, consultar Patzitec, en El Alto. Para la celda, mejor una **recuperada de una batería de laptop**, probada con un probador de capacidad y cargada con protección (ver el [marco](../../../../concepto/marco.md), decisión 9) |
| Piezas impresas | PETG negro, claro y gris, como la versión de papel ([compras](../../prototipo/compras.md)) |

Cuenta geológica de la versión de litio:

- **Silicio** del sensor y del procesador.
- **Cobre, estaño y oro** de las placas. Bolivia produce estaño, pero eso no dice nada del estaño de una placa armada en otro país.
- **Litio**, junto con **cobalto, níquel o manganeso y grafito**, en la celda. Casi seguro **no viene de Uyuni**, que hoy produce muy poco.
- **Petróleo** en el PETG y el terciopelo.

## Pendiente

- Medir la HQ real: altura del vidrio, fijación de la montura y filtro infrarrojo.
- Generar la rosca y ensayar la luz parásita por el filete con una toma oscura.
- Elegir y medir el módulo de carga.
- Medir el calor y la autonomía con la Pi trabajando.
- Hacer una tanda de placas para el taller "una placa por persona" del marco y calibrarlas todas la misma luna llena.
