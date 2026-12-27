---
name: jayri-pinhole-optics
description: Recalcular abertura, número f, cobertura, coseno a la cuarta y recorte de la bocina de la cámara Jayri (P6) tras cambiar una cota o evaluar una altura del shift.
---

# Óptica del estenopo de Jayri

Desde la carpeta de la cámara ejecutar con Python 3:

```bash
python .agents/skills/jayri-pinhole-optics/scripts/optica.py --altura 0 2.5 5 7.5 10
```

Para una pieza fabricada usar `--distancia 54.9 --diametro 0.32` con las medidas reales. El parámetro de longitud de onda se expresa en nm y se puede modificar con `--onda-nm`. La altura del *shift* varía en Y, de 0 a 10 mm.

El programa lee las cotas de `jayri/p6/p6.py`, así que no hay que copiarlas. Evalúa el criterio de Mielenz (1,844 por la raíz de longitud de onda por distancia, a 450 nm porque el papel ve el azul), el campo, el círculo necesario para cubrir el formato y la luz relativa en la esquina más alejada. El margen de la bocina es la separación entre el haz extremo y sus dos bordes, en la garganta y en la boca. Un margen negativo es recorte. La cámara completa, con cada pieza en su lugar, se prueba con `python jayri/p6/verificar_p6.py`.

Para aceptar la pieza, medir el agujero en dos direcciones, el espesor de la lámina y la distancia a la emulsión. Fotografiar una superficie uniforme en ambas alturas. El espesor y la rebaba de la lámina, las reflexiones y la respuesta del papel pueden cambiar la caída observada. [Criterio óptico de Mielenz](https://www.nist.gov/publications/diffraction-limit-lensless-imaging)
