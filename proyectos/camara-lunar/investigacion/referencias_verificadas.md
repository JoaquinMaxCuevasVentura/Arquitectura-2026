# Referencias verificadas

Fecha de verificación: 28-11-2026.

**Método.** La investigación inicial citaba sus fuentes con enlaces de redirección de Google (`vertexaisearch.cloud.google.com/grounding-api-redirect/…`), que caducan y no dicen a qué página apuntan. Aquí se reemplazan por la dirección directa. Para cada repositorio se hizo lo siguiente:

- Se confirmó en la API de búsqueda de GitHub que existe, con qué licencia y cuándo tuvo actividad por última vez.
- Se leyó su README y, cuando hacía falta, su lista de archivos.
- Se comparó lo que dice el repositorio con lo que afirmaba la investigación.

No se clonó ni se ejecutó el código de ningún repositorio.

Estados: **✔ confirmado** · **◐ existe, con matices** · **✘ incorrecto o no encontrado**.

## Correcciones que cambian decisiones

1. **Dos repositorios tenían el autor equivocado.** `AdrienSF/DiffuserCam` no existe; el original es [Waller-Lab/DiffuserCam](https://github.com/Waller-Lab/DiffuserCam). `ImagingLyceum-ASU/dco-pinhole-restoration` tampoco existe; el original es [jdrego/dco-pinhole-restoration](https://github.com/jdrego/dco-pinhole-restoration).
2. **`blender-optics-simulator` no simula cámaras estenopeicas.** Es un simulador de bancos ópticos de láser. Su "PINHOLE" es un filtro espacial que recorta la potencia de un haz gaussiano, y su propia documentación dice que no modela difracción. La placa zonal aparece solo como una de sus pruebas internas de física. Por eso se descarta para calcular la cámara oscura de la ruta 3a.
3. **Super-67 y Argent-eye no son estenopeicas.** Son cuerpos de cámara impresos en 3D que usan lentes Mamiya Press y respaldos RB67 o Graflok. Sirven solo como referencia de respaldos y sellos de luz.
4. **CompressorCam usa lente y filtro ND64**, no estenopo.
5. **De las dos calculadoras de exposición, solo [ehagan](https://github.com/ehagan/pinhole-camera-exposure-time) corrige la falla de reciprocidad**, con una fórmula para papel Ilford MGIV RC. La de nylki calcula a partir del EV o los lux, sin corrección.
6. **PiCa135 y PiCaMi no están en GitHub, sino en Printables.** Del script NormalFZP de Pariksheet Nanda no se encontró rastro en GitHub.

## 1. Estenopeicas físicas: MDF, láser, impresión 3D y *shift*

| Repositorio | Qué es (verificado) | Archivos y licencia | Última actividad | Estado |
|---|---|---|---|---|
| [nicolas-t/pinhole612](https://github.com/nicolas-t/pinhole612) | Estenopeica multiformato en MDF de 3 mm: 6×12, 6×9, 6×7, 6×6 y, opcionalmente, 4,5×6. Distancia focal 41 mm, estenopo de 0,28 mm, f/146, ángulo de 117° en 6×12 | Modelo de **SketchUp** (`.skp`) y un `preview.stl` que el autor advierte que tiene fallas. **No trae archivos de corte**: hay que sacar los planos del modelo. Sin licencia declarada | 2015 | ◐ |
| [huffeec/huffeeCamera](https://github.com/huffeec/huffeeCamera) | Estenopeica 6×9 para rollo 120, con 8 negativos por rollo. Instrucciones en Instructables | `PinholeCase.svg`, `PinholeCaseFrontEtched.svg` (frente grabado), `PinholeFilmHolder.svg` y `winderKey.stl` (llave de bobinado). Tiene un `LICENSE.md` que GitHub no reconoce como licencia estándar | 2015 | ✔ |
| [V-Roger/awesome-3D-printing-and-analog-photography](https://github.com/V-Roger/awesome-3D-printing-and-analog-photography) | Índice de cámaras y accesorios analógicos fabricables | CC0 | 2026-03 | ✔ |
| ↳ [PiCa135](https://www.printables.com/model/168683-pica135-a-pinhole-camera-with-shift-capabilities) | Estenopeica de 35 mm con *shift* | En Printables, no en GitHub | — | ◐ |
| ↳ [PiCaMi](https://www.printables.com/model/224784-picami-minox-pinhole-camera-with-shift-option) | Estenopeica **Minox** (película subminiatura) con *shift* | En Printables | — | ◐ |
| ↳ [Montura para magazine Hasselblad](https://www.printables.com/model/247783-hasselblad-film-magazine-mount-pinhole-camera-matt) | Montura para magazine Hasselblad con variantes: estenopeica, porta vidrio esmerilado, portalente Holga y bayoneta Pentax 67 | En Printables. "Adaptador para respaldos Pentax" en la investigación era impreciso: lo que hay es una bayoneta Pentax 67 en esta montura y una [tapa estenopeica para Pentax Auto 110](https://www.printables.com/model/129517-pentax-auto-110-pinhole-body-cap) | — | ◐ |
| [DamienHazard/Argent-eye](https://github.com/DamienHazard/Argent-eye) | Cámara de prensa 6×9 imprimible en 3D. **Usa lente** | Sin licencia declarada en GitHub | 2020 | ◐ |
| [DamienHazard/Super-67](https://github.com/DamienHazard/Super-67) | Cámara 6×7 imprimible. **Necesita una lente Mamiya Press y un respaldo RB67.** Los sellos de luz extra están en la sección Graflok | **CC BY-NC-SA 4.0** (no permite uso comercial) | 2021 | ◐ |

## 2. Estenopeicas digitales, solarigrafía y scanografía

| Repositorio | Qué es (verificado) | Archivos y licencia | Última actividad | Estado |
|---|---|---|---|---|
| [dehne/ESP32-Pinhole-Camera](https://github.com/dehne/ESP32-Pinhole-Camera) | Firmware Arduino para la placa ESP32-CAM. El cuerpo se corta a láser en **terciado de abedul báltico de 3 mm**, con un SVG en `doc/` sin compensación de kerf. El estenopo es papel aluminio de cocina, perforado con aguja sobre una mesa de plástico y montado sobre un tubo de bronce. Tiene distancia focal de 4 mm y estenopos de 0,05–0,1 mm (f/40–f/80). Los únicos controles son un microinterruptor de disparo, el botón de reinicio y un LED rojo. El autor dice que las motas de polvo del sensor "suman carácter" | Sin licencia declarada | 2023 | ✔ |
| [volzotan/CompressorCam](https://github.com/volzotan/CompressorCam) | Hardware y software para solarigrafía digital: exposiciones de varios días que se apilan por software. El kit trae placa propia, **filtro ND64**, carcasa impresa en 3D y baterías 18650. Aparte hay que comprar una Raspberry Pi Zero W y la cámara HQ. **Usa lente** (el montaje incluye un paso de enfoque) | Sin licencia declarada | 2025 | ◐ |
| [golanlevin/ExperimentalCapture](https://github.com/golanlevin/ExperimentalCapture) | Programa de un curso semestral de fotografía computacional y expandida (Golan Levin) | Sin licencia declarada | 2026-11 | ◐ (existe; no se revisó la sección sobre latas solarigráficas) |
| [ScriptAutomate/pi-scanography](https://github.com/ScriptAutomate/pi-scanography) | Scripts para usar escáneres USB con una Raspberry Pi mediante SANE (`scanimage`). El tutorial completo está [fuera del repositorio](https://www.cspenzichwrite.com/scanography/). **Es software de captura, no el diseño de una cámara** | MIT | 2018 | ◐ |

La referencia [14] de la investigación ("respaldos digitales de gran formato armados con escáneres") no se pudo identificar: el enlace de redirección no dice a qué página apunta.

## 3. Sin lente, placas zonales y aperturas codificadas

| Repositorio | Qué es (verificado) | Archivos y licencia | Última actividad | Estado |
|---|---|---|---|---|
| [LCAV/LenslessPiCam](https://github.com/LCAV/LenslessPiCam) (EPFL) | Kit de hardware y software para cámaras sin lente. Usa el sensor Raspberry Pi HQ (12 MP, unos USD 50) y, como máscara, **un trozo de cinta adhesiva o una pantalla LCD barata**. Reconstruye con FISTA, ADMM y redes "desenrolladas". Tiene herramientas para diseñar y fabricar máscaras: zona de Fresnel, apertura codificada y máscara de fase. Incluye conjuntos de datos de *TapeCam* | AGPL-3.0 | 2026-06 | ✔ |
| ~~AdrienSF/DiffuserCam~~ → [Waller-Lab/DiffuserCam](https://github.com/Waller-Lab/DiffuserCam) y [DiffuserCam-Tutorial](https://github.com/Waller-Lab/DiffuserCam-Tutorial) (UC Berkeley) | Procesamiento en Python por descenso de gradiente y ADMM, captura con Raspberry Pi y notebooks paso a paso. El [tutorial completo](https://waller-lab.github.io/DiffuserCam/tutorial) explica cómo armar el hardware | BSD-3-Clause | 2018–2020 | ✘ autor equivocado |
| [nbaehler/mask-designer](https://github.com/nbaehler/mask-designer) | Diseño de **máscaras de fase para moduladores espaciales de luz** (SLM Holoeye LC 2012), basado en *Neural Holography* (Stanford). **Está pensado para un SLM, no para una máscara recortada a mano.** Para máscaras físicas sirve mejor el módulo de máscaras de LenslessPiCam | Licencia no estándar | 2023 | ◐ |
| [ebezzam/LenslessClassification](https://github.com/ebezzam/LenslessClassification) | Código del artículo [*Privacy-Enhancing Optical Embeddings for Lensless Classification*](https://arxiv.org/abs/2211.12864) (Bezzam, Vetterli y Simeoni): clasifica directamente desde la mancha óptica, sin reconstruir la foto | GPL-3.0 | 2023 | ✔ |
| [bpops/codedapertures](https://github.com/bpops/codedapertures) | Paquete de Python (`pip install codedapertures`) que genera patrones aleatorios, URA, **MURA**, PNP, **FZP** (placa zonal de Fresnel), **HURA** y **SHURA**. Está pensado para rayos X y gamma, pero los patrones sirven igual como dibujo de máscara | MIT | 2026-07 | ✔ |
| NormalFZP (Pariksheet Nanda) | No se encontró en GitHub ni en la búsqueda de código | — | — | ✘ no encontrado |

## 4. Simuladores, restauración y calculadoras

| Repositorio | Qué es (verificado) | Archivos y licencia | Última actividad | Estado |
|---|---|---|---|---|
| [stoatworks-labs/pinhole](https://github.com/stoatworks-labs/pinhole) | Efecto **SW Pinhole** para Resolume Arena y Avenue, en versión v0.1.0 del 18-11-2026. Forma la imagen por difracción de Fresnel. Calcula el estenopo óptimo de Mielenz, 1,844·√(λf), en cada color, y la caída de luz en las esquinas (cos⁴). Ofrece placa zonal de 1 a 16 zonas, enfocada entre 400 y 700 nm, y una vista "Obscura" girada 180°. Admite estenopos de 0,1 a 2 mm y distancias de 10 a 500 mm. **Necesita Resolume, que es un programa pago**, y solo se probó sobre imágenes fijas | MIT | 2026-11 | ◐ |
| [emircbngl/blender-optics-simulator](https://github.com/emircbngl/blender-optics-simulator) | Complemento de Blender para **bancos ópticos de láser**: haces gaussianos, montajes cinemáticos, polarización y catálogo Thorlabs. Exporta esquemas en SVG. **No simula la formación de imagen de una estenopeica ni de una cámara oscura**: su "PINHOLE" solo recorta potencia y no modela difracción (`docs/OPTICAL_ELEMENTS.md`) | GPL-3.0 | 2026-11 | ✘ no sirve para esto |
| ~~ImagingLyceum-ASU/dco-pinhole-restoration~~ → [jdrego/dco-pinhole-restoration](https://github.com/jdrego/dco-pinhole-restoration) | Código del artículo *Deep Camera Obscura: An Image Restoration Pipeline for Pinhole Photography* (Rego, Chen, Li, Gu y Jayasuriya; Arizona State University y Sensebrain; *Optics Express*). Incluye un conjunto simulado de fotos estenopeicas HDR+ | Sin licencia declarada: hay que preguntar al autor antes de redistribuir código derivado | 2022 | ✘ autor equivocado |
| [ehagan/pinhole-camera-exposure-time](https://github.com/ehagan/pinhole-camera-exposure-time) | Calculadora en Python que usa una cámara común como fotómetro. **Corrige la reciprocidad** para papel Ilford MGIV RC | Sin licencia declarada | 2015 | ✔ |
| [nylki/Pinhole-Exposure-Calculator](https://github.com/nylki/Pinhole-Exposure-Calculator) | Calculadora en Nim con interfaz GTK4: calcula el tiempo a partir del EV o los lux, el número f y el ISO. **En su código (`photoMath.nim`) no hay corrección de reciprocidad** | MIT | 2024 | ◐ |
| [openUC2/TechnicalDocs-openUC2-HoloBox](https://github.com/openUC2/TechnicalDocs-openUC2-HoloBox) | Caja modular de cubos openUC2 para interferometría (Michelson y Mach-Zehnder) y holografía digital en línea con Raspberry Pi | Sin licencia declarada en GitHub, aunque el README dice que es abierto | 2026-11 | ✔ |
| [teph12/DIHM](https://github.com/teph12/DIHM) | Microscopio holográfico en línea con piezas impresas en 3D (`.stl`), una Raspberry Pi 3 con la Pi Cam v2 sin lente, un LED de alta potencia y un estenopo de 15 µm. La reconstrucción se hace en Fiji con el plugin NumericalPropagation | Sin licencia declarada | 2019 | ✔ |

## Sobre las licencias

- **"Sin licencia declarada"** quiere decir que, legalmente, el autor conserva todos los derechos. Se puede estudiar el repositorio y tomar ideas de él, pero para copiar archivos dentro de este proyecto o publicar algo derivado hay que pedir permiso.
- Las licencias **AGPL-3.0** (LenslessPiCam) y **GPL-3.0** obligan a publicar con la misma licencia cualquier código que se derive de ellas.
- **CC BY-NC-SA** (Super-67) no permite uso comercial.

## 5. Herramientas para Paper Prints y parpadeo (verificadas el 30-11-2026)

Estas herramientas venían en la investigación sobre el seminario de cine experimental (ver [`../concepto/marco.md`](../concepto/marco.md)).

| Repositorio citado | Qué se encontró | Estado |
|---|---|---|
| `jessenelson/paper-to-film` | No existe en GitHub | ✘ no existe |
| `Film-and-Video-Lab/print-scanner` | No existe en GitHub | ✘ no existe |
| `kitschpatrol/mov-to-print` | No existe. El usuario `kitschpatrol` existe, pero no tiene ese repositorio | ✘ no existe |
| `cinely/kinograph` | No existe. El escáner abierto de película cuadro a cuadro es [matthewepler/kinograph](https://github.com/matthewepler/kinograph) | ✘ autor equivocado |
| [ffd8/P5LIVE](https://github.com/ffd8/P5LIVE) | Entorno colaborativo de *live coding* con p5.js; AGPL-3.0, activo en 2026-09 | ✔ |
| [hydra-synth/hydra](https://github.com/hydra-synth/hydra) | Síntesis de video en vivo en el navegador; AGPL-3.0, activo en 2026-04 | ✔ |

Como las tres herramientas de impresión y reescaneo no existen, se escribió una propia: [`../ensayos/04_paper_print/`](../ensayos/04_paper_print/README.md). Para el parpadeo se hizo un visor sin dependencias: [`../ensayos/05_parpadeo/`](../ensayos/05_parpadeo/README.md).
