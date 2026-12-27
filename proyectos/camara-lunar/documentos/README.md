# Documentos

| | Pantalla | Para imprimir |
|---|---|---|
| **Ficha.** El proyecto en una hoja | [ficha.pdf](ficha.pdf) | [A4](imprimir/ficha.pdf) |
| **Manual.** Seis acciones, 16 páginas | [manual.pdf](manual.pdf) | [Cuadernillo](imprimir/manual-cuadernillo.pdf) · [páginas sueltas A5](imprimir/manual.pdf) |
| **Láminas de taller.** Vistas acotadas, corte, despiece, plantillas y armado | [laminas-P6.1.pdf](laminas-P6.1.pdf) | [A4 apaisado](imprimir/laminas-P6.1.pdf) |
| **Hoja de toma.** Dos por A4 | [hoja-de-toma.pdf](hoja-de-toma.pdf) | [A4 apaisado](imprimir/hoja-de-toma.pdf) |
| **Cuaderno.** El marco del proyecto y los soportes, 16 páginas | [cuaderno.pdf](cuaderno.pdf) | [Cuadernillo](imprimir/cuaderno-cuadernillo.pdf) · [páginas sueltas A5](imprimir/cuaderno.pdf) |

**Para imprimir.** Las versiones de `imprimir/` tienen fondo blanco, también las tapas: la primera hoja de cada cuadernillo puede ir en cartulina color cartón. Siempre al 100 %, sin ajustar a la página. Los cuadernillos van en A4 a doble cara, girando por el **borde corto**, y se engrapan al medio: son cuatro hojas. En la lámina 5 hay una barra de 50 mm para comprobar la escala antes de cortar el terciopelo.

## Cómo están hechos

- **Dos voces.** [Hanken Grotesk](../tipos/OFL-HankenGrotesk.txt) es la persona que arma y usa la cámara. [DM Mono](../tipos/OFL-DMMono.txt) son las cotas, los datos y la máquina.
- **El violeta** solo aparece donde habla la máquina. El rojo solo marca el terciopelo que cierra la luz y lo que hay que mirar.
- **Los dibujos de línea** salen del CAD con eliminación de líneas ocultas. No hay ninguno retocado a mano, así que cambian si cambia la cámara.
- **El cuaderno** se arma con [`concepto/marco.md`](../concepto/marco.md) e [`investigacion/soportes.md`](../investigacion/soportes.md). Se corrige allí.

La retícula sale de cuatro referencias que eligió Joaco: hojas blancas de producto con mucho aire, una ficha con filetes finos y letra de máquina, un manual con números grandes entre paréntesis y casillas grises, y una tapa de cartón con el título girado.

## Rehacer

```bash
python dibujar.py
```

```bash
python armar.py
```

```bash
python comprobar.py
```

El primero saca los dibujos del CAD y tarda cerca de un minuto. Solo hace falta si cambió `p6.py`. El segundo arma los PDF en unos segundos, y acepta nombres: `python armar.py manual`. El esquema del [ensayo 3](../ensayos/03_fachada_con_shift/README.md) se rehace con `python esquema.py`.
