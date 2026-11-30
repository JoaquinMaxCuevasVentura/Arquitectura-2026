# Encargo para Codex

Texto para pegar en Codex (30-11-2026):

> Trabaja en el proyecto Jayri (`proyectos/camara-lunar/` del repositorio Arquitectura-2026), en una rama propia creada desde `claude/dazzling-bohr-1bb58z`, y no fusiones a la rama principal.
>
> Antes de proponer nada, lee `AGENTS.md`, `concepto/marco.md`, `concepto/interacciones.md`, `jayri/unica/README.md`, `jayri/digital/README.md`, `investigacion/herramientas_litio.md` y `ensayos/06_esgrafiado/README.md`. `jayri/unica/README.md` describe la cámara única P5: un negativo de plata por estenopo, la propuesta de la máquina impresa en una tira punteada violeta a escala 1:1, y la mano que raspa.
>
> Tu encargo es sumar, no rehacer, en tres frentes:
>
> 1. **Diseño de la P5:**
>    - reducir su tamaño (hoy 134 × 186 × 104 mm);
>    - resolver el *shift* por pomo, con husillo o excéntrica y tolerancias imprimibles en FDM (≥ 0,2–0,3 mm);
>    - mejorar la ergonomía y la carga a oscuras por la puerta trasera;
>    - proponer el CMF y una lectura de la versión metálica.
> 2. **Funcionalidad:**
>    - el sensor Hall de la tapa, que marca el inicio y el fin de la exposición;
>    - el pomo del alcance;
>    - la lectura real del MLX90640;
>    - la carga de litio de cada toma, medida con el INA219 y escrita en el acta;
>    - la energía de la imprenta.
> 3. **Una propuesta completa para prescindir de la impresora térmica o del papel de esténcil.** Puede ser una matricial con cinta violeta, una perforación con solenoide, una cámara lúcida con pantalla y vidrio a 45°, un sello u otra tuya. Compárala con la P5 en costo en bolivianos, tamaño, consumo, consumibles y gesto de la mano.
>
> Respeta las reglas del proyecto:
> - la capa hallada y la propuesta nunca se mezclan en el software;
> - la propuesta va en punteado violeta;
> - lo que no se pudo calcular no se dibuja;
> - toda captura se identifica como simulación, dato de terceros o medición;
> - no subas fotos de referencia ni notas del seminario, porque el repositorio es público;
> - verifica que existan los repositorios y productos que cites, y anota su licencia.
>
> Entrega el código en CadQuery y Python junto al existente (`jayri/unica/unica.py`, `jayri/unica/verificar_unica.py` y `jayri/digital/software/`). Las verificaciones tienen que seguir pasando: `python verificar_unica.py`, desde `jayri/unica/`, y `python probar_litio.py`, desde `jayri/digital/software/`. Haz los renders con `jayri/alternativas/render_alternativas.py`. Suma un documento en castellano claro que diga qué cambiaste, por qué, qué verificaste y qué queda sin probar.
