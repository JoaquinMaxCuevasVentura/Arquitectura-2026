# Jayri · diseño industrial y optomecánica

Antes de proponer un cambio, leer [`concepto/marco.md`](concepto/marco.md). Cada decisión de diseño tiene que responder a una de sus nueve decisiones, o declarar que no lo hace. Lo que se cambió de P1 a P2, y por qué, está en [`revision_codex.md`](revision_codex.md).

Estas instrucciones se aplican a la carpeta de la cámara. Abrir esta carpeta como proyecto de Codex permite descubrir sus skills en `.agents/skills/`.

## Qué se diseña

Jayri debe poder cargarse a oscuras y utilizarse sobre trípode para obtener dos negativos comparables de una fachada. Conservar el frente facetado y asimétrico, el cráter cóncavo, la costilla lateral quebrada con vacío pasante y la lectura táctil de los mandos. La primera referencia aporta el rehundido en una superficie continua. La segunda, las fijaciones visibles y el núcleo oscuro. La tercera, la separación entre placa y costilla. La cuarta, la concavidad que conduce la luz.

La revisión vigente es P2 (`REVISION` en `parametros.py`). Se fabrica en PETG opaco con inserciones metálicas. A integra cámara oscura, costilla y pie, con el alojamiento del nivel, las líneas de mira y las muescas de borde del marco del papel. B retiene la guía. C reúne corredera, cráter, estenopo y el reborde de laberinto. D es la hoja que gira 90° sobre C, a 0,6 mm de la corona. E cierra el respaldo: engancha abajo con una lengüeta y se fija arriba con dos tornillos moleteados. F es el portamáscaras del banco digital. G es la lámina óptica y H la hoja de papel. La altura se selecciona con pasador. La leva excéntrica, el cráter torneado y el plegado de chapa pertenecen al desarrollo de la versión metálica.

## Geometría y evidencia

- Trabajar en mm, con X horizontal, Y vertical y Z desde la abertura hacia la emulsión. El origen está en el centro del estenopo en posición baja. El desplazamiento nominal de C es +10 en Y. La distancia óptica nominal es 55 en Z.
- Modelar piezas, cavidades, guías y apoyos en B-Rep. Mantener un único generador paramétrico en `jayri/prototipo/cad.py` y las dimensiones ópticas compartidas en `parametros.py`. Usar el STEP de esa revisión para intercambiar geometría. Conservar los nombres de las piezas al convertir a malla o importar en Blender.
- Una medida puede ser nominal de diseño, de catálogo, medida en la pieza o pendiente (TBD). Registrar la fuente, el instrumento o la prueba cuando corresponda. Distinguir una corrección propuesta de una dimensión que ya existe en el CAD. Usar la tolerancia de la pieza concreta donde esté indicada.
- Revisar recorrido, acceso de montaje, rayos y apilamientos antes del estudio de volumen en gris. Comparar el volumen con las cuatro referencias y con una maqueta a escala en la mano. Aplicar color, material y acabado (CMF) después de la revisión geométrica. Registrar como pendiente toda valoración física de agarre o estanqueidad.
- Al cambiar geometría, ejecutar `python jayri/prototipo/reconstruir.py` (sin Blender instalado, ver la sección sobre `bpy` en `entorno.md`), revisar `revision.json`, las seis láminas y las cotas escritas. Actualizar compras si cambian material, cantidad o proveedor. Para óptica o PSF usar las dos skills locales. Identificar toda captura como simulación, datos de terceros o medición del ejemplar.
- Para la versión metálica, medir radio y recuperación de plegado en una probeta del taller. Acordar amarres, herramienta y acabado de las caras de referencia. Mantener accesibles las fijaciones y negro mate el camino óptico. Una rosca M6 tiene distinta geometría de la fijación imperial 1/4-20 UNC.
- Las tolerancias tienen que ser imprimibles: en FDM, no menos de 0,2–0,3 mm de juego entre piezas que se mueven. P1 tenía 0,05 mm entre D y la corona.
- Ninguna reconstrucción sin lente se publica sin su PSF, el número de su placa y la fecha de la luna que la calibró.
- Respetar la estructura: `concepto/`, `nombre/`, `investigacion/`, `ensayos/NN_nombre/` (cada uno con su README y sus scripts) y `jayri/` para la cámara.
