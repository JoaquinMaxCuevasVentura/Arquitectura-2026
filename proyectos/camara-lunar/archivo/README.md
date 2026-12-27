# Archivo de Jayri

Todo lo que Jayri fue antes de la [P6.1](../jayri/p6/README.md), del 29 de noviembre al 1 de diciembre de 2026. No se borró nada. Ninguna de estas versiones es la vigente y ninguna se debe imprimir para usarla.

**Las imágenes están en espejo.** El renderizador que se usó hasta el 01-12-2026 invertía izquierda y derecha. Una imagen de esta carpeta y su STEP muestran cámaras opuestas. La excepción es la P6 primera, que ya se hizo con el renderizador corregido.

| Versión | Qué es | Por qué se dejó |
|---|---|---|
| [Concepto metálico](jayri/diseno.md) | La primera imagen de Jayri, con su [modelo](jayri/modelo.py) y su [escena](jayri/jayri.blend) | Estudio de forma, no se fabricaba |
| [P1 a P3](jayri/prototipo/README.md) | El núcleo óptico en CAD, con [planos](jayri/prototipo/planos-P3.pdf), [compras](jayri/prototipo/compras.md) y [qué se corrigió de P1](revision_codex.md) | La P6 se quedó con su óptica y su soporte doblado |
| [P4](jayri/prototipo/archivo_P4/) | El P3 con la plancha sobre un poste | Joaco volvió al P3 |
| [Seis alternativas](jayri/alternativas/README.md) | Borradores de forma en papel y digital, a partir de las [cuatro referencias](jayri/referencias.md) | Eran borradores |
| [L1](jayri/digital/L1_sin_lente/README.md) | Un cuerpo hermano con sensor, sin lente | Era rehacer una cámara digital |
| [Cámara de dos capas](jayri/digital/README.md) | El origen del violeta y del raspado, con software, muestras y cuatro borradores | El software pasó a [`jayri/litio`](../jayri/litio/README.md) |
| [P5](jayri/unica/README.md) | Una sola cámara, con la imprenta de esténcil en la base | Joaco la prefirió sin impresora |
| P5-C, compacta | La revisión de Codex de la P5, copiada de la rama `codex/jayri-p5-compacta` (commit `8c32486`): [cámara](jayri/compacta_codex/jayri/unica/README.md), [revisión](jayri/compacta_codex/jayri/unica/revision_compacta.md) y software | Es la base de volumen de la P6. La rama original sigue intacta |
| [P6 primera](jayri/p6_primera/README.md) | La P5-C sin imprenta ni electrónica | Tenía fallas de óptica, luz y cierre que corrige la P6.1 |
| [Esquema del *shift* en formato horizontal](ensayos/03_esquema_formato_horizontal.svg) | El primer dibujo del ensayo 3, con papel de 80 × 60 | La P6.1 usa el papel parado |
| [Encargo para Codex](encargo_codex.md) | El que se escribió para la P5 | Se cumplió. El vigente está en [`AGENTS.md`](../AGENTS.md) |

## Qué aportó Codex y qué quedó

- **Quedó:** el volumen compacto de la P5-C, la distancia corta entre el estenopo y el centro de gravedad, la idea de subir el estenopo con un tornillo en vez de un pasador, y la costumbre de guardar una huella de cada archivo.
- **No quedó:** la base con impresora, baterías y GNSS, porque Joaco eligió una cámara sin electrónica; y las pruebas que dependían de la hora en que se corrían. De 36 horas distintas, 8 fallaban por falta de terreno hacia el sol o la luna. El software actual dice cuándo le falta terreno.

## Correr lo archivado

Los generadores y las verificaciones siguen funcionando desde aquí, con las rutas ajustadas a esta carpeta.
