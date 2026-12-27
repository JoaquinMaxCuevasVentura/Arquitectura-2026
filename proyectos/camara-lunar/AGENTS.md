# Trabajar en Jayri

Para Codex, Claude o quien siga. Leer antes [`concepto/marco.md`](concepto/marco.md): cada decisión de diseño responde a una de las nueve del marco, o declara que no.

**Vigente:** la cámara [P6.1](jayri/p6/README.md) y el programa de la [capa violeta](jayri/litio/README.md). Todo lo demás está en [`archivo/`](archivo/README.md) y no se toca.

## Encargo vigente

1. **No cambiar la forma** hasta que Joaco haya impreso, armado y usado la P6.1. La próxima versión sale de lo que observe, no de otra vuelta de modelado.
2. Cuando lleguen medidas del ejemplar, anotarlas en `jayri/p6/ejemplar.md` con fecha, instrumento y pieza. Corregir los juegos en `p6.py`, correr `verificar_p6.py` y subir la revisión.
3. Cuando llegue un negativo escaneado, comparar su horizonte con el calculado y escribir la diferencia en grados.
4. Pendientes de investigación: precios en La Paz de lo que dice "sin precio" en [`compras.md`](jayri/p6/compras.md); revisión del nombre con un hablante de aymara; lectura directa de las páginas citadas en [`soportes.md`](investigacion/soportes.md).

Trabajar en una rama propia. No fusionar a la rama por defecto sin que Joaco lo pida. No enviar nada fuera del proyecto.

## Decisiones tomadas por Joaco

- Una sola cámara, de papel. Sin impresora, sin electrónica, sin pomo izquierdo, sin punta ni grapas.
- Sin página de teléfono para registrar la toma: se anota en papel.
- Sin mesa de calco como salida del violeta.
- La pieza gris del costado se cierra a 25° y sirve para colgar la cámara.
- Las cuatro referencias de forma están leídas en [`archivo/jayri/referencias.md`](archivo/jayri/referencias.md). Las fotos no se suben: el repositorio es público. Tampoco las notas del seminario.

## Reglas

**De forma.** No agregar elementos visibles que no respondan a una referencia o a una función.

**De la imagen.** Lo hallado y lo que supone la máquina salen en archivos separados y no se mezclan en el software. Lo supuesto va en puntos violetas. Lo que no se pudo calcular no se dibuja. El violeta no se usa para adornar.

**De honestidad.** Toda imagen se rotula: simulación, dato de terceros o medición del ejemplar. Una cota es nominal, medida o pendiente, y se dice cuál. Nada físico se da por probado sin una prueba física.

**De escritura.** Castellano de Bolivia, de tú. Frases cortas. Decir qué es cada cosa, sin anunciar lo que no es. Coma decimal. Un solo estado vigente por tema: lo superado va al archivo.

**De lengua.** El aymara se usa donde dice algo exacto, y se marca que falta la revisión de un hablante. Sin folklorizar.

## Geometría

- Milímetros. X horizontal, Y arriba, Z del frente hacia el papel. El origen está en el eje del estenopo, con el *shift* en 0, sobre la cara delantera del núcleo.
- **Un solo generador:** `jayri/p6/p6.py`. Las dimensiones ópticas están ahí y las leen los demás: el programa violeta comprueba que las suyas coincidan.
- **Lado.** Se modela en una convención y se espeja en X al exportar. Los STL y el STEP ya están en el lado correcto: pomo y soporte a la derecha, mirando de frente. Antes del 01-12-2026 el renderizador invertía la imagen.
- Juegos para impresión FDM: 0,2 a 0,3 mm por lado entre piezas que se mueven. El camino de la luz, siempre en negro mate.

## Al cambiar algo

| Si cambia | Correr | Y rehacer |
|---|---|---|
| `jayri/p6/p6.py` | `python jayri/p6/verificar_p6.py` | El zip, las imágenes, las láminas y la ficha |
| `jayri/litio/*.py` | `python jayri/litio/probar_litio.py` | Las muestras, con `--muestras` |
| Textos o dibujos de `documentos/` | `python documentos/comprobar.py` | Los PDF, y mirarlos página por página |
| Una cota óptica | `python .agents/skills/jayri-pinhole-optics/scripts/optica.py` | Todo lo anterior |

Las instalaciones están en [`entorno.md`](entorno.md).
