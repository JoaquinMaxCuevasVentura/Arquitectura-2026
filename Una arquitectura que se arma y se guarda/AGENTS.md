# Instrucciones para agentes (Codex y otros)

## Contexto

Este proyecto prepara un artículo de Joaquin Max Cuevas Ventura para la *Revista De Arquitectura* (Universidad de Chile), n.º 52, «Intervención en arquitectura y urbanismo + temática libre». El cierre es el 15 de enero de 2027 y el envío está previsto para el 12 de enero. El artículo estudia como arquitectura los puestos de venta de La Paz que se arman cada mañana y se guardan cada noche.

**La tesis es una sola hipótesis con cinco partes (H1 a H5):** la forma del puesto está en el orden de sus operaciones más que en su objeto. Ese orden reúne decisiones constructivas que se aprenden haciendo, y una intervención que fija la forma sin leer la secuencia puede conservar el objeto y perder la arquitectura. Las partes y sus umbrales están en `analisis/02`; las secciones 10 y 11 tienen las últimas decisiones y las propuestas pendientes.

El trabajo de campo (tres puestos, varios ciclos completos) **todavía no se ha hecho**. Por eso el borrador tiene marcas [CAMPO], [VERIFICAR] y [DOCUMENTAR].

## Rutas

| Ruta | Qué es |
|---|---|
| `LEEME.md` | Índice del proyecto y decisiones pendientes del autor. Leer primero |
| `analisis/01_convocatoria_RA52.md` | Bases de la convocatoria y calendario |
| `analisis/02_pregunta_tesis_y_contrastes.md` | **Archivo central:** pregunta, hipótesis, umbrales, contrastes y control de la expansión |
| `analisis/03_estado_del_arte_y_fuentes.md` | Fuentes con su marca: [V] verificada, [E] existe, [P] pendiente |
| `analisis/04_referencias_desarmadas_y_laminas.md` | Referencias desarmadas y reglas de notación de las láminas |
| `analisis/05_carcamo_toro_henao_y_donde_leer.md` | Referentes de escritura y dónde leer cada libro |
| `analisis/06_tesis_mit_y_risd.md` | Tesis del MIT y de RISD revisadas, y lo que cambian del argumento |
| `articulo/borrador_v0.md` | El borrador del artículo, con referencias |
| `campo/protocolo.md`, `campo/ficha_de_ciclo.md` | Protocolo y plantilla de campo |
| `campo/registro_de_operaciones.csv` | Registro de operaciones (vacío hasta el campo) |
| `campo/comparar_ciclos.py` | Compara ciclos y da el veredicto de H1: `python3 campo/comparar_ciclos.py` |
| `campo/imprimibles/generar_imprimibles.py` | Genera las hojas de campo en PDF (necesita Chromium) |
| `taxonomia/` | Taxonomía visual: `catalogo.json`, tres tableros y `generar_tableros.py` |

## Reglas

1. **No se inventan citas, páginas, fuentes ni identificadores.** Toda cita textual se coteja con la fuente y lleva autor, año y página. Una fuente [E] o [P] no se cita textualmente. Lo que se verifique se anota en `analisis/03`.
2. **El autor decide** la pregunta, la tesis, las interpretaciones, el título, el epígrafe y la revista. El agente propone y explica; no cambia la tesis ni los umbrales por su cuenta.
3. **Los archivos de `analisis/` son registro:** no se reescribe lo anterior; se agrega una sección fechada al final.
4. **El repositorio es público.** No se suben fotos de campo, conversaciones, nombres ni datos que identifiquen a una persona (van a `campo/privado/`, que Git ignora). Tampoco PDF con derechos de autor.
5. **Control de la expansión.** Antes de agregar algo, responder: «¿qué decisión podré tomar después de hacer esto?». El núcleo de referencias tiene un techo de unas diecinueve obras: lo que entra reemplaza a algo.
6. **Estilo:** castellano llano, comillas latinas «», citas con autor, año y página, párrafos cortos.
7. **Commits en castellano**, con mensajes que digan qué cambió y por qué. Si un agente redacta texto del artículo, se anota en la declaración de uso de IA del borrador.
