# Entorno

## Lo que hace falta

| Para | Python | Paquetes |
|---|---|---|
| La capa violeta | 3.10 o más | `numpy pillow ephem pygeomag reportlab vpype` |
| La cámara (CAD) | 3.10 a 3.13 | `cadquery==2.7.0` |
| Los PDF | Lo anterior, más Chromium | `pypdf playwright` |
| Las imágenes | Blender 4.3, o Python 3.11 con `bpy==4.3.0` y `numpy<2` | |

```bash
python -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install numpy pillow ephem pygeomag reportlab vpype "cadquery==2.7.0" pypdf playwright
```

En Windows, la segunda línea es `.venv\Scripts\Activate.ps1`.

**Sin Blender instalado,** se puede usar como módulo: `pip install "bpy==4.3.0" "numpy<2"` en un entorno de Python 3.11, y correr `python render.py -- carpeta_stl salida`.

## Codex

Abrir `proyectos/camara-lunar` como proyecto. [`AGENTS.md`](AGENTS.md) trae el encargo y las reglas. Hay dos habilidades propias en `.agents/skills/`:

- [`jayri-pinhole-optics`](.agents/skills/jayri-pinhole-optics/SKILL.md): número f, campo, caída de luz y recorte, leyendo las cotas de la P6.1.
- [`jayri-psf-bench`](.agents/skills/jayri-psf-bench/SKILL.md): medir la huella de una placa sin lente. Es para la ruta del ensayo 2.

`python .agents/instalar.py` agrega 24 habilidades de terceros, con revisiones fijas ([lista](.agents/fuentes.json)). No hacen falta para trabajar con la P6.1.

La conexión en vivo con Blender por MCP está configurada en [`.codex/config.toml`](.codex/config.toml). Se usó para la primera maqueta y no se volvió a probar.
