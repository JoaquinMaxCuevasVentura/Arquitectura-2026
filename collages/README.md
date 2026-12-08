# Collages IA → versión analógica

Reconstrucción a mano de 5 collages generados con IA (hace unos 4 años), usando
imágenes reales con licencia abierta, impresas en A4 y recortadas.

> Las imágenes generadas por IA no tienen "originales": sus elementos se sintetizaron.
> Lo que se busca aquí son **sustitutos equivalentes** en repositorios abiertos.

## Retórica de cada collage (propuesta, editable en `manifest.json`)

El material base es arquitectura y arte de Bolivia; se complementa con elementos compatibles.

| Collage | Retórica |
|---|---|
| 01 | **Corte de la casa popular andina**: la vivienda autoconstruida de El Alto / La Paz en sección: tienda, patio de lavado, azotea con fierros en espera, mercado |
| 02 | **La illa en el depósito**: la Illa del Ekeko (Tiwanaku), llevada a Berna en 1858 y devuelta en 2014, sola en una nave-depósito; el arco oxidado cita la Puerta del Sol |
| 03 | **La máscara**: el rostro con cuernos como máscara de Diablada (Oruro) sobre pintura colonial y paisaje altiplánico |
| 04 | **La carpa solar**: invernadero altiplánico, casa de adobe vestida de yareta, Salar con agua, mujeres con manta |
| 05 | **El cerro que se come la arquitectura**: el Cerro Rico de Potosí avanzando sobre un edificio moderno |

## Estructura

| Carpeta / archivo | Qué es |
|---|---|
| `originales/` | Los 5 collages generados con IA |
| `manifest.json` | Despiece: cada elemento con su recuadro, si se **busca** o se **fabrica**, búsquedas y fuentes |
| `despiece/` | Los originales con los recuadros dibujados (azul = buscar, naranja = fabricar) |
| `candidatos/` | Vistas previas descargadas y `candidatos.json` con fuente, licencia y tamaño |
| `hojas_contacto/` | Comparación visual: recorte del original vs. candidatos numerados |
| `seleccion.json` | El candidato elegido para cada elemento (`"02_hangar_prisma/b": 3`) |
| `imprimir/` | Un PDF por collage, listo para imprimir en A4 |

## Flujo

```bash
python3 tools/dibujar_despiece.py      # revisar recuadros del manifest
python3 tools/buscar.py [collage_id]   # buscar candidatos (Commons, Openverse, AIC, Cleveland)
python3 tools/hojas_contacto.py        # generar hojas para elegir
# editar seleccion.json
python3 tools/pliegos.py [collage_id]  # generar PDF de impresión
```

## El PDF de cada collage

1. **Guía de montaje**: el original IA al tamaño final, con las piezas numeradas.
2. **Plantilla**: solo los contornos, como base para trazar sobre el soporte.
3. **Pliegos de recorte**: cada imagen a su tamaño exacto, con 12 % de sangrado.
   La línea blanca punteada marca el tamaño exacto del recuadro.
   Si una pieza dice "¡baja resolución!", conviene buscar otra.
4. **Materiales** a fabricar a mano (papeles de color, pintura, dibujo) con medidas.
5. **Fuentes y licencias** de cada imagen usada.

**Imprimir siempre al 100 % / "tamaño real"**, nunca "ajustar a la página".
Cada collage final ocupa como máximo un A4 (horizontal o vertical según su proporción).

## Fuentes y licencias

Solo se aceptan CC0, dominio público, CC BY y CC BY-SA (se excluyen NC y ND).
Las obras CC BY / BY-SA requieren citar al autor si el collage se expone o publica;
la última página de cada PDF reúne esas atribuciones.

- Wikimedia Commons — https://commons.wikimedia.org — la fuente principal de material boliviano
  (p. ej. *Cultural heritage monuments in Bolivia*, ~14.600 fotos de Wiki Loves Monuments; *Tiwanaku*; *Masks of Bolivia*; *Markets in Bolivia*)
- Library of Congress, HABS/HAER — https://www.loc.gov/pictures/collection/hh/ — fotos y planos de arquitectura, dominio público
- Openverse — https://openverse.org
- Art Institute of Chicago (dominio público) — https://www.artic.edu/open-access
- Cleveland Museum of Art (CC0) — https://www.clevelandart.org/open-access

### Archivos bolivianos para consulta manual

No tienen API ni licencias abiertas declaradas. Sirven como referencia; para imprimir y exponer
conviene pedir permiso o verificar los términos de uso.

- Archivo Histórico Digital de La Paz (GAMLP) — https://archivohistorico.lapaz.bo — fotos de Julio Cordero (1825–1950) y Gastón Velasco
- Archivo y Biblioteca Nacionales de Bolivia (Sucre) — https://www.archivoybibliotecanacionales.org.bo
- Fundación Cultural del Banco Central de Bolivia — archivos fotográficos en digitalización
