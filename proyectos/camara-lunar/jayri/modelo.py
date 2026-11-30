"""Maqueta volumétrica de Jayri para Blender 4.

Ejecutar: blender -b -t 3 -P modelo.py -- /ruta/de/salida 88 100 10
Los argumentos opcionales indican resolución en porcentaje, muestras y altura
del estenopo (0 o 10 mm). Se guardan la escena editable y dos vistas JPG.
Las coordenadas de las piezas se expresan en milímetros.
"""

import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


MM = 0.01
EJE_X = -13
PLANO_ESTENOPO = -26
PLANO_PAPEL = 29


def unidades(valores):
    return tuple(valor * MM for valor in valores)


def material(nombre, color, metal=0, rugosidad=0.45):
    acabado = bpy.data.materials.new(nombre)
    acabado.use_nodes = True
    shader = acabado.node_tree.nodes.get("Principled BSDF")
    shader.inputs["Base Color"].default_value = (*color, 1)
    shader.inputs["Metallic"].default_value = metal
    shader.inputs["Roughness"].default_value = rugosidad
    return acabado


def bisel(pieza, radio):
    borde = pieza.modifiers.new("Aristas suavizadas", "BEVEL")
    borde.width = radio * MM
    borde.segments = 4
    normal = pieza.modifiers.new("Normales ponderadas", "WEIGHTED_NORMAL")
    normal.keep_sharp = True


def caja(nombre, centro, medidas, acabado=None, radio=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=unidades(centro))
    pieza = bpy.context.object
    pieza.name = nombre
    pieza.dimensions = unidades(medidas)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if acabado:
        pieza.data.materials.append(acabado)
    if radio:
        bisel(pieza, radio)
    return pieza


def combinar(pieza, volumen, operacion="DIFFERENCE"):
    bpy.context.view_layer.objects.active = pieza
    recorte = pieza.modifiers.new("Operación de volumen", "BOOLEAN")
    recorte.operation = operacion
    recorte.object = volumen
    bpy.ops.object.modifier_apply(modifier=recorte.name)
    bpy.data.objects.remove(volumen, do_unlink=True)


def vaciar(pieza, volumen):
    combinar(pieza, volumen)


def aro(nombre, x, z, perfil, acabado, suave=True):
    """Genera superficies de revolución alrededor del eje óptico y."""
    segmentos = 96
    vertices = [
        unidades((x + radio * math.cos(angulo), y, z + radio * math.sin(angulo)))
        for y, radio in perfil
        for angulo in (2 * math.pi * i / segmentos for i in range(segmentos))
    ]
    caras = []
    for fila in range(len(perfil)):
        inicio = fila * segmentos
        siguiente = (fila + 1) % len(perfil) * segmentos
        for i in range(segmentos):
            j = (i + 1) % segmentos
            caras.append((inicio + i, siguiente + i, siguiente + j, inicio + j))
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices, [], caras)
    malla.update()
    pieza = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(pieza)
    bpy.ops.object.select_all(action="DESELECT")
    bpy.context.view_layer.objects.active = pieza
    pieza.select_set(True)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.normals_make_consistent(inside=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    pieza.select_set(False)
    for cara in malla.polygons:
        cara.use_smooth = suave
    pieza.data.materials.append(acabado)
    return pieza


def disco(nombre, centro, radio, espesor, acabado, eje="Y"):
    giro = (math.pi / 2, 0, 0) if eje == "Y" else (0, 0, 0)
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=radio * MM,
                                      depth=espesor * MM, location=unidades(centro), rotation=giro)
    pieza = bpy.context.object
    pieza.name = nombre
    pieza.data.materials.append(acabado)
    bisel(pieza, min(0.4, espesor / 3))
    return pieza


def rotulo(contenido, centro, tamano, acabado, fuente=None, posterior=False):
    texto = bpy.data.curves.new(contenido, "FONT")
    texto.body = contenido
    texto.size = tamano * MM
    if fuente:
        texto.font = fuente
    pieza = bpy.data.objects.new(contenido, texto)
    bpy.context.collection.objects.link(pieza)
    pieza.location = unidades(centro)
    pieza.rotation_euler = (math.pi / 2, 0, math.pi if posterior else 0)
    pieza.data.materials.append(acabado)
    bpy.ops.object.select_all(action="DESELECT")
    pieza.select_set(True)
    bpy.context.view_layer.objects.active = pieza
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def luz(nombre, posicion, objetivo, energia, tamano, color):
    fuente = bpy.data.lights.new(nombre, "AREA")
    fuente.energy = energia
    fuente.shape = "DISK"
    fuente.size = tamano
    fuente.color = color
    pieza = bpy.data.objects.new(nombre, fuente)
    bpy.context.collection.objects.link(pieza)
    pieza.location = unidades(posicion)
    pieza.rotation_euler = (Vector(unidades(objetivo)) - pieza.location).to_track_quat("-Z", "Y").to_euler()
    return pieza


