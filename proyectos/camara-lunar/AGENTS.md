# Jayri · diseño industrial y optomecánica

Antes de proponer un cambio, leer [`concepto/marco.md`](concepto/marco.md). El encargo vigente está en [`encargo_codex.md`](archivo/encargo_codex.md). Cada decisión de diseño tiene que responder a una de sus nueve decisiones, o declarar que no lo hace. Lo que se cambió de P1 a P2, y por qué, está en [`revision_codex.md`](archivo/revision_codex.md).

Estas instrucciones se aplican a la carpeta de la cámara. Abrir esta carpeta como proyecto de Codex permite descubrir sus skills en `.agents/skills/`.

## Qué se diseña

Jayri debe poder cargarse a oscuras y usarse sobre trípode para obtener dos negativos comparables de una fachada. La forma sale de las cuatro referencias de Joaco, leídas en [`jayri/referencias.md`](archivo/jayri/referencias.md):

1. **El bloque de aluminio:** un volumen continuo de aristas blandas, con un rehundido.
2. **El cuerpo negro de cine:** núcleo oscuro, tornillos Allen visibles, estrías, pomo moleteado y tapa concéntrica.
3. **El soporte doblado:** una placa gris separada del bloque por una ranura de sombra, con un quiebre oblicuo arriba.
4. **La estenopeica de metal:** un cráter cónico que sobresale y pomos hexagonales.

No agregar elementos visibles que no respondan a una referencia o a una función. Las fotos no están en el repositorio porque es público.

La revisión vigente es la **P6** de `jayri/p6/`: una sola cámara de plata, sin impresora ni electrónica, elegida por Joaco el 01-12-2026, con su verificación (`verificar_p6.py`). La propuesta de la máquina y el raspado se hacen a mano, fuera de la cámara (ensayo 6). La P5 de `jayri/unica/` (con imprenta) queda como antecedente. La P6 envuelve el núcleo óptico del P3, que sigue siendo la revisión de taller (`REVISION` en `parametros.py`), elegida por Joaco el 30-11-2026, en PETG opaco con insertos metálicos. El P4, con la plancha sobre un poste, quedó en `jayri/prototipo/archivo_P4/`.

- **A · núcleo:** cámara oscura con marco y muescas de borde, nivel y líneas de mira.
- **B · frente:** redondeado, con cuatro Allen M3 × 8 a ras.
- **C · corredera:** lleva la bocina y el estenopo.
- **D · tapa concéntrica** de la bocina: moleteada, con faldón forrado de terciopelo y atada con un cordón.
- **E · respaldo:** estriado, con lengüeta abajo y pomos hexagonales Q arriba.
- **K · soporte doblado:** base y brazo a 3 mm del núcleo; lleva la tuerca del trípode.
- **P · pomo del pasador.**
- **F · portamáscaras** del banco digital.
- **G · lámina** y **H · papel.**

La altura se elige con el pasador. La excéntrica con pomo pertenece a la versión metálica. Colores: B claro, K gris, el resto negro mate. El camino óptico va siempre en negro mate.

## Geometría y evidencia

- Trabajar en mm, con X horizontal, Y vertical y Z desde la abertura hacia la emulsión. El origen está en el centro del estenopo en posición baja. El desplazamiento nominal de C es +10 en Y. La distancia óptica nominal es 55 en Z.
- Modelar piezas, cavidades, guías y apoyos en B-Rep. Mantener un único generador paramétrico en `jayri/prototipo/cad.py` y las dimensiones ópticas compartidas en `parametros.py`. Usar el STEP de esa revisión para intercambiar geometría. Conservar los nombres de las piezas al convertir a malla o importar en Blender.
- Una medida puede ser nominal de diseño, de catálogo, medida en la pieza o pendiente (TBD). Registrar la fuente, el instrumento o la prueba cuando corresponda. Distinguir una corrección propuesta de una dimensión que ya existe en el CAD. Usar la tolerancia de la pieza concreta donde esté indicada.
- Revisar recorrido, acceso de montaje, rayos y apilamientos antes del estudio de volumen en gris. Comparar el volumen con las cuatro referencias y con una maqueta a escala en la mano. Aplicar color, material y acabado (CMF) después de la revisión geométrica. Registrar como pendiente toda valoración física de agarre o estanqueidad.
- Al cambiar geometría, ejecutar `python jayri/prototipo/reconstruir.py` (sin Blender instalado, ver la sección sobre `bpy` en `entorno.md`), revisar `revision.json`, las seis láminas y las cotas escritas. Actualizar compras si cambian material, cantidad o proveedor. Para óptica o PSF usar las dos skills locales. Identificar toda captura como simulación, datos de terceros o medición del ejemplar.
- Para la versión metálica, medir radio y recuperación de plegado en una probeta del taller. Acordar amarres, herramienta y acabado de las caras de referencia. Mantener accesibles las fijaciones y negro mate el camino óptico. Una rosca M6 tiene distinta geometría de la fijación imperial 1/4-20 UNC.
- Las tolerancias tienen que ser imprimibles: en FDM, no menos de 0,2–0,3 mm de juego entre piezas que se mueven. P1 tenía 0,05 mm entre D y la corona.
- **Lado de las piezas.** Hasta el 01-12-2026 el renderizador pasaba (x, y, z) a (x, z, y), una reflexión, así que las imágenes anteriores muestran el espejo de su STEP. Desde entonces usa (−x, z, y). La P6 se modela en la convención de la P5-C y se espeja en X al exportar, para que lo impreso sea lo que Joaco aprobó en las imágenes. Ninguna geometría nueva se aprueba sin una vista hecha con el renderizador corregido.
- Ninguna reconstrucción sin lente se publica sin su PSF, el número de su placa y la fecha de la luna que la calibró.
- En Jayri de litio, las dos capas de la placa (lo hallado y la propuesta de la máquina) se generan por separado, en la misma geometría y con marcas de registro, y **nunca se mezclan en el software**. Lo que la máquina supone va en línea punteada violeta. Lo que no se pudo calcular no se dibuja.
- Respetar la estructura: `concepto/`, `nombre/`, `investigacion/`, `ensayos/NN_nombre/` (cada uno con su README y sus scripts) y `jayri/` para la cámara: `jayri/p6/` (P6, la cámara vigente), `jayri/unica/` (P5, con imprenta), `jayri/prototipo/` (núcleo de plata, P3), `jayri/digital/` (litio: la cámara de dos capas, con `software/`, `muestras/` y `borradores/`; L1 archivado en `L1_sin_lente/`) y `jayri/alternativas/` (borradores de forma).
