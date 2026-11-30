# Cámara lunar

Proyecto de diseño de una cámara para fotografiar arquitectura y paisaje. El primer prototipo explora cuánto cambia el encuadre de una fachada al subir el estenopo mientras el respaldo permanece vertical. La investigación del tiempo de exposición y de las huellas que deja el material de la abertura puede continuar a partir de esa primera imagen.

**Phaxsi** es el nombre de trabajo propuesto. La forma final, el medio de captura y el nombre siguen abiertos. MUNA es un antecedente del proyecto.

![Esquema conceptual del frente y corte óptico con dos posiciones del estenopo](esquema-01.svg)

## Dirección de diseño

- **Cuerpo horizontal con dos juntas legibles.** La caja compacta y las superficies metálicas de las referencias inspiran un frente desmontable y una tapa posterior plana. El primer cuerpo se puede hacer en MDF de 3 mm con refuerzos en las uniones. El acabado exterior de aluminio cepillado se puede probar una vez resuelto el sellado.
- **Una pieza circular que se pueda manipular.** Las referencias de cámaras de metal sugieren un portaplaca circular para sujetar la lámina perforada. El ensayo usa una tapa opaca como obturador y dos posiciones fijas del mismo cartucho. Un bisel corto puede proteger la lámina si deja pasar los rayos oblicuos.
- **Controles que se lean al tacto.** El pedal de las referencias sugiere un mando saliente y una marca de posición. Una textura localizada puede ayudar al agarre. Las uniones del prototipo serán opacas y solapadas.

## Tres nombres posibles

| Nombre | Sentido |
| --- | --- |
| **Phaxsi** | «Luna» y «mes» en aymara. Une el motivo lunar con la duración de la toma. [Consejo Educativo Aymara, *Semillero de palabras*, p. 31](https://www.lapaz.bo/wp-content/uploads/2025/01/Semillero-de-palabras-Glosario-pedagogico-Aymara-Castellano-Castellano-Aymara.pdf) |
| **Killa** | «Luna» y «mes» en quechua. Es la opción más breve para grabar en el cuerpo. [*Diccionario bilingüe quechua–castellano de Bolivia*, entrada «killa»](https://www.illaa.org/pirwa/diccionarios/DicQuechuaBolivia.pdf) |
| **Lunaporo** | Neologismo de «luna» y «poro». Nombra la apertura diminuta por la que entra la luz. |

## Qué construir primero

Una caja de prueba con un estenopo intercambiable entre dos frentes y una hoja de papel fotográfico blanco y negro por toma. El papel permite comparar dos encuadres sin construir todavía un arrastre de película. El ensayo propone **55 mm** entre lámina y papel, **80 × 60 mm** de área útil y un desplazamiento vertical de **10 mm**. Son cotas de partida para medir en el prototipo. [Geometría, materiales y protocolo del ensayo](ensayo-01.md)

## Caminos de investigación

| Si interesa estudiar… | Prueba que lo pone en evidencia | Referencias para consultar |
| --- | --- | --- |
| El encuadre arquitectónico | Hacer dos tomas de la misma fachada con el respaldo vertical y el estenopo a dos alturas. Es el primer ensayo. | [PiCa135, estenopeica con desplazamiento](https://www.printables.com/model/168683-pica135-a-pinhole-camera-with-shift-capabilities) · [pinhole612, caja de MDF](https://github.com/nicolas-t/pinhole612) · [huffeeCamera, arrastre 120 para una etapa posterior](https://github.com/huffeec/huffeeCamera) |
| La huella de la mano en la abertura | Comparar dos máscaras artesanales con un sensor y medir la respuesta a un punto luminoso (PSF) de cada montaje. Luego comparar la captura y las reconstrucciones obtenidas con ambas calibraciones. | [LenslessPiCam, calibración y reconstrucción](https://github.com/LCAV/LenslessPiCam) · [ESP32 Pinhole Camera, captura digital de referencia con estenopo simple](https://github.com/dehne/ESP32-Pinhole-Camera) |
| El paso del tiempo en un lugar | Elegir entre una cámara fija para acumular luz durante un periodo largo y un escáner que registra cada línea en un momento distinto. La primera acumula trayectorias. El segundo transforma el movimiento en deformaciones espaciales. | [CompressorCam, solarigrafía digital](https://github.com/volzotan/CompressorCam) · [pi-scanography, control de un escáner USB](https://github.com/ScriptAutomate/pi-scanography) |

Después del ensayo, las imágenes dirán si conviene desarrollar un desplazamiento continuo, conservar dos posiciones fijas o concentrar el proyecto en otro modo de captura.