def apuntar(camara, centro, objetivo, escala):
    camara.location = unidades(centro)
    camara.rotation_euler = (Vector(unidades(objetivo)) - camara.location).to_track_quat("-Z", "Y").to_euler()
    camara.data.ortho_scale = escala


def marco(nombre, centro, exterior, interior, acabado):
    x, y, z = centro
    ancho, grosor, alto = exterior
    vano, altura = interior
    pieza = caja(nombre, centro, exterior, acabado)
    vaciar(pieza, caja("Vano auxiliar", (x, y, z), (vano, grosor + 2, altura)))
    bisel(pieza, 0.2)
    return pieza


def prisma(nombre, perfil, limites, eje, acabado, radio):
    """Extruye el contorno x–z en y, o el contorno y–z en x."""
    vertices = [
        unidades((a, profundidad, b) if eje == "Y" else (profundidad, a, b))
        for profundidad in limites
        for a, b in perfil
    ]
    n = len(perfil)
    caras = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        caras.append((i, j, n + j, n + i))
    if eje == "Y":
        caras = [tuple(reversed(cara)) for cara in caras]
    malla = bpy.data.meshes.new(nombre)
    malla.from_pydata(vertices, [], caras)
    malla.update()
    pieza = bpy.data.objects.new(nombre, malla)
    bpy.context.collection.objects.link(pieza)
    if acabado:
        pieza.data.materials.append(acabado)
    if radio:
        bisel(pieza, radio)
    return pieza


