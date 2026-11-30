---
name: jayri-psf-bench
description: Adquirir y analizar series RAW Bayer de la PSF de una máscara física en la bancada F de Jayri, comparar centro y esquina y medir la repetibilidad de tres remontajes.
---

# Calibración del portamáscaras F

Registrar ID y cara de la placa, orientación del chaflán, cámara, pitch nativo, distancia real máscara–fotositos, fuente, exposición y ganancia. El componente F define la interfaz de la placa. Medir la cámara concreta antes de decidir el espaciador. La montura de la HQ estándar puede impedir alcanzar 2 mm. El vidrio protector necesita espacio libre.

1. Fijar tres apoyos y las dos espigas. Montar una fuente puntual estable (p. ej., LED verde tras agujero de 0,10 mm a 1 m). A 2 mm proyecta unos 0,2 µm adicionales. Una fuente de 0,5° como la Luna proyecta unos 17,5 µm.
2. Tomar ocho cuadros RAW del punto y ocho oscuros con idéntico tiempo, ganancia y temperatura. Conservar los archivos y la metainformación. Repetir para el centro y una dirección de esquina con el mismo portador. Usar una ROI suficientemente amplia para incluir toda la huella y un borde oscuro. Repetir después de tres desmontajes. Registrar cada ROI en coordenadas nativas.
3. Con Python, NumPy, SciPy y rawpy, ejecutar por serie (el ejemplo usa dos cuadros abreviados):

```bash
python .agents/skills/jayri-psf-bench/scripts/psf.py --punto p01.dng p02.dng --oscuro d01.dng d02.dng --roi 128 128 2048 2048 --fase 0 1 --pixel-um 1.55 --salida centro_01
```

La herramienta conserva una sola fase Bayer, promedia repeticiones y resta el oscuro antes de estimar el fondo. Rechaza la saturación. Devuelve la energía normalizada en NPZ y un JSON con centroide, diámetro proyectado X/Y del lóbulo conectado a media altura, radios de energía al 50/80 % y relación de ejes RMS. El muestreo de la fase es dos veces el pitch nativo. Multiplicar el centroide por dos, añadir la fase y el origen de la ROI para comparar posiciones absolutas. El umbral de tres sigmas reduce el sesgo del ruido y puede recortar colas débiles. Ensanchar la ROI y repetir para comprobar estabilidad.

Opcionalmente añadir `--mascara dibujo.csv --distancia-mm 2 --onda-nm 550`. Cada fila del CSV contiene centro X, centro Y y diámetro en mm, sin encabezado. Usar +Y hacia abajo, el centro de la ROI como origen y el mismo registro para dibujo y medición. El cálculo propaga el campo de una máscara de amplitud por Fresnel, integra las muestras y compara ambas PSF por distancia de variación total en la misma rejilla. Supone fuente puntual monocromática, incidencia normal y agujeros circulares en placa delgada. Para un difusor de cinta hace falta su transmisión compleja o una PSF medida. Para atribuir asimetría al espesor hay que ensayar ambas orientaciones con igual iluminación.

Comparar cambios de centroide, radio al 80 % y reconstrucción al retirar la placa. Como objetivos iniciales, buscar repetibilidad de 1 muestra en el plano de análisis y variación de r80 inferior al 10 %. En máscara dispersa el ancho del lóbulo principal y el diámetro de la huella completa responden preguntas distintas. Calcular PSNR de una escena únicamente cuando se disponga de una referencia independiente y una alineación común.

Para comprobar el lector sin una cámara, instalar también `tifffile` y ejecutar `python .agents/skills/jayri-psf-bench/scripts/prueba_dng.py`. El ensayo crea un DNG Bayer sintético, recupera el centro de un punto conocido, comprueba normalización y rechazo de saturación, y limpia sus archivos temporales.
