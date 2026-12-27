# Revisión de la intervención de Codex

Fecha: 30-11-2026. Se revisó la rama `codex/camara-lunar`, con tres commits del 29-11-2026, y se integró en esta carpeta. Todo lo que dice "verificado" se ejecutó aquí: CadQuery 2.7 y Blender 4.3 como módulo de Python (`bpy`).

## Qué hizo Codex

- **Armó un proyecto paralelo.** Lo puso en `proyectos/camara-lunar/`, partiendo de la rama principal y no de la rama donde ya estaban la investigación y los ensayos, así que por un tiempo convivieron dos versiones del proyecto. Desde esta revisión hay una sola carpeta.
- **Fijó el nombre Jayri** y definió la cámara como "una cámara de papel para fotografiar arquitectura con el respaldo vertical", con un *shift* de 10 mm.
- **Desarrolló el prototipo P1** en PETG, con estos componentes:
  - un generador paramétrico en CadQuery (piezas A–F);
  - una verificación de 15 estados mecánicos y 54 rayos;
  - STEP, STL y DXF de las juntas;
  - seis láminas en PDF y renders en Blender;
  - una lista de compras con proveedores de La Paz.
- **Sumó herramientas para agentes:**
  - dos *skills* propias, una de óptica y otra de análisis de PSF en RAW;
  - un instalador de 24 *skills* de terceros, fijadas a revisiones de GitHub;
  - la configuración de un servidor MCP para manejar Blender desde Codex.

## Lo que funciona (verificado)

- **El CAD es real, no una ilustración.** `cad.py` genera seis sólidos válidos; `verificar.py` no encuentra interferencias en los 15 estados y confirma los 27 rayos que pasan con la hoja abierta y los 27 que bloquea cerrada. `comprobar_entrega.py` confirma que el STEP, las láminas y las juntas corresponden a la misma revisión.
- **Los números ópticos son coherentes.** El estenopo de 0,33 mm está cerca del óptimo de Mielenz para 55 mm (0,32 mm). El campo es de 57° × 72°, el *shift* de +10 mm sube el borde superior de 36,0° a 42,3° y la esquina pierde 2,2 EV. El ensayo de fachada que propone está bien planteado.
- **`psf.py` es trabajo serio.** Lee RAW Bayer, resta el oscuro, rechaza la saturación y compara la PSF medida con una teórica por propagación de Fresnel. Es una buena base para el banco de calibración. No se ejecutó aquí porque necesita `rawpy` y capturas reales.

## Problemas encontrados

### Uso real

1. **Cuatro tornillos por cada hoja.** El respaldo E se cerraba con cuatro tornillos M3, así que cada carga, a oscuras y de a una hoja, obligaba a desatornillar y atornillar cuatro veces.
2. **Una tolerancia imposible.** Entre la hoja D y la corona del cráter había 0,05 mm de juego. Una impresora FDM no sostiene menos de ±0,2–0,3 mm, de modo que la hoja iba a rozar o a dejar pasar luz.
3. **Sin nivel ni visor**, en una cámara cuya razón de ser es mantener el respaldo vertical y encuadrar una fachada.
4. **Cuatro bultos sobre la tapa superior.** Los refuerzos de los insertos sobresalían 2,05 mm por arriba de la caja. El render los muestra, pero el texto no los menciona: era un efecto del modelado, no una decisión.
5. **Negativos sin orientación.** Como la imagen sale invertida, una hoja escaneada no dice cuál es su arriba ni con qué cámara se hizo.
6. **La ruta sin lente no tiene cuerpo.** El portamáscaras F es una placa de 24 × 24 mm que no se monta en ninguna parte.
7. **Una hoja por viaje al cuarto oscuro.** No hay chasis con cortina ni portapapeles intercambiable, y comparar dos alturas exige dos cargas.

### Diseño

8. **La forma no se puede evaluar.** El frente facetado, el cráter y la costilla quebrada vienen de "cuatro referencias" que no están en el repositorio, así que no se puede juzgar la traducción. Además, la costilla agrega 19 mm de ancho a cambio de una función menor: el paso del cordón del pasador.
9. **El concepto se achicó.** El proyecto quedó reducido a una estenopeica con *shift* para fachadas, y se perdieron la luna, la mano, el tiempo y la ruta sin lente. [`concepto/marco.md`](../concepto/marco.md) los recupera desde el seminario.
10. **El par 0/+10 mm no es estéreo.** La base vertical es de 10 mm, así que una fachada a 10 m se corre 0,055 mm, seis veces menos que el desenfoque del estenopo. Sirve para comparar encuadres, no para volumen.

### Documentación

11. **Prosa muy densa y precisión falsa.** Aparecen cotas como "107 × 114,05 × 71,7 mm", y se mezclan valores nominales, supuestos y medidos en una misma frase.
12. **Enlaces fijados a otra rama.** Apuntaban a un commit de GitHub de la otra rama. Ahora son relativos.
13. **Código de terceros sin revisar.** El instalador de *skills* descarga y ejecuta código de diez repositorios. Es útil para Codex, pero no es la cámara, y no se revisó repositorio por repositorio: conviene mirarlo antes de correrlo.

## Lo que se cambió: revisión P2

Los cambios respetan las restricciones de forma del [`AGENTS.md`](../AGENTS.md): frente facetado, cráter, costilla con vacío y hoja D que gira 90°. Solo se corrigió lo funcional.

