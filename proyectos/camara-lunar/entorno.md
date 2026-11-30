# Entorno de Jayri

Abrir `proyectos/camara-lunar` como proyecto en Codex. [AGENTS.md](AGENTS.md) fija ejes, piezas, revisiones y criterios de evidencia. Las skills pertenecen a esta cámara. La primera maqueta Blender y su generador se conservan como estudio histórico de la versión metálica.

## Skills del proyecto

Las dos guías propias y sus scripts viajan en Git. Después de clonar, este comando de Python 3 con Git instala las otras 24 en la carpeta de Jayri. El instalador usa revisiones fijas y conserva los scripts, referencias y licencias en sus respectivos repositorios. Se puede repetir conservando las copias previas. En Windows, usar Git/WSL o habilitar la creación de enlaces simbólicos para la cuenta del proyecto.

```bash
python .agents/instalar.py
```

| Uso | Módulos |
| --- | --- |
| Forma, uso y CMF de producto físico | `product-designer`, `industrial-product-design-gbt` |
| CAD, fabricación y planos | `cad`, `dxf`, `dfm`, `engineering-drawing`, `step-parts`, `print3d`, `render` |
| Taller y optomecánica | `tolerance-stackup`, `drawing-gdt-review`, `agentscad-fdm-dfam`, `dfm-review`, `material-selection`, `linkage-synthesis`, `design-review-package`, `3d-printing`, `lab-hardware-cad` |
| Blender | `blender-assembly`, `blender-modeling`, `blender-materials`, `blender-lighting`, `blender-rendering`, `blender-pro-workflow` |
| Óptica y datos de Jayri | [jayri-pinhole-optics](.agents/skills/jayri-pinhole-optics/SKILL.md) · [jayri-psf-bench](.agents/skills/jayri-psf-bench/SKILL.md) |

En una sesión que abra esta carpeta, las invocaciones son, por ejemplo, `$jayri-pinhole-optics` o `$tolerance-stackup`. Para text-to-cad se fijaron dos revisiones. Una conserva los módulos individuales de DXF, DFM y piezas estándar; la otra aporta impresión y render. El generador P1 se mantiene en CadQuery/OpenCascade. Los módulos de build123d sirven también para estudiar posibles variantes sin duplicar los parámetros de P1. [Revisiones y rutas instaladas](.agents/fuentes.json)

## CAD, planos y Blender

Con Blender 4.3 en PATH y Python 3.12, crear un entorno virtual y, después de activarlo, instalar las dependencias. En Windows nativo la activación de PowerShell es `.venv\Scripts\Activate.ps1`. En Linux/WSL es `source .venv/bin/activate`.

```bash
python -m venv .venv
# Activar el entorno y continuar en esta carpeta.
python -m pip install "cadquery==2.7.0" "reportlab==4.4.9" "pypdf>=6,<7" ezdxf
python jayri/prototipo/reconstruir.py
python jayri/prototipo/comprobar_entrega.py
```

La regeneración comprueba 15 estados de las piezas y el paso de la luz. Exporta el STEP montado y los STL de fabricación. Reabre ese STEP, tesela cada componente ya colocado y pasa a Blender usando mm → m. La vista en gris, el acabado propuesto y la maqueta editable comparten posición de cámara. Las secciones del PDF se extraen del modelo paramétrico. El manifiesto contiene las huellas SHA-256 de archivos y fuentes para detectar revisiones mezcladas. Los exportadores pueden incluir fecha o metadatos de sesión. Una regeneración equivalente puede tener otras huellas.

## Conexión interactiva

La configuración local de Codex ejecuta `mcp-for-blender==2.4.0` con `uvx` y tiempo de herramienta de 600 s. La instalación local incluye el complemento de Blender en `.agents/fuentes/ahujasid/mcp-for-blender/addon.py`. En la computadora de trabajo, abrir Blender con interfaz, instalar ese archivo desde las preferencias de complementos, habilitarlo y pulsar **Start MCP Server** en el panel lateral. Abrir la carpeta de Jayri como proyecto de confianza en Codex. En este entorno se abrió el archivo P1.blend con Blender 4.3.2 y se consultó la lista de objetos por MCP 2.4.0. Respondió con las siete piezas A–E, G y H además del estudio. La conexión estándar usa localhost y el puerto 9876 dentro del mismo sistema. Para una configuración Windows/WSL dividida, comprobar primero la conectividad del puerto desde WSL. [Configuración local](.codex/config.toml) · [Documentación del complemento](https://github.com/ahujasid/mcp-for-blender#starting-the-connection)

Los scripts ópticos se ejecutan sin el visor. El análisis de RAW utiliza `numpy`, `scipy` y `rawpy==0.26.1`. La prueba de integración de la rutina RAW se hizo con un mosaico DNG sintético de centro, negro y saturación conocidos.

## Regenerar sin Blender instalado

En una máquina sin Blender, o sin acceso a blender.org, el mismo Blender 4.3 se instala desde PyPI como módulo de Python. Requiere Python 3.11:

```bash
python3.11 -m venv .venv311
```

```bash
.venv311/bin/pip install "bpy==4.3.0" "numpy<2"
```

`reconstruir.py` llama al ejecutable `blender`. Basta con poner en el `PATH` un script llamado `blender` que tome el argumento de `--python` y lo ejecute con `.venv311/bin/python script.py -- argumentos`. Así se regeneraron las revisiones P2 y P3 el 30-11-2026: CAD, verificación, STEP y STL, los renders, el `.blend` y las seis láminas.
