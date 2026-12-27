# Tres rutas para la cámara

> Es el punto de partida, del 28 de noviembre. De aquí salió la cámara de papel con *shift*, que hoy es la [P6.1](../jayri/p6/README.md). Las otras dos rutas siguen en los ensayos [1](../ensayos/01_latas_solarigraficas/guia.md) y [2](../ensayos/02_sin_lente_en_computadora/README.md).

Fecha: 28-11-2026. Este documento retoma los tres conceptos de la investigación inicial y los corrige con lo que se verificó en [`referencias_verificadas.md`](referencias_verificadas.md). También agrega un primer ensayo barato para cada ruta, de modo que la decisión se tome con resultados y no en abstracto. Los costos en La Paz y la lista de piezas quedan pendientes hasta elegir una ruta.

## Base óptica común: el estenopo óptimo

Para un estenopo, el diámetro más nítido según Mielenz es **d = 1,844·√(λ·f)**, donde λ es la longitud de onda y f la distancia del estenopo al papel o sensor ([stoatworks-labs/pinhole](https://github.com/stoatworks-labs/pinhole)). Con luz verde (λ = 550 nm):

| Distancia focal f | Estenopo óptimo | Número f | Pasos más oscuro que f/8 | Ejemplo |
|---|---|---|---|---|
| 4 mm | 0,086 mm | f/46 | 5 | ESP32-CAM de dehne, que usa 0,05–0,1 mm |
| 41 mm | 0,277 mm | f/148 | 8,4 | pinhole612, que usa 0,28 mm: coincide |
| 150 mm | 0,53 mm | f/283 | 10,3 | una caja de zapatos |
| 500 mm | 0,97 mm | f/517 | 12 | cámara oscura de mesa |
| 1000 mm | 1,37 mm | f/731 | 13 | cámara oscura de cuerpo entero |

La última columna importa sobre todo para la ruta 3. Cada paso es la mitad de luz, así que 12 pasos son unas 4.000 veces menos luz que una lente común.

---

## Ruta 1: Tamiz de aluminio (sin lente)

Se cruza con *contenida*.

**Idea.** En lugar de un agujero, se usa una placa de papel aluminio perforada o repujada a mano con punzón, un patrón de apertura codificada o un trozo de cinta adhesiva, a pocos milímetros de un sensor desnudo. Cada placa tiene su propia huella de luz (PSF). La foto cruda parece ruido y solo se recupera si se calibra con la huella real de esa mano.

**Base técnica verificada.**

- [LCAV/LenslessPiCam](https://github.com/LCAV/LenslessPiCam) usa el sensor Raspberry Pi HQ y cinta adhesiva o una pantalla LCD como máscara. Reconstruye con ADMM o FISTA y trae herramientas para diseñar máscaras de zona de Fresnel y de apertura codificada.
- El [tutorial de DiffuserCam](https://waller-lab.github.io/DiffuserCam/tutorial) es la guía de armado más didáctica.
- [bpops/codedapertures](https://github.com/bpops/codedapertures) dibuja los patrones "ideales" (MURA, placa zonal y otros) que después se perforan a mano.
- Como referencia de encastres para la caja sirven el MDF de 3 mm de [pinhole612](https://github.com/nicolas-t/pinhole612) y el terciado de 3 mm de [ESP32-Pinhole-Camera](https://github.com/dehne/ESP32-Pinhole-Camera).

**Correcciones.**

- **Conviene usar el sensor HQ de Raspberry Pi, no el ESP32-CAM.** La reconstrucción sin lente necesita datos crudos y lineales del sensor. El ESP32-CAM trabaja normalmente en JPEG comprimido y su sensor mide unos 4 mm. Sirve para una estenopeica simple, pero no es buena base para esta ruta.
- **La "PSF ideal de la máquina" hay que construirla.** En LenslessPiCam la PSF se mide: se fotografía una fuente de luz puntual a través de la máscara real. El experimento queda entonces así:
  - (a) se reconstruye con la PSF simulada a partir del patrón dibujado;
  - (b) se reconstruye con la PSF medida de la placa hecha a mano.

  La distancia entre (a) y (b) es el "error de la mano".
- **Deep Camera Obscura no sirve para capturas sin lente.** [jdrego/dco-pinhole-restoration](https://github.com/jdrego/dco-pinhole-restoration) restaura fotos de **un solo estenopo**, borrosas por difracción, y no tomas multiplexadas como las de una máscara. Para comparar "lo que mostró la luz" con "lo que supuso la IA", la serie tiene que incluir una placa de un solo agujero como control.

**Mínimo necesario.** Una Raspberry Pi con el sensor HQ sin lente; placas de aluminio y cinta; una caja; un LED con un estenopo para medir la PSF; una computadora con Python.

**Riesgos.** Es la ruta más técnica: hay que instalar el entorno Python y calibrar con cuidado, y las reconstrucciones son de baja calidad. Además, LenslessPiCam es AGPL-3.0, así que el código derivado tendría que publicarse con la misma licencia.

**Primer ensayo: hecho.** Ver [`../ensayos/02_sin_lente_en_computadora/`](../ensayos/02_sin_lente_en_computadora/README.md).

- Se reconstruyó una toma real de cinta adhesiva de LenslessPiCam con un reconstructor propio.
- Se simuló una placa perforada a mano. Si se reconstruye con la PSF del dibujo, la imagen se descompone a partir de unos 25 µm de error por agujero.
- La luna llena sirve como fuente puntual para medir la PSF de cada placa.

---

## Ruta 2: Mojón solar (solarigrafía con *shift*)

Se cruza con *Cosecha de piedras*.

**Idea.** Una estenopeica mínima que funciona como pirca o saywa: se queda quieta semanas en un muro o una ladera. Puede ser de papel fotográfico sin revelar, como en la solarigrafía tradicional, o digital, como CompressorCam. Lleva un *shift* inspirado en [PiCa135](https://www.printables.com/model/168683-pica135-a-pinhole-camera-with-shift-capabilities) para enderezar o inclinar la mirada sobre un edificio o un cerro.

**Base técnica verificada.**

- La lata con papel fotográfico no necesita electrónica ni calculadora: la exposición dura semanas.
- Las latas solarigráficas están documentadas en el curso [golanlevin/ExperimentalCapture](https://github.com/golanlevin/ExperimentalCapture).
- [volzotan/CompressorCam](https://github.com/volzotan/CompressorCam) es la versión digital.

**Correcciones.**

- **CompressorCam no es estenopeica.** Usa la cámara HQ con lente, un filtro ND64 y una Raspberry Pi Zero W alimentada con baterías 18650 durante días, y apila las tomas por software. Una versión digital con estenopo sería una adaptación propia.
- **El papel queda sensible a la luz.** No se revela ni se fija, así que cada escaneo lo vela un poco más. Hay que escanear una sola vez, rápido, o asumir esa pérdida como parte de la obra; esa es la fragilidad del archivo que plantea el concepto.
- **El *shift* con estenopo es simple.** Basta con desplazar el agujero respecto del centro del papel y mantener el papel paralelo a la fachada para que las verticales salgan rectas. Sin lente no hay círculo de imagen que limite el desplazamiento. Los límites son la caída de luz en las esquinas (cos⁴) y las paredes de la caja.
- **La intemperie en La Paz.** Hay que sellar contra lluvia y humedad, fijar bien la lata contra el viento y pedir permiso si va en un edificio ajeno. La radiación UV de la altura también acelera la quema del papel.
- **La duración puede ser parte del nombre.** Un ciclo lunar dura 29,5 días: una exposición de esa duración es, literalmente, un *phaxsi* (ver [`../nombre/propuestas.md`](../nombre/propuestas.md)).

**Mínimo necesario.** Latas o tubos de PVC, papel fotográfico blanco y negro, aluminio y una aguja, cinta negra y un escáner.

**Riesgos.** Que la lata se pierda o la roben, que entre humedad y que haya que esperar semanas para saber si funcionó.

**Primer ensayo.** La guía de armado, con medidas y una tanda de cuatro latas, está en [`../ensayos/01_latas_solarigraficas/guia.md`](../ensayos/01_latas_solarigraficas/guia.md).

Un dato que cambia la orientación: en La Paz, entre noviembre y febrero, el sol pasa por la mitad sur del cielo y al mediodía casi por el cenit, así que **una lata que mira al norte no graba nada**. Para empezar ahora hay que mirar al sur. Mirar al norte sirve para una exposición de solsticio a solsticio, que empieza a grabar en marzo.

---

## Ruta 3a: Cámara oscura de mano

Se cruza con *Cosecha de piedras* y Keliher.

**Idea.** Una cámara oscura portátil, del tamaño de una mesa o de un cuerpo. El paisaje se proyecta invertido sobre papel vegetal o papel de grano grueso. El registro lo hace la mano: se calca o se raspa pastel al óleo sobre la proyección en vivo, antes de que cambie la luz.

**Correcciones.**

- **No hace falta Blender para el cálculo.** [blender-optics-simulator](https://github.com/emircbngl/blender-optics-simulator) no simula esta cámara. La geometría se resuelve con triángulos semejantes: tamaño de la imagen = tamaño del objeto × f ÷ distancia. El estenopo sale de la tabla de arriba. Para ver cómo se verá, se puede usar [stoatworks-labs/pinhole](https://github.com/stoatworks-labs/pinhole) (necesita Resolume, que es pago) o un script corto de Python.
- **La imagen será muy tenue.** Con f = 500 mm y un estenopo de 1 mm se trabaja a f/517, unos 12 pasos más oscuro que una lente común. La proyección se ve solo con oscuridad casi total, los ojos adaptados y un motivo al sol. Por eso las cámaras oscuras para dibujar usaban lente. Hay tres salidas, y elegir es una decisión de diseño:
  1. Aceptar la imagen tenue y trabajar con capucha negra y fachadas soleadas.
  2. Agrandar el agujero, a costa de nitidez.
  3. Usar una **placa zonal**. Con 8 zonas abiertas deja pasar unas 9 veces más luz que el estenopo óptimo (unos 3 pasos), sin vidrio, pero con una imagen blanda y con halos. Ayuda, aunque no alcanza a compensar los 12 pasos.

**Mínimo necesario.** Una caja o un fuelle, papel vegetal, un estenopo o una placa zonal y una tela negra.

**Primer ensayo.** Una caja de cartón con f = 500 mm y un agujero de 1 mm, apuntada en un día de sol a una fachada iluminada, para comprobar si la proyección alcanza para calcar.

---

## Ruta 3b: Escáner-fuelle

Se cruza con las panorámicas rotas de Llewellyn Hensley y con las capas temporales de tus diagramas.

**Idea.** Una caja o fuelle acoplado a un escáner plano portátil. El cabezal barre línea por línea, de modo que el tiempo se vuelve espacio: la arquitectura sale nítida y los cuerpos que pasan se vuelven estelas.

**Correcciones.**

- **Con un estenopo no funciona: hace falta una lente.** El escáner expone cada línea durante milisegundos, y a f/200 o más no llega luz suficiente. Sirve una lupa Fresnel de lámina o una lente vieja de proyector o de ampliadora.
- **La imagen tiene que formarse justo sobre el vidrio.** Los escáneres portátiles alimentados por USB, como los Canon LiDE, usan un sensor de contacto (CIS) que enfoca solo a milímetros del vidrio.
- **[pi-scanography](https://github.com/ScriptAutomate/pi-scanography) es solo el software de captura**, mediante SANE desde una Raspberry Pi. El diseño de la cámara es todo por hacer.

**Mínimo necesario.** Un escáner USB con sensor CIS, una Raspberry Pi con batería, una lente, un fuelle o una caja y una capucha.

**Primer ensayo.** En una mesa, proyectar con la lente la imagen de una ventana sobre el vidrio del escáner y escanear, antes de construir nada.

---

## Comparación

| | 1. Tamiz de aluminio | 2. Mojón solar | 3a. Cámara oscura de mano | 3b. Escáner-fuelle |
|---|---|---|---|---|
| Qué registra | La huella de una mano, reconstruida por cálculo | Semanas de sol | El gesto de calcar | El tiempo vuelto espacio |
| Electrónica | Raspberry Pi y sensor HQ (unos USD 50) | Ninguna (o CompressorCam) | Ninguna | Escáner USB y Raspberry Pi |
| Programación | Alta (Python, calibración) | Ninguna | Ninguna | Baja (scripts) |
| Fabricación | Caja de precisión, láser | Lata sellada y anclaje | Caja grande o fuelle | Fuelle y montaje de lente |
| Costo relativo | Medio | Muy bajo | Muy bajo | Bajo a medio |
| Riesgo principal | Reconstrucciones pobres | Pérdida o humedad | Imagen demasiado tenue | Falta de luz y enfoque en el vidrio |
| Nombre afín | Jayri | Phaxsi / Nayra Phaxsi | Jayri / Killascura | Jayri |

## Recomendación de secuencia

La ruta 1 es el salto conceptual más fuerte y la que más dialoga con *contenida*. También es la más difícil. Los ensayos de las otras rutas cuestan casi nada y uno de ellos tarda semanas en dar resultado, así que conviene hacer tres cosas en paralelo:

1. **Esta semana:** armar las latas solarigráficas (ruta 2) siguiendo la [guía](../ensayos/01_latas_solarigraficas/guia.md) y dejarlas expuestas mirando al sur. Son lo más barato y lo que más tarda en dar resultado, así que conviene empezar ya, elijas la ruta que elijas.
2. **Hecho:** se reconstruyó una toma pública de cinta adhesiva y se simuló el error de la mano (ruta 1), sin comprar hardware. Ver el [ensayo 2](../ensayos/02_sin_lente_en_computadora/README.md).
3. **Con esos dos resultados:** decidir si la cámara final es sin lente, solarigráfica o un cruce entre ambas, por ejemplo una caja sin lente que exponga un ciclo lunar entero. Recién entonces armar la lista de piezas y los costos en La Paz.
