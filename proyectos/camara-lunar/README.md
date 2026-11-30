# Jayri

Jayri es una cámara de papel para fotografiar arquitectura con el respaldo vertical. La placa que lleva el estenopo sube 10 mm para incluir más fachada. Su costilla lateral quebrada y el cráter cóncavo trasladan las referencias formales a piezas que se pueden fabricar y accionar.

![Jayri P1 con el cráter elevado y el obturador abierto](jayri/prototipo/P1.jpg)

| Para trabajar en Jayri | Archivo |
| --- | --- |
| Comprender el diseño, montar la cámara y probarla | [Auditoría y guía de taller P1](jayri/prototipo/README.md) |
| Imprimir, cortar juntas o cotizar | [Planos A4](jayri/prototipo/planos-P1.pdf) · [STEP, STL y DXF](jayri/prototipo/fabricacion.zip) · [Materiales y proveedores en La Paz](jayri/prototipo/compras.md) |
| Revisar forma, proporción y movimiento | [Volumen en gris](jayri/prototipo/volumen.jpg) · [Blender editable derivado del STEP](jayri/prototipo/P1.blend) · [Concepto de la versión metálica](jayri/diseno.md) |
| Ejecutar el ensayo de fachada | [Protocolo y bitácora](ensayo-01.md) |
| Configurar Codex y reproducir las salidas | [Entorno de Jayri](entorno.md) · [Criterios del proyecto](AGENTS.md) |

## Caminos de investigación

| Si interesa estudiar… | Prueba que lo pone en evidencia | Referencias para consultar |
| --- | --- | --- |
| El encuadre arquitectónico | Hacer dos tomas de la misma fachada con el respaldo vertical y el estenopo a dos alturas. Es el primer ensayo. | [PiCa135, estenopeica con desplazamiento](https://www.printables.com/model/168683-pica135-a-pinhole-camera-with-shift-capabilities) · [pinhole612, caja de MDF](https://github.com/nicolas-t/pinhole612) · [huffeeCamera, arrastre 120 para una etapa posterior](https://github.com/huffeec/huffeeCamera) |
| La huella de la mano en la abertura | Comparar dos máscaras artesanales con un sensor y medir la respuesta a un punto luminoso (PSF) de cada montaje. Luego comparar la captura y las reconstrucciones obtenidas con ambas calibraciones. | [LenslessPiCam, calibración y reconstrucción](https://github.com/LCAV/LenslessPiCam) · [ESP32 Pinhole Camera, captura digital de referencia con estenopo simple](https://github.com/dehne/ESP32-Pinhole-Camera) |
| El paso del tiempo en un lugar | Elegir entre una cámara fija para acumular luz durante un periodo largo y un escáner que registra cada línea en un momento distinto. La primera acumula trayectorias. El segundo transforma el movimiento en deformaciones espaciales. | [CompressorCam, solarigrafía digital](https://github.com/volzotan/CompressorCam) · [pi-scanography, control de un escáner USB](https://github.com/ScriptAutomate/pi-scanography) |

MUNA es un antecedente. El ensayo de Jayri dará una base para decidir qué otras formas de registrar la luz y el tiempo vale la pena desarrollar.
