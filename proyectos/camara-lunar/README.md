# Jayri

Jayri es una cámara estenopeica para fotografiar arquitectura y paisaje. Su placa frontal sube **10 mm** para incluir más fachada en el encuadre mientras el respaldo permanece vertical.

![Jayri con frente facetado, cráter estenopeico y costilla plegada que deja un vacío lateral](jayri/jayri-frente.jpg)

El frente facetado y la costilla plegada enmarcan un núcleo negro. Un tambor superior eleva el estenopo alojado en un cráter de aluminio, y una palanca corta acciona el obturador junto al cráter. [Ver el diseño formal y funcional](jayri/diseno.md)

## Primer ensayo

El ensayo compara dos fotos de una misma fachada con una hoja de papel por toma. Propone **55 mm** entre lámina y emulsión y **60 × 80 mm** de área útil. Las tomas a 0 y +10 mm permiten evaluar cuánto encuadre se gana y si las esquinas se oscurecen. [Ver el protocolo y la bitácora](ensayo-01.md)

## Caminos de investigación

| Si interesa estudiar… | Prueba que lo pone en evidencia | Referencias para consultar |
| --- | --- | --- |
| El encuadre arquitectónico | Hacer dos tomas de la misma fachada con el respaldo vertical y el estenopo a dos alturas. Es el primer ensayo. | [PiCa135, estenopeica con desplazamiento](https://www.printables.com/model/168683-pica135-a-pinhole-camera-with-shift-capabilities) · [pinhole612, caja de MDF](https://github.com/nicolas-t/pinhole612) · [huffeeCamera, arrastre 120 para una etapa posterior](https://github.com/huffeec/huffeeCamera) |
| La huella de la mano en la abertura | Comparar dos máscaras artesanales con un sensor y medir la respuesta a un punto luminoso (PSF) de cada montaje. Luego comparar la captura y las reconstrucciones obtenidas con ambas calibraciones. | [LenslessPiCam, calibración y reconstrucción](https://github.com/LCAV/LenslessPiCam) · [ESP32 Pinhole Camera, captura digital de referencia con estenopo simple](https://github.com/dehne/ESP32-Pinhole-Camera) |
| El paso del tiempo en un lugar | Elegir entre una cámara fija para acumular luz durante un periodo largo y un escáner que registra cada línea en un momento distinto. La primera acumula trayectorias. El segundo transforma el movimiento en deformaciones espaciales. | [CompressorCam, solarigrafía digital](https://github.com/volzotan/CompressorCam) · [pi-scanography, control de un escáner USB](https://github.com/ScriptAutomate/pi-scanography) |

MUNA es un antecedente. El ensayo de Jayri dará una base para decidir qué otras formas de registrar la luz y el tiempo vale la pena desarrollar.
