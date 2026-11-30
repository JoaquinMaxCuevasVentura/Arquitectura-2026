---
name: jayri-pinhole-optics
description: Recalcular abertura, número f, cobertura, coseno a la cuarta y recorte geométrico del cráter de la cámara Jayri P1 tras cambiar una cota o evaluar una posición de la corredera.
---

# Óptica del estenopo de Jayri

Desde la carpeta de la cámara ejecutar con Python 3:

```bash
python .agents/skills/jayri-pinhole-optics/scripts/optica.py --altura 0 2.5 5 7.5 10
```

Para una pieza fabricada usar `--distancia 54.9 --diametro 0.32` con las medidas reales. El parámetro de longitud de onda se expresa en nm y se puede modificar con `--onda-nm`. La posición de la corredera varía en Y.

El programa lee la geometría nominal común con el CAD. Evalúa el criterio de Mielenz (1,844 por la raíz de longitud de onda por distancia), el campo en el espacio de la escena, el diámetro circular requerido para inscribir todo el formato y la iluminación relativa ideal en la esquina más alejada. El margen radial mínimo es la separación entre el haz extremo y las dos secciones límite del cráter cónico. Un margen negativo señala recorte. El apoyo, la guía y la hoja se prueban por intersección en `jayri/prototipo/verificar.py`.

Para aceptar la pieza, medir el agujero en dos direcciones, el espesor de la lámina y la distancia a la emulsión. Fotografiar una superficie uniforme en ambas alturas. El espesor y la rebaba de la lámina, las reflexiones y la respuesta del papel pueden cambiar la caída observada. [Criterio óptico de Mielenz](https://www.nist.gov/publications/diffraction-limit-lensless-imaging)
