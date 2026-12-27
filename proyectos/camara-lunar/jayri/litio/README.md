# La capa violeta

Una cámara de papel no sabe qué fotografía. Este programa tampoco. Con la hora, el lugar y el rumbo de la toma calcula qué **supone** que había delante: el perfil de los cerros, las cumbres, el sol y la luna aunque estén bajo tierra, y hacia dónde quedan la plata del Cerro Rico y el litio de Uyuni. Lo dibuja en puntos violetas, a escala 1:1 con el negativo. Después la mano lo pasa a la placa y raspa lo que no le cree.

![Tres placas de muestra, cada una con su capa de abajo y la propuesta violeta](muestras/muestras.jpg)

Las tres capas de abajo de esta imagen son **simulaciones**, no fotografías.

## De la toma a la placa

1. **Anotar** la toma en la hoja o en [`ficha_ejemplo.txt`](ficha_ejemplo.txt). Hacen falta fecha, hora, latitud, longitud, rumbo de la brújula y altura del *shift*.
2. **Calcular.**

```bash
pip install numpy pillow ephem pygeomag reportlab vpype
```

```bash
python jayri_litio.py 001.txt
```

3. **Sumar la copia.** Cuando esté el escaneo, recortado a la ventana de imagen y con el lado de arriba arriba:

```bash
python jayri_litio.py 001.txt --escaneo 001.jpg --negativo
```

Cada placa queda en `placas/` con estos archivos:

| Archivo | Para qué |
|---|---|
| `propuesta_1a1.pdf` | Imprimir en A4 al 100 %. La página 1 va al derecho, para calcar o perforar. La 2 va en espejo, para transferir. Trae una barra de 50 mm para comprobar la escala |
| `propuesta_plotter.svg` | Plotter: cada punto es un golpe de pluma |
| `propuesta.svg` | Editar o ver en pantalla |
| `acta.txt` | Lo que se supuso, en palabras |
| `encima.png` y `abajo.jpg` | Las dos capas, separadas |
| `esgrafiado.html` | Raspar en la pantalla, sin instalar nada |
| `toma.json` | Los datos: qué anotó la mano y qué se calculó |

## Tres muestras

| Placa | Qué pasa |
|---|---|
| [M1](muestras/illimani/esgrafiado.html), 18-06-2027 a las 18:30 | La luna llena sale pegada al Illimani. El sol ya está bajo tierra, a la espalda |
| [M2](muestras/plata_y_litio/esgrafiado.html), 07-01-2027 a las 10:00 | El Cerro Rico y el Salar entran en el mismo cuadro, detrás del horizonte |
| [M3](muestras/bajo_tierra/esgrafiado.html), 07-02-2027 a medianoche | La cámara mira al suelo. El papel queda negro. La máquina dibuja igual el sol y la luna nueva, al otro lado de la Tierra |

Se rehacen con `python jayri_litio.py --muestras`.

## Cómo no hacerse trampa

- **Las dos capas nunca se juntan aquí.** Salen en archivos distintos, con las mismas cruces de registro. Las junta la mano.
- **Lo que no se pudo calcular no se dibuja.** Si falta terreno hacia un lado, ese tramo queda en blanco y el acta lo dice.
- **La brújula se corrige.** En La Paz marca unos 10° de más: la declinación es de 10° oeste a fines de 2026. Sin corregirla, el dibujo se correría un sexto del cuadro. El valor sale del Modelo Magnético Mundial 2025, que vale hasta 2029.
- **El acta dice de dónde salió la energía.** En una laptop con Linux lee si está gastando su batería de litio. Si no, repite lo que diga la ficha: "la batería del teléfono, 4 % menos". Si nadie lo anotó, dice que falta.

## Qué tan bien supone

- **Terreno.** El modelo tiene un dato cada 150 m y lima las cumbres: al Illimani le quita 67 m, al Illampu 199. En el papel es una décima de milímetro. Cubre 100 km alrededor de La Paz. Para otro lugar, con red:

```bash
python datos.py descargar -20.46 -66.83 100
```

- **Dibujo.** Una brújula de mano se equivoca en 2° o más, que son 2 mm en el papel. Los alambres, la chapa y los autos la desvían. Conviene leerla lejos de la cámara y comparar con una cumbre conocida.
- **No sabe** de casas, árboles, calles ni nubes.

## Comprobaciones

`python probar_litio.py` tarda unos segundos. Revisa que el Illimani quede a 41 km y 3,6°, la corrección de la brújula, que la óptica sea la del [CAD](../p6/p6.py), 60 tomas al azar sin rótulos encimados, la separación de las capas y la escala del PDF.

**No se comprobó** con una impresora, un plotter ni una toma reales.

## Fuentes

Terreno: [Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) de Tilezen, con datos SRTM de la NASA. Cielo: [PyEphem](https://rhodesmill.org/pyephem/). Campo magnético: [WMM2025](https://www.ncei.noaa.gov/products/world-magnetic-model) con [pygeomag](https://github.com/boxpet/pygeomag). Plotter: [vpype](https://github.com/abey79/vpype).
