# Ensayo 2: la ruta sin lente, en la computadora

Antes de comprar el sensor, este ensayo prueba dos cosas de la ruta 1 (el tamiz de aluminio):

- **2a.** Si el proceso de reconstrucción funciona en una computadora común, y qué aspecto tiene la imagen.
- **2b.** Si la idea central de la ruta se sostiene: que una placa perforada a mano solo se revela con su propia huella de luz y no con la del dibujo.

Fecha: 29-11-2026. El reconstructor ([`admm.py`](admm.py)) es una implementación propia en numpy del método ADMM con variación total de Antipa et al. (*DiffuserCam*, Optica, 2018). No usa el código de LenslessPiCam, así que el proyecto no queda sujeto a su licencia AGPL.

## 2a. Una toma real con cinta adhesiva

![Huella de la cinta, toma cruda y reconstrucción](resultados/tapecam_lamina.png)

**Datos.** Se usaron la huella de luz (PSF) de un trozo de cinta adhesiva y una toma cruda de un emoji de "pulgar arriba" mostrado en una pantalla. Las dos imágenes se tomaron con el sensor Raspberry Pi HQ y vienen del repositorio [LCAV/LenslessPiCam](https://github.com/LCAV/LenslessPiCam) (EPFL), en `data/psf/tape_rgb.png` y `data/raw_data/thumbs_up_rgb.png`. Son PNG de 16 bits a 4056 × 3040 px. El proxy de esta sesión bloquea Hugging Face, así que se usó la copia que está en GitHub.

**Proceso.** La imagen se redujo 4 veces, a 1014 × 760 px, y se hicieron 100 iteraciones por canal de color. Tardó unos 2 minutos en una CPU de 4 núcleos, sin tarjeta gráfica.

**Qué se ve.**

- **La huella de la cinta** es una red de cáusticas: las arrugas del adhesivo desvían la luz y la concentran en líneas, como el fondo de una piscina.
- **Lo que registra el sensor** es un rectángulo blanco y lechoso. No se reconoce nada.
- **La reconstrucción** recupera el pulgar con su color, el recuadro blanco y hasta el destello del dibujo. El resto del campo queda oscuro, con un tramado de artefactos en cruz.
- **La resolución es baja:** el recuadro con el pulgar ocupa unos 93 × 114 px de una imagen de 1014 × 760.

**Conclusión.** El camino del software funciona en una computadora común. La estética es la de una imagen blanda que aparece desde un fondo con grano de cálculo.

## 2b. El error de la mano (simulación)

![Simulación del error de la mano](resultados/error_de_mano.png)

**Montaje simulado.**

- **Placa:** 24 agujeros de 0,15 mm, perforados con aguja en papel aluminio y repartidos al azar dentro de un círculo de 3 mm.
- **Sensor:** a 2 mm de la placa, del tamaño del Raspberry Pi HQ y reducido 8 veces, de modo que cada píxel mide 12,4 µm.
- **Escena:** una fachada con ventanas delante de un nevado de tres cumbres, en grises.
- **Ruido:** 1%.

La escena se "fotografía" con la PSF de la placa real y se reconstruye de dos maneras: con la PSF del dibujo y con la PSF de la placa. Se repite variando el error de posición de cada agujero. Hay además un caso de **mano real**: 50 µm de error, diámetros entre −25% y +30%, agujeros rasgados de hasta un 35%, un agujero que no atravesó y un pinchazo de más.

| Error de posición de cada agujero | Con la PSF del dibujo | Con la PSF medida |
|---|---|---|
| 0 µm | 16,1 dB | 16,1 dB |
| 6 µm (medio píxel) | 15,9 dB | 16,2 dB |
| 12 µm (un píxel) | 15,8 dB | 16,3 dB |
| 25 µm | 13,9 dB | 16,4 dB |
| 50 µm | 13,5 dB | 15,6 dB |
| 100 µm | 10,9 dB | 16,3 dB |
| 200 µm | 9,9 dB | 16,5 dB |
| **Mano real** | **11,7 dB** | **16,5 dB** |

Los dB son PSNR, una medida de parecido con la escena: más es mejor, y 3 dB menos equivale a duplicar el error. Los valores están en [`resultados/error_de_mano.csv`](resultados/error_de_mano.csv).

**Lectura.**

1. **La idea de la ruta se sostiene.** Hasta un píxel de error (12 µm) da igual qué PSF se use. Desde dos píxeles (25 µm), la reconstrucción con el dibujo empieza a degradarse; entre 100 y 200 µm pierde 5–6 dB. Una perforación a mano siguiendo una plantilla difícilmente baja de 50–100 µm de error, aproximadamente el grosor de un cabello. Esa cifra es un supuesto de este ensayo, no una medición. Si se cumple, **la máquina nunca puede ver con el dibujo: cada placa necesita su propia calibración**.
2. **La imagen no desaparece: se descompone.** Con la PSF del dibujo, la grilla de ventanas sobrevive, porque es repetitiva y contrastada. El cielo y el nevado, que son superficies continuas, se deshacen en manchas. La máquina que no conoce la mano no borra la imagen: la desarma por partes, y no en cualquier orden.
3. **Incluso con la PSF correcta la imagen es blanda,** de unos 16 dB. Es propio de la cámara sin lente y es parte del material.

**Límites de la simulación.** Solo modela la sombra de los agujeros. La difracción es menor que un píxel a 2 mm, así que la aproximación vale. La escena está lejos y en grises, y hay un único nivel de ruido. No incluye arrugas del aluminio, placa inclinada respecto del sensor ni la respuesta no lineal del sensor. La prueba de verdad es con la placa real.

## Implicación de diseño: calibrar con la luna llena

Si cada placa necesita su propia PSF, hay que fotografiar un punto de luz a través de ella. **La luna llena sirve como ese punto.**

- **Es casi un punto.** La luna mide unos 0,5° en el cielo. Con la placa a 2 mm del sensor, su imagen mide **18 µm, alrededor de 1,5 píxeles**, mucho menos que cada agujero de 150 µm. A 5 mm de separación mide 45 µm (3,7 px), y todavía se puede usar.
- **Tiene luz suficiente.** Cada agujero trabaja a f/13. Según la regla "Looney 11" (f/11 y 1/ISO segundos para la luna llena), la exposición es de **alrededor de 1/70 s a ISO 100**. Conviene que la luna sea la única luz de la toma: de noche y sin farolas en el campo.
- **Próximas lunas llenas,** en hora de Bolivia: 23-12-2026 a las 21:28, 22-01-2027 a las 08:17 (la noche útil es la del 21 al 22) y 20-02-2027 a las 19:23.

Esto cierra el concepto: la cámara (*jayri*, la luna que no se ve) aprende a ver con la luna llena (*urt'a*). Cada placa se calibra una noche de luna llena, y su firma queda fechada por ese ciclo.

## Cómo repetirlo

Hace falta Python 3 con `numpy`, `pillow` y `matplotlib`. Para 2a también hace falta `opencv-python-headless`, que lee PNG de 16 bits.

```bash
pip install numpy pillow matplotlib opencv-python-headless
```

```bash
python simular_error_de_mano.py
```

```bash
python reconstruir_tapecam.py RUTA/tape_rgb.png RUTA/thumbs_up_rgb.png 4
```

La simulación tarda unos 3 minutos y la reconstrucción unos 2, en una CPU de 4 núcleos. Las salidas se guardan en `resultados/`.

**Fuente de los datos de 2a:** LCAV/LenslessPiCam (EPFL), repositorio con licencia AGPL-3.0. Las imágenes de `resultados/tapecam_*` derivan de esos datos. Si se publican, hay que citar la fuente.
