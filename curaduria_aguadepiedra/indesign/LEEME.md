# Archivos editables

| Archivo | Documento | Páginas |
|---|---|---|
| `quedarse-piedra.idml` | El ensayo *Quedarse piedra* | 56 |
| `cuaderno.idml` | El cuaderno de investigación *Aguadepiedra* | 72 |

IDML es el formato de intercambio de InDesign. Lo abre InDesign desde la versión CS6.

## Para abrirlos

1. Instala las siete fuentes de `Document fonts/`. Son libres (SIL Open Font License, texto en `OFL.txt`).
2. Abre el `.idml` en InDesign. Se abre como documento sin título.
3. Guárdalo como `.indd` y trabaja sobre esa copia.

## Qué puedes editar

- **Textos.** Todo el texto es texto, con estilos de párrafo y de carácter que llevan nombre: `Cuerpo`, `Verso`, `Lápiz`, `Ficha técnica`. Si cambias el estilo, cambia en todo el documento. En el ensayo, el cuerpo corre de la página izquierda a la derecha en marcos enlazados.
- **Colores.** Cinco muestras: `Tinta`, `Papel`, `Grafito`, `Grafito oscuro` y `Filete`.
- **Fondos.** Están en las páginas maestras `A-Papel` y `B-Tinta`.
- **Números de página.** Son automáticos.
- **Trazos a lápiz.** Son vectores.
- **Imágenes.** Van incrustadas, ya recortadas y pasadas a una tinta. Para sacarlas usa *Desincrustar vínculo* en el panel Vínculos. Los originales están en `../imagenes/` y `../ensayo/laminas/`.

Lo que se lee dentro de las páginas de libros antiguos es imagen, no texto.

## Antes de imprimir

- Los fondos tienen 3 mm de sangrado. Las imágenes que tocan el borde no: hay que ampliarlas un poco o cambiarlas por el original.
- Los colores están en RGB. Conviértelos al perfil de la imprenta al exportar.

## Qué se comprobó

Los dos archivos se abrieron en Scribus 1.6.1 y se compararon con los PDF: páginas, imágenes, posiciones y fuentes coinciden. No se han abierto en InDesign ni en Affinity Publisher. InDesign parte las líneas con sus propias reglas, así que algún párrafo puede cortar distinto que en el PDF.

Scribus los abre con pérdidas: ignora la interlínea y los filetes de los párrafos, y borra el texto de los enlaces, como «Obra original» en el índice. Para trabajar en serio usa InDesign.

## Para volver a generarlos

Con el HTML del cuaderno y del ensayo ya construido, desde `fuente/`:

```bash
python3 tipos.py
```

```bash
node extraer.js ../../ensayo/fuente/ensayo.html medidas.json && python3 idml.py medidas.json ../../ensayo/fuente ../quedarse-piedra.idml "Quedarse piedra"
```

```bash
node extraer.js ../../cuaderno/fuente/cuaderno.html medidas.json && python3 idml.py medidas.json ../../cuaderno/fuente ../cuaderno.idml "Aguadepiedra. Cuaderno de investigación visual"
```