def construir(z):
    grafito = material("Núcleo de grafito", (0.019, 0.023, 0.024), 0.34, 0.37)
    aluminio = material("Aluminio microarenado", (0.58, 0.62, 0.63), 0.82, 0.34)
    puente = material("Aluminio satinado de la costilla", (0.29, 0.33, 0.34), 0.75, 0.34)
    disco_torneado = material("Aluminio torneado", (0.45, 0.48, 0.49), 0.92, 0.24)
    negro = material("Cámara interior negra", (0.008, 0.012, 0.012), 0.08, 0.52)
    acero = material("Acero oscuro", (0.085, 0.098, 0.095), 0.74, 0.31)
    laton = material("Latón del índice del obturador", (0.46, 0.225, 0.065), 0.72, 0.30)
    papel = material("Papel fotográfico", (0.84, 0.83, 0.76), 0, 0.79)
    marcas = material("Grafito de las inscripciones", (0.027, 0.034, 0.032), 0.12, 0.54)
    fondo = material("Papel del estudio", (0.59, 0.57, 0.52), 0, 0.84)
    archivo_fuente = Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    fuente = bpy.data.fonts.load(str(archivo_fuente)) if archivo_fuente.exists() else None

    silueta = [(-51, -54), (31, -54), (38, -45), (38, 45),
               (28, 57), (-45, 57), (-51, 51)]
    frente = prisma("Placa delantera facetada", silueta, (-33, -27), "Y", aluminio, 0)
    vaciar(frente, caja("Vaciado de la corredera", (EJE_X, -30, 5), (48, 12, 85)))
    bisel(frente, 0.55)

    cuerpo = caja("Núcleo opaco independiente", (-8.5, 2.5, 0), (83, 59, 104), grafito)
    vaciar(cuerpo, caja("Cámara oscura", (EJE_X, 7.5, 0), (70, 51, 91)))
    vaciar(cuerpo, caja("Boca fija 32 × 42", (EJE_X, -24, 5), (32, 17, 42)))
    bisel(cuerpo, 0.65)
    caja("Guía izquierda de la corredera", (-36.3, -29.1, 5), (1.2, 4.8, 84), acero, 0.17)
    caja("Guía derecha de la corredera", (10.3, -29.1, 5), (1.2, 4.8, 84), acero, 0.17)

    lengua = caja("Corredera 44 × 69", (EJE_X, -30.2, z), (44, 5.1, 69), aluminio)
    vaciar(lengua, disco("Asiento cónico auxiliar", (EJE_X, -30.2, z), 19.7, 7.5, negro))
    bisel(lengua, 0.42)
    aro("Cráter mecanizado", EJE_X, z, [(-32.65, 20.5), (-33.45, 20.3), (-33.45, 18.7),
                                          (-32.7, 17.3), (-30.2, 12.1), (-27.4, 5.1),
                                          (-26.1, 2.7), (-25.85, 2.9), (-26.0, 9.0),
                                          (-27.0, 15.0), (-32.0, 20.5)], disco_torneado)
    aro("Lámina estenopeica de 0,33 mm", EJE_X, z, [(PLANO_ESTENOPO, .165),
        (PLANO_ESTENOPO, 3.05), (PLANO_ESTENOPO + .1, 3.05), (PLANO_ESTENOPO + .1, .165)],
        negro, suave=False)

    eje_obturador = (6.5, -33.7, z + 21.2)
    disco("Pivote del obturador", eje_obturador, 2.5, 1.8, acero)
    palanca = caja("Palanca del obturador de sector", (9.6, -34.25, z + 24.3), (9, 1.7, 3.2), acero, 0.56)
    palanca.rotation_euler.y = -math.pi / 4
    disco("Índice de latón", (12.25, -35.15, z + 26.9), 0.95, 0.36, laton)

    perfil_costilla = [(-31, -61), (37, -61), (37, 16), (11, 55), (2, 50),
                       (28, 13), (28, -52), (-31, -52)]
    costilla = prisma("Costilla plegada y base", perfil_costilla, (44, 57), "X", puente, 0)
    combinar(costilla, caja("Traviesa inferior", (2.9, -25.7, -56.5), (107.8, 10.6, 9)), "UNION")
    combinar(costilla, caja("Puente posterior del vacío", (41.4, 22.5, 28.4), (29, 8, 6)), "UNION")
    vaciar(costilla, disco("Vano del trípode", (EJE_X, -25.5, -58.1), 4.2, 7, negro, eje="Z"))
    bisel(costilla, 0.7)
    caja("Asiento inferior del núcleo", (-8, 0, -54), (75, 45, 5), grafito, 0.8)
    caja("Apoyo posterior de la base", (-32, 22, -56.3), (29, 18, 9.4), grafito, 0.75)
    casquillo = disco("Casquillo para trípode", (EJE_X, -25.5, -60.4), 4.15, 1.2, acero, eje="Z")
    vaciar(casquillo, disco("Vano del casquillo", (EJE_X, -25.5, -60.4), 3.15, 3, negro, eje="Z"))

    caja("Soporte superior para la leva", (EJE_X, -20, 52.5), (25, 17, 6), grafito, 1.2)
    disco("Tambor superior de la leva", (EJE_X, -19.3, 56.1), 9, 8, acero)
    for i in range(30):
        angulo = 2 * math.pi * i / 30
        radio = 8.91
        punto = (EJE_X + radio * math.cos(angulo), -19.3, 56.1 + radio * math.sin(angulo))
        nervio = caja("Estría radial del tambor", punto, (0.9, 6.8, 0.62), negro, 0.18)
        nervio.rotation_euler.y = -angulo
    disco("Cara satinada del tambor", (EJE_X, -23.4, 56.1), 6.9, 0.35, puente)
    caja("Varilla exterior de arrastre", (EJE_X, -28.2, 42.4 + z), (2.7, 2.3, 15), acero, 0.3)
    for altura in (0, 10):
        caja("Índice de posición de la corredera", (14.3, -33.04, altura), (3.1, 0.13, 0.5), marcas, 0.05)
    rotulo("+10", (18.0, -33.07, 9.0), 3.1, marcas, fuente)
    rotulo("0", (18.15, -33.07, -1.0), 3.1, marcas, fuente)
    rotulo("Jayri", (-43.7, -33.07, -47), 7.8, marcas, fuente)
    disco("Aro del nivel de burbuja", (20, -6, 52), 5.7, 0.9, acero, eje="Z")
    nivel = material("Visor verde oliva del nivel", (0.29, 0.34, 0.14), 0.12, 0.27)
    disco("Visor del nivel", (20, -6, 52.52), 4.75, 0.42, nivel, eje="Z")

    marco("Rebaje posterior", (EJE_X, 31.1, 0), (69, 1.8, 91), (66, 86), negro)
    marco("Área útil 60 × 80", (EJE_X, PLANO_PAPEL - .6, 0), (66, 1.2, 86), (60, 80), acero)
    caja("Papel, emulsión a 55 mm", (EJE_X, PLANO_PAPEL + .12, 0), (64, 0.24, 84), papel)

    tapa = caja("Placa posterior extraíble", (-8, 33.5, 0), (79, 3, 104), puente, 0.8)
    junta = marco("Lengüeta de la tapa", (EJE_X, 31.25, 0), (65.5, 2.2, 85.5), (60.5, 80.5), negro)
    presor = caja("Presor posterior", (EJE_X, 30.4, 0), (59, 2.32, 79), grafito, 0.8)
    cierre = caja("Cierre de la tapa", (24.7, 35.6, -36.6), (9, 1.4, 11), acero, 0.85)
    if fuente:
        bpy.data.fonts.remove(fuente)
    suelo = caja("Escena de estudio", (0, 0, -62.05), (3600, 3600, 2), fondo)
    suelo.hide_set(True)
    return tapa, junta, presor, cierre



