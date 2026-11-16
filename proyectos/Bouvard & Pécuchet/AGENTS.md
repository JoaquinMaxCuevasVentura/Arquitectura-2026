# Bouvard & Pécuchet: contexto para agentes (Codex y otros)

Este archivo es para cualquier agente que trabaje en esta carpeta. Léelo entero antes de cambiar algo. El autor es Joaco (Joaquín Max Cuevas Ventura), arquitecto y diseñador gráfico. Escribe en español y espera respuestas en español.

## De qué se trata

Esta carpeta prepara un artículo para la revista *Astrágalo*, número 44, «Bouvard & Pécuchet. Arquitectura y desencanto: de la enciclopedia a la IA». El artículo se llama, por ahora, «Lo posible y lo conveniente. El jardín de Bouvard y Pécuchet, su manual y la respuesta plausible». Estudia el capítulo II de la novela de Flaubert, donde los dos copistas arman un jardín siguiendo *L'Architecte des jardins* de Pierre Boitard (manual Roret). La tesis: el manual advertía seis de las nueve fallas que narra Flaubert, y la copia se quedó con la lista de objetos y dejó las reglas que decían dónde, cuándo y para quién servía cada uno. El artículo lo mide falla por falla, lo dibuja en planta a escala y sigue la cadena de copistas hasta la IA: pide el mismo jardín a modelos generativos para ver qué guarda y qué deja una respuesta plausible. El par central es «lo posible» (los copistas) frente a «lo conveniente» (el manual, el cura).

## Estado (16 de noviembre de 2026)

- El Borrador 0 (`articulo/Borrador 0.md`) tiene unas 7.000 palabras de texto y 660 de referencias. Está escrito salvo el apartado 5 («El quinto copista»), que espera el protocolo limpio con modelos de dos empresas.
- Las láminas (`laminas/`) son borradores de trabajo hechos con programas. Joaco las verifica y las redibuja a mano. Para el envío hay que rehacerlas a 16 × 10 cm como máximo.
- El envío (`envio/`) tiene los tres resúmenes, la declaración de IA, las referencias revisadas, los pies y permisos de figuras, los datos de autor y las dos versiones .docx (con autoría y anónima). Todo es provisional hasta cerrar el apartado 5. **No se envió nada a la revista.**
- Pendientes principales: el protocolo limpio y el apartado 5; la lectura humana de la Tabla 2; cotejar las citas de Dord-Crouslé con el PDF y las cartas que cita Carrico (2019); leer Baridon 1998 y Herschberg Pierrot 1981; recortar §1 y §2 al escribir §5 (el total ronda las 8.950 de 9.000 palabras); completar los datos de autor y la declaración de IA. La lista larga está al final de `analisis/Bitácora de decisiones.md` y en `envio/README.md`.

## Rutas

| Ruta | Qué es |
|---|---|
| `articulo/Borrador 0.md` | El texto del artículo. Es la fuente de todo lo demás. |
| `propuesta.md` | La propuesta completa: hipótesis, método, fuentes, estructura. |
| `analisis/Bitácora de decisiones.md` | Cada prueba, con su criterio escrito antes, lo que salió y lo que se decidió. Leer antes de cambiar una idea. |
| `analisis/concordancias Flaubert-Boitard.md` | Cotejo página por página entre la novela y el manual. |
| `analisis/cruce con la biblioteca.md` | Objeciones y citas de los estudios y de la biblioteca de referencias. |
| `analisis/planta - datos del texto.md` | Datos del jardín que da la novela, para la planta. |
| `analisis/protocolo - consignas.md`, `protocolo - capitulo IV.txt`, `piloto IA - salidas.md` | Protocolo de generación (consignas fijadas, no se cambian después de ver salidas), texto que se pega en la consigna y salidas de los pilotos (no son datos). |
| `analisis/analisis de referencias.md`, `referencias graficas.md` | Cómo argumentan los autores que le gustan a Joaco y referencias gráficas. |
| `analisis/fuentes y accesos.md` | Dónde está cada fuente (Internet Archive, Wikisource, etc.) y cómo se citan sus páginas. |
| `laminas/` | Láminas en SVG, programas en `fuente/` y `README.md` con cómo rehacerlas. `jpg/` tiene una vista de cada lámina. |
| `envio/` | Entregables del envío y `armar_docx.py`, que arma las .docx desde el borrador. |
| `convocatoria/` | Normas de la revista en texto (`normas_texto.txt`), la plantilla oficial y la ficha con que evalúan. |

Las notas del proyecto también tienen una copia en una carpeta compartida que solo ven las sesiones de Claude, con otros nombres (por ejemplo, `Borrador 0 del artículo.md`). El repositorio es la versión de referencia para Codex.

