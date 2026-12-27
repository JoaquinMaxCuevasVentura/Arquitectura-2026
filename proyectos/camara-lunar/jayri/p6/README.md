# Jayri P6.1

Una cámara estenopeica de papel, sin lente, sin visor y sin electrónica. Entrega un negativo de 60 × 80 mm.

![De frente, con la tapa quitada](img/P6-frente.jpg)

| | |
|---|---|
| Estenopo | Ø0,30 mm a 55 mm: f/183 |
| Campo | 57° de ancho. De alto, 36° sobre el horizonte y 36° bajo él |
| *Shift* | De 0 a 10 mm. Arriba del todo, ve hasta 42° sobre el horizonte |
| Hoja | 63 × 84 mm. Una hoja de 5 × 7″ rinde 4 |
| Toma típica | Alrededor de 1 min con sol velado, en papel RC |
| Medidas | 110 × 122 × 84 mm, con la tapa puesta |
| Peso | Menos de 500 g de PETG, más los herrajes |

[STL y STEP](fabricacion_P6.zip) · [Materiales y cuenta geológica](compras.md) · [Láminas de taller](../../documentos/laminas-P6.1.pdf) · [Manual](../../documentos/manual.pdf)

> Nada de esto se imprimió todavía. Todo lo que dice esta página sale del modelo.

## Cómo está hecha

- **El frente** es una placa hueso con cuatro tornillos Allen. En el medio sobresale la bocina negra, un cono abierto que deja pasar el campo completo. Junto a ella hay una regla grabada de 0 a 10 mm.
- **El pomo** sube y baja la bocina con un tornillo M4. Una vuelta son 0,7 mm. El cielo entra en el cuadro sin inclinar la cámara, así que las verticales quedan verticales.
- **El núcleo** negro lleva el papel al fondo, en un marco con tres muescas. Las muescas dejan su marca en el borde de cada negativo: dicen de qué cámara salió y qué lado es arriba.
- **La puerta** se abre hacia abajo. La cierra un pestillo al ras, que se corre con el pulgar.
- **La pieza gris** es el pie, el brazo y el lugar de donde se cuelga. Lleva la tuerca del trípode bajo el estenopo.
- **Las rayas de arriba y del costado** hacen de visor. Se mira a lo largo de cada una: marcan los bordes del cuadro. La raya continua es para el *shift* en 0 y la raya a trazos para 10.

| Por atrás, abierta | El pestillo y las rayas del costado | Desde arriba |
|---|---|---|
| ![Puerta abierta con la hoja puesta](img/P6-atras.jpg) | ![Puerta cerrada y rayas de encuadre](img/P6-costado.jpg) | ![Vista superior con las rayas, el nivel y el pomo](img/P6-arriba.jpg) |

## Imprimir

Todas las piezas salen del zip ya apoyadas en la cama y en su lado correcto. No hay que espejar nada.

| Pieza | Color | Notas |
|---|---|---|
| Núcleo | Negro | 4 paredes. Sin soportes |
| Frente | Hueso o blanco | La cara buena va contra la cama |
| Carro, bocina, tapa | Negro | Capas de 0,12 a 0,16 mm en la bocina |
| Puerta, presor, tope | Negro | |
| Pestillo | Gris o negro | Imprimir tres y quedarse con el que mejor corra |
| Soporte | Gris | Pide apoyos solo bajo el brazo |
| Pomo | Gris o negro | Se puede reemplazar por uno de aluminio de Ø16 para eje de 4 mm |

**Antes del cuerpo entero, una probeta.** Imprimir el pestillo, el tope y la puerta. Si el pestillo corre y no se sale, los juegos sirven para el resto. Mirar también una pared de 2,5 mm a contraluz: no puede pasar luz.

## Armar

1. **Insertos.** Seis M3 en caliente: cuatro al frente del núcleo y dos abajo.
2. **Juntas.** Terciopelo adhesivo en los dos canales: el anillo del frente y el del fondo. Sin ellos **entra luz**. Las plantillas están a escala 1:1 en las [láminas](../../documentos/laminas-P6.1.pdf).
3. **Estenopo.** Pegar la lámina en su asiento, por detrás del carro, y encima el aro de cartulina negra. Después encastrar la bocina por delante y pegarla.
4. **Husillo.** Meter el carro con su tuerca. Pasar la varilla desde arriba. Poner la contratuerca por la ventana del costado, con una gota de fijador. Arriba van la arandela y el pomo pegado.
5. **Frente.** Cuatro Allen M3 × 8. El carro tiene que correr de tope a tope.
6. **Puerta.** Meter el pestillo por la boca y pegar el tope. Pegar el presor en la cara de adentro y 3 mm de espuma blanda sobre él. Montar en la bisagra con el pasador.
7. **Soporte.** Meter la tuerca del trípode y fijar con dos M3 × 10.

## Probar antes de la primera foto

- **Luz.** Cargar una hoja, dejar la tapa puesta y poner la cámara diez minutos al sol por cada lado. Revelar. Tiene que salir blanca.
- **Distancia.** Medir con calibre desde la lámina hasta el marco: 55 mm.
- **Estenopo.** Escanearlo a 2.400 ppp con luz detrás. Un agujero de 0,30 mm ocupa 28 píxeles.
- **Rayas.** Tomar una fachada con marcas en los bordes de lo que muestran las rayas y comparar.

## Qué comprueba el modelo

`python verificar_p6.py` tarda menos de un minuto (CadQuery 2.7):

- **Luz.** No hay camino de aire desde afuera hasta el papel, ni por el frente ni por la puerta. Si se quitan las juntas, la prueba encuentra el camino: por eso son obligatorias.
- **Óptica.** 63 rayos entran desde la escena y llegan al papel, incluidas las cuatro esquinas, con el *shift* en 0 y en 10.
- **Piezas.** Cada una es un solo sólido y ninguna se encima con otra en tres posiciones de uso.
- **Puerta y pestillo.** La puerta abre 90° sin tocar nada. Con el pestillo cerrado no llega a girar 1°.
- **Encuadre.** La regla y las rayas coinciden con la geometría.

**Lo que el modelo no puede decir:** si el terciopelo sella, si el PETG del pestillo aguanta, cuánto se afloja la bisagra con el uso, y si la cámara se siente bien en la mano.

## Rehacer

```bash
python p6.py carpeta_de_trabajo
```

```bash
blender --background --python render.py -- carpeta_de_trabajo img
```