def main():
    argumentos = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    salida = Path(argumentos[0]).resolve() if argumentos else Path.cwd()
    salida.mkdir(parents=True, exist_ok=True)
    porcentaje = int(argumentos[1]) if len(argumentos) > 1 else 100
    muestras = int(argumentos[2]) if len(argumentos) > 2 else 40
    altura = int(argumentos[3]) if len(argumentos) > 3 else 10
    if altura not in (0, 10):
        raise ValueError("La altura debe ser 0 o 10 mm")

    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    escena.unit_settings.system = "METRIC"
    escena.unit_settings.scale_length = 0.1
    escena.unit_settings.length_unit = "MILLIMETERS"
    escena.world = bpy.data.worlds.new("Ambiente de estudio")
    escena.world.use_nodes = True
    escena.world.node_tree.nodes.get("Background").inputs[0].default_value = (0.32, 0.35, 0.36, 1)
    escena.world.node_tree.nodes.get("Background").inputs[1].default_value = 0.38
    escena.render.engine = "CYCLES"
    escena.cycles.samples = muestras
    escena.cycles.use_denoising = False
    escena.render.resolution_x = 1450
    escena.render.resolution_y = 970
    escena.render.resolution_percentage = porcentaje
    escena.render.image_settings.file_format = "JPEG"
    escena.render.image_settings.quality = 89
    escena.view_settings.view_transform = "AgX"
    escena.view_settings.look = "AgX - Medium High Contrast"

    tapa = construir(altura)
    optica = bpy.data.cameras.new("Cámara de estudio")
    optica.type = "ORTHO"
    camara = bpy.data.objects.new("Cámara de estudio", optica)
    bpy.context.collection.objects.link(camara)
    escena.camera = camara
    luz("Luz principal", (-115, -165, 220), (0, 0, 0), 365, 2.25, (1, 0.92, 0.79))
    luz("Reflejo frontal", (105, -180, 78), (-4, 0, 5), 126, 1.9, (0.86, 0.92, 1))
    luz("Luz posterior", (120, 110, 160), (0, 0, 7), 410, 2.0, (0.91, 0.95, 1))

    apuntar(camara, (179, -245, 109), (0, 0, 0), 2.36)
    escena.render.filepath = str(salida / "jayri-frente.jpg")
    for pantalla in bpy.data.screens:
        for area in pantalla.areas:
            if area.type == "VIEW_3D":
                area.spaces.active.region_3d.view_perspective = "CAMERA"
    bpy.ops.wm.save_as_mainfile(filepath=str(salida / "jayri.blend"), compress=True)
    bpy.ops.render.render(write_still=True)

    tapa_expuesta = bpy.data.objects.new("Tapa separada para mostrar el presor", None)
    bpy.context.collection.objects.link(tapa_expuesta)
    for pieza in tapa:
        pieza.parent = tapa_expuesta
    tapa_expuesta.rotation_euler.z = math.pi
    tapa_expuesta.location = unidades((-119, 32, -9))
    luz("Relleno de respaldo", (-120, 185, 95), (-55, 26, 4), 145, 2.4, (1, .95, .86))
    apuntar(camara, (55, 270, 112), (-54, 9, 0), 2.93)
    escena.render.filepath = str(salida / "jayri-respaldo.jpg")
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main()