`armar_docx.py` busca la plantilla y las láminas en rutas de esa carpeta. En el repositorio, pásalas como argumentos:

```sh
cd envio
python3 armar_docx.py "../articulo/Borrador 0.md" ../convocatoria/Plantilla_normas_Astragalo_2024_Chicago17.docx ../laminas/jpg docx
```

## Normas de la convocatoria que más pesan

- Cierre: 15 de junio de 2027. Artículos inéditos.
- Entre 5.000 y 9.000 palabras, contando notas y referencias. En español, inglés o portugués.
- Tres resúmenes (ES, EN, PT) de 250 palabras o menos, primero el del idioma del texto, y hasta cinco palabras clave del Tesauro de la UNESCO.
- Citas en Chicago autor-fecha, 17.ª edición. Calibri 10, sin negritas en el texto.
- Diez figuras y tablas como máximo, cada figura de 16 × 10 cm como máximo a 300 ppp, con pie en Calibri 8 (Fig. X, título, autor, año, fuente) e imágenes aparte (`FIG1.jpg`…).
- Dos archivos por la plataforma OJS: uno con autoría y otro completamente anónimo.
- Hay que declarar el uso de IA: qué programa, para qué función y en qué apartados.

El texto completo está en `convocatoria/normas_texto.txt`.

## Reglas de trabajo

1. **Ramas.** Trabaja en una rama propia que empiece con `codex/` (por ejemplo, `codex/bouvard-referencias`), creada desde `claude/project-thread-4fgs48` o desde la rama de Bouvard más reciente que te indique Joaco. No escribas en ramas `claude/*` ni fusiones nada a la rama por defecto. Abre un PR solo si Joaco lo pide, y no lo fusiones.
2. **Nada sale del proyecto.** No envíes nada a la revista ni a la plataforma OJS, no escribas a terceros y no publiques archivos.
3. **Registra tu uso.** La revista obliga a declarar el uso de IA, y el artículo trata justamente de la IA. Cada vez que cambies algo del artículo, del envío o de las láminas, agrega una fila a `envio/Registro de contribuciones de IA.md` con la fecha, el programa y modelo, qué hiciste y en qué apartado o archivo. Ese registro alimenta `envio/Declaración de uso de IA.md`. No cambies la declaración por tu cuenta.
4. **Otro proyecto.** *Cosecha de piedras* y los trabajos del Altiplano son otro proyecto de Joaco, en otro repositorio. No traigas de ahí contenido, ejemplos ni citas. La Propuesta B (piedras de Tiahuanaco) quedó descartada.
5. **Codex no sirve como sujeto del protocolo desde aquí.** Las salidas del apartado 5 tienen que venir de modelos sin acceso a las notas del proyecto. Un agente que lee este repositorio ya conoce la tesis, así que lo que genere no cuenta como dato.
6. **Citas.** Solo citas verificadas contra la fuente, con página. Si no se puede verificar, márcalo en el texto como `[FALTA …]`. No tuerzas una cita para que diga lo que conviene. Si las fuentes no sostienen una afirmación, cambia la afirmación, y anótalo en la bitácora.
7. **Bitácora.** Antes de una prueba, escribe en `analisis/Bitácora de decisiones.md` qué resultado te haría cambiar la idea. Después, qué salió, qué demuestra y qué no, y qué se decide.
8. **Si cambias el título, la numeración de figuras o las referencias del borrador,** revisa que `envio/` siga coincidiendo (pies, resúmenes, `referencias.ris`) y dilo en el mensaje del commit.
9. **Cómo se escribe.** Lenguaje llano, frases cortas, términos técnicos explicados al primer uso, pocos nombres propios. Que suene a alguien que viene de la arquitectura y el diseño gráfico y publica su primer artículo. No copies las fórmulas ni el vocabulario de Cárcamo Pino. No vuelvas a frases que la bitácora ya corrigió (por ejemplo, «el manual era bueno» o «una máquina no puede»).
10. **No subas** PDF con derechos, capturas de obras ajenas (Benedit) ni las hojas del atlas a resolución completa.

## Cómo trabaja Joaco

Avanza en vueltas, no en línea recta: reunir fuentes (de dominio público, con procedencia y dudas a la vista), desarmar, proponer alternativas, ensayar con la prueba más chica que responda una duda, contrastar, decidir (conservar, cambiar, descartar o cambiar la pregunta, con una razón) y consolidar. Un cuadro, una planta o un programa entran solo si resuelven una dificultad concreta: antes de hacerlo, pregúntate qué decisión permitirá tomar. Se puede volver a versiones anteriores: no borres lo que la bitácora menciona.
