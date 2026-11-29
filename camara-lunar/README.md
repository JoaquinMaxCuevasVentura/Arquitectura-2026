# Cámara lunar (nombre provisional)

Proyecto de diseño de una cámara, sucesora de MUNA. Está en **etapa de exploración**: todavía no se eligió la ruta técnica, el formato ni el nombre definitivo. Esta carpeta es independiente del estudio de costos de renderizado que está en `reports/` y `research_notes/`.

> La carpeta se llama `camara-lunar` para no depender del nombre. Cuando lo elijas, se renombra con un solo `git mv` y no se rompe nada.

## Nombre

"MUNA 2.0" es solo un nombre de trabajo. Las propuestas, con su significado, sus fuentes y sus reparos, están en [`nombre/propuestas.md`](nombre/propuestas.md).

La recomendación es **Jayri**. En aymara es la luna nueva, el "tiempo de conjunción cuando no aparece la luna" según el *Vocabulario* de Bertonio (1612), donde aparece escrito *hayri*. Es una luna que está ahí pero no se ve, y que solo recibe la luz del sol. Esa es la condición de una cámara oscura, y también la de una imagen sin lente, que existe en el sensor pero no se ve hasta reconstruirla. Antes de fijar el nombre conviene confirmarlo con un hablante de aymara.

## Tres rutas posibles

El detalle, con las correcciones técnicas, está en [`investigacion/rutas.md`](investigacion/rutas.md).

1. **Tamiz de aluminio (sin lente).** Una máscara de aluminio perforada a mano frente a un sensor desnudo. La foto cruda parece ruido. Solo se recupera si se calibra la huella de luz (PSF) real de esa mano, no la del dibujo ideal.
2. **Mojón solar (solarigrafía con *shift*).** Una estenopeica mínima que se queda quieta semanas en un muro o una ladera, con descentramiento para enderezar o inclinar la mirada sobre un edificio o un cerro.
3. **Cámara oscura de mano o escáner-fuelle.** La proyección se calca a mano en vivo, o un escáner plano barre la imagen línea por línea, de modo que lo quieto sale nítido y lo que pasa se vuelve estela.

## Qué se verificó de la investigación inicial

La investigación inicial citaba sus fuentes con enlaces de redirección de Google (`vertexaisearch…`), que caducan. Por eso, el 28-11-2026 se revisó en GitHub cada repositorio citado. El resultado está en [`investigacion/referencias_verificadas.md`](investigacion/referencias_verificadas.md).

- **De 21 repositorios, 19 existen tal como se citan y 2 tenían el autor equivocado.** DiffuserCam es de `Waller-Lab`, no de `AdrienSF`, y Deep Camera Obscura es de `jdrego`, no de `ImagingLyceum-ASU`. PiCa135 y PiCaMi no están en GitHub, sino en Printables. El script NormalFZP no se encontró.
- **El simulador de Blender no sirve para esta cámara.** Simula bancos ópticos de láser, y su "estenopo" es un filtro de haz sin difracción. No calcula la imagen de una cámara estenopeica ni de una cámara oscura.
- **Super-67 y Argent-eye no son estenopeicas.** Son cuerpos impresos en 3D para lentes Mamiya Press. Solo sirven como referencia de respaldos y sellos de luz.
- **CompressorCam usa lente y filtro ND**, no estenopo.
- **De las dos calculadoras de exposición, solo `ehagan` corrige la falla de reciprocidad**, y lo hace para papel Ilford MGIV.

## Ensayos

| Ensayo | Estado | Hallazgo principal |
|---|---|---|
| [1. Latas solarigráficas](ensayos/01_latas_solarigraficas/guia.md) | Guía lista; falta armarlas | En La Paz, **una lata que mira al norte no graba nada entre noviembre y febrero**, porque el sol pasa por la mitad sur del cielo. Para empezar ahora hay que mirar al sur. Con el *shift*, la lata ve un sol más alto sin torcer las verticales |
| [2. Sin lente, en la computadora](ensayos/02_sin_lente_en_computadora/README.md) | Hecho | La reconstrucción funciona en una computadora común. Si se reconstruye con la PSF del dibujo, la imagen no desaparece: se descompone, porque la grilla de ventanas sobrevive pero el cielo se deshace. **La luna llena sirve para calibrar cada placa** |

## Decisiones pendientes

- [ ] Armar y exponer la tanda de latas del ensayo 1. La exposición de un *phaxsi* va de la luna nueva del 8 de diciembre a la del 7 de enero.
- [ ] Ruta técnica: 1, 2, 3a o 3b (o un cruce entre ellas).
- [ ] Soporte: película en rollo 120, papel fotográfico, sensor digital o escáner.
- [ ] Nombre definitivo, consultado con un hablante.
- [ ] Fabricación: corte láser en MDF o terciado de 3 mm, impresión 3D o carpintería a mano.
- [ ] Presupuesto y plazo. Recién con la ruta elegida tiene sentido armar la lista de piezas y los costos en La Paz.

## Estructura

```
camara-lunar/
├── README.md                          este archivo
├── nombre/
│   └── propuestas.md                  candidatos de nombre (aymara, quechua, neologismos)
├── investigacion/
│   ├── rutas.md                       las tres rutas, corregidas y comparadas
│   └── referencias_verificadas.md     repositorios citados, verificados uno por uno
└── ensayos/
    ├── 01_latas_solarigraficas/       guía de armado, cálculo del sol en La Paz y gráfico
    └── 02_sin_lente_en_computadora/   reconstructor ADMM, toma real de cinta y simulación
```
