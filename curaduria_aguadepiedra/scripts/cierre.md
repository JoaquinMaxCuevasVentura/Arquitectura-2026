## Tu lista de partida, comprobada

| Pista | Resultado | Destino |
|---|---|---|
| Nasmyth y Carpenter, *The Moon* (`consideredasmoon00nasmrich`) | Existe. Es la edición de 1885, NOT_IN_COPYRIGHT. La de 1874 es [`moonconsideredas00nasmrich`](https://archive.org/details/moonconsideredas00nasmrich) | Fuente de citas |
| Láminas del Rijksmuseum RP-F-2001-7-489-20, -21 y -22 | CC0 confirmado | La -20 es la n.º 27; las otras dos quedan en reserva |
| Mano y manzana | CC0 confirmado. El número completo es RP-F-2001-7-489-3 | N.º 7 |
| Loewy y Puiseux, `atlasphotographi09obse` | Existe (1896), pero Internet Archive no declara derechos | Fuera, por el criterio estricto |
| Loewy y Puiseux en el Met, «Bouillaud, Ptolémée, Copernic» | No lo comprobé de forma individual | Sin usar |
| Adolphe Neyt en Commons | Dominio público, 3651 × 4000 px | Reserva |
| Ridinger, ref. 39392i | Public Domain Mark en Wellcome. Commons conserva una etiqueta CC BY 4.0 | N.º 2 |
| Ridinger, ref. 39553i | Public Domain Mark en Wellcome | Reserva |
| Naya, Gran Canal (Met) | Dominio público, 4000 × 3019 px | N.º 16 |
| Naya, n.º 070 «Notturno» (Commons) | Dominio público, pero solo 932 × 683 px | Fuera, por resolución |
| «Evening Moon through the city wires» | CC BY-SA 4.0, Aditijuneja2023, 2239 × 2239 px. Obliga a compartir igual | Fuera: demasiado literal |
| «Suburban night sky with power lines» | CC BY-SA 3.0, Twinsday, 2009, 3504 × 2336 px. Obliga a compartir igual | Fuera: demasiado literal |
| Marjory Collins, LC-USW3-022058-E | Localizada: Baltimore, abril de 1943. La Library of Congress la declara en dominio público | N.º 4 |

## Fuentes que no pude consultar

- **Art Institute of Chicago, BHL y Gallica** rechazan las consultas automáticas; no intenté esquivarlo. Dos piezas de BHL (n.º 6 y n.º 11) llegaron por Internet Archive.
- **Smithsonian Open Access** agotó el cupo de la clave de demostración.
- **Europeana** sí respondió, con su clave pública de demostración, y de ahí salió la n.º 26. Con una clave propia se podría buscar mucho más.

## Repetir el proceso

```bash
python3 scripts/curaduria.py buscar
```

```bash
python3 scripts/curaduria.py construir
```

```bash
python3 scripts/libros.py
```

El cuaderno se compone desde `cuaderno/fuente` (Python con Pillow, NumPy, pyphen y pypdf; Node con Playwright):

```bash
python3 cuaderno.py
```

```bash
node imprimir.js ../cuaderno_pliegos.pdf
```

```bash
python3 paginas.py ../cuaderno_pliegos.pdf ../cuaderno_paginas.pdf
```