| Cambio | Por qué | Cómo se comprobó |
|---|---|---|
| **Respaldo sin herramientas.** E engancha abajo con una lengüeta de 38 × 1,8 × 3 mm en una ranura de la base y se cierra arriba con dos tornillos moleteados M3 que se aprietan a mano | Cargar a oscuras sin destornillador y con dos tornillos en vez de cuatro. Se descartaron los imanes porque sus alojamientos chocaban con la junta trasera | Sin interferencia entre E y A en estado cerrado |
| **Hoja D con 0,6 mm de juego** y un reborde anular de 0,4 mm en C, que deja 0,2 mm por encima | Tolerancia imprimible. La luz rasante tiene que subir el reborde y volver a bajar: un laberinto de dos vueltas | `verificar.py` mide 0,60 mm sobre la corona y 0,20 sobre el reborde. Los 54 rayos y los 15 estados siguen pasando |
| **Refuerzos recortados** a la envolvente de la caja | Elimina los cuatro bultos de la tapa superior | La caja de A ya no pasa de Y = 52 |
| **Nivel de burbuja** Ø12, en un alojamiento de 4 mm en la cara superior | Mantener el respaldo vertical, que es la condición del *shift* | El alojamiento queda a más de 2,5 mm de la cámara oscura |
| **Líneas de mira grabadas.** Arriba, el campo horizontal; a la izquierda, el vertical en las dos alturas | Encuadrar sin visor: se mira a lo largo del surco desde atrás | Las cotas salen de la misma geometría del papel |
| **Muescas de borde** en el marco del papel: dos en el lado −Y y una en el lado −X, en ejes del CAD. En el positivo bien orientado quedan dos arriba y una a la derecha | Cada negativo lleva en el margen su código de cámara y su orientación, como el *edge lettering* de la película (Landow) | Los rayos llegan a las tres muescas en las dos alturas |
| **Revisión parametrizada.** `REVISION = "P2"` en `parametros.py` | Los scripts ya no tienen "P1" escrito a mano | La regeneración completa produjo `planos-P2.pdf`, `P2.jpg`, `P2.blend` y `revision.json` |

Para regenerar sin Blender instalado basta el módulo `bpy` 4.3 de PyPI, que requiere Python 3.11. Ver [`entorno.md`](../entorno.md).

## P3: la forma desde las referencias

Con las cuatro referencias a la vista ([lectura](jayri/referencias.md)) se vio que P1 y P2 las traducían de manera débil. La costilla se leía como un asa. La hoja D, que no viene de ninguna referencia, tapaba el cráter. Y el cuerpo no tenía radios. P3 conserva la óptica y las mejoras de uso de P2, y cambia la forma:

| Cambio | Referencia | Comprobación |
|---|---|---|
| **El cráter sobresale como bocina:** Ø33, con la boca de Ø30 a 12 mm del estenopo | 4 | El rayo a la esquina más lejana pasa con 2,1 mm de margen en la boca |
| **La hoja D pasa a ser una tapa concéntrica**, moleteada, con 5,5 mm de faldón forrado de terciopelo y atada con un cordón | 2 y 3 | 0,25 mm de juego con la bocina. Los 24 rayos se bloquean con la tapa puesta y pasan con ella quitada |
| **La costilla sale de A y se vuelve el soporte K**: placa gris doblada a 40° y separada del núcleo por 3 mm de ranura de sombra | 3 | La ranura mide 3,00 mm. K lleva la tuerca del trípode y la ranura de la lengüeta |
| **Frente con esquinas R6 y chaflán de 0,8. Núcleo con aristas R3** | 1 | Sólidos válidos |
| **Allen M3 × 8 a ras** en cajeras de Ø5,9 × 3. Los insertos delanteros pasan a ±47 para dejar pared | 2 | Sin interferencias en los 6 estados |
| **Estrías en el respaldo E, pomo moleteado P y pomos hexagonales Q** | 2 y 4 | Las estrías sirven para encontrar el respaldo a tientas |

## P4: vuelve la plancha, con un lugar propio (descartado)

> Joaco eligió el P3 con tapa concéntrica el 30-11-2026. El P4 quedó en [`jayri/prototipo/archivo_P4/`](jayri/prototipo/archivo_P4/) y su código, en el commit `9e4867f`.

Joaco pidió conservar la plancha. En P4 vuelve, pero ya no tapa la bocina cuando está abierta:

- Es un óvalo de 37 × 47 mm que gira 90° sobre un poste fijo en el frente.
- Cerrada, tapa la boca en las dos alturas del *shift*, con 0,8 mm de juego lleno de terciopelo.
- Abierta, se estaciona abajo a la derecha, 2,3 mm fuera del haz más cercano. En el frente quedan grabados su contorno y el arco de su recorrido, una idea tomada de la alternativa E.

Reemplaza a la tapa concéntrica del P3. La verificación da 9 estados sin interferencias, 24 rayos que pasan con la plancha abierta y 24 que bloquea cerrada. Ver [`comparacion_P3_P4.jpg`](jayri/prototipo/archivo_P4/comparacion_P3_P4.jpg).

## Lo que queda pendiente

- **La versión de litio es la cámara de dos capas** ([Jayri de litio](jayri/digital/README.md)): calcula lo que supone y lo propone en violeta sobre una huella pobre. El cuerpo sin lente L1 quedó archivado porque recreaba una cámara digital.
- **Chasis con cortina** para llevar varias hojas sin volver al cuarto oscuro.
- **Imprimir una probeta** del P3: la guía, la lengüeta y la tapa con su terciopelo, y medir el juego real antes de imprimir el cuerpo entero.
- **Pomo con excéntrica** en lugar del pasador, más fiel a la referencia 2.
