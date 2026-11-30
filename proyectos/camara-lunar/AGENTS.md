# Jayri · diseño industrial y optomecánica

Estas instrucciones se aplican a la carpeta de la cámara. Abrir esta carpeta como proyecto de Codex permite descubrir sus skills en `.agents/skills/`.

## Qué se diseña

Jayri debe poder cargarse a oscuras y utilizarse sobre trípode para obtener dos negativos comparables de una fachada. Conservar el frente facetado y asimétrico, el cráter cóncavo, la costilla lateral quebrada con vacío pasante y la lectura táctil de los mandos. La primera referencia aporta el rehundido en una superficie continua. La segunda, las fijaciones visibles y el núcleo oscuro. La tercera, la separación entre placa y costilla. La cuarta, la concavidad que conduce la luz.

P1 se fabrica en PETG opaco con inserciones metálicas. A integra cámara oscura, costilla y pie. B retiene la guía. C reúne corredera, cráter y estenopo. D es la hoja que gira 90° sobre C. E cierra el respaldo. F es el portamáscaras del banco digital. G es la lámina óptica y H la hoja de papel. En P1 la altura se selecciona con pasador. La leva excéntrica, el cráter torneado y el plegado de chapa pertenecen al desarrollo de la versión metálica.

## Geometría y evidencia

- Trabajar en mm, con X horizontal, Y vertical y Z desde la abertura hacia la emulsión. El origen está en el centro del estenopo en posición baja. El desplazamiento nominal de C es +10 en Y. La distancia óptica nominal es 55 en Z.
- Modelar piezas, cavidades, guías y apoyos en B-Rep. Mantener un único generador paramétrico en `jayri/prototipo/cad.py` y las dimensiones ópticas compartidas en `parametros.py`. Usar el STEP de esa revisión para intercambiar geometría. Conservar los nombres de las piezas al convertir a malla o importar en Blender.
- Una medida puede ser nominal de diseño, de catálogo, medida en la pieza o pendiente (TBD). Registrar la fuente, el instrumento o la prueba cuando corresponda. Distinguir una corrección propuesta de una dimensión que ya existe en el CAD. Usar la tolerancia de la pieza concreta donde esté indicada.
- Revisar recorrido, acceso de montaje, rayos y apilamientos antes del estudio de volumen en gris. Comparar el volumen con las cuatro referencias y con una maqueta a escala en la mano. Aplicar color, material y acabado (CMF) después de la revisión geométrica. Registrar como pendiente toda valoración física de agarre o estanqueidad.
- Al cambiar geometría, ejecutar `python jayri/prototipo/reconstruir.py`, revisar `revision.json`, las seis láminas y las cotas escritas. Actualizar compras si cambian material, cantidad o proveedor. Para óptica o PSF usar las dos skills locales. Identificar toda captura como simulación, datos de terceros o medición del ejemplar.
- Para la versión metálica, medir radio y recuperación de plegado en una probeta del taller. Acordar amarres, herramienta y acabado de las caras de referencia. Mantener accesibles las fijaciones y negro mate el camino óptico. Una rosca M6 tiene distinta geometría de la fijación imperial 1/4-20 UNC.
