"""Blender en segundo plano: renderizar.py -- CARPETA_CAD CARPETA_DE_VISTAS."""

import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

origen, destino = [Path(arg) for arg in sys.argv[sys.argv.index("--") + 1 :]]
destino.mkdir(parents=True, exist_ok=True)
acabados = {
    "gris": ((0.080, 0.096, 0.101), 0.15, 0.46),
    "negro": ((0.018, 0.019, 0.020), 0.1, 0.36),
    "blanco": ((0.64, 0.65, 0.62), 0.55, 0.37),
    "aluminio": ((0.40, 0.42, 0.41), 0.70, 0.34),
    "laton": ((0.45, 0.25, 0.065), 0.65, 0.33),
    "cera": ((0.29, 0.155, 0.075), 0.05, 0.30),
}


def material(nombre, especificacion):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    color, metal, rugosidad = especificacion
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rugosidad
    return mat


for vista in json.loads((origen / "indice.json").read_text()):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    paleta = {n: material(n, m) for n, m in acabados.items()}
    vertices = []
    for parte in vista["piezas"]:
        bpy.ops.wm.stl_import(filepath=str(origen / parte["archivo"]))
        ob = bpy.context.object
        for v in ob.data.vertices:          # CAD (X, Y arriba, Z hacia la película) -> Blender, sin espejo
            x, y, z = v.co
            v.co = (-x / 1000, z / 1000, y / 1000)
            vertices.append(v.co.copy())
        ob.data.materials.append(paleta[parte["material"]])
    suelo = min(v.z for v in vertices) - 0.0004
    bpy.ops.mesh.primitive_plane_add(size=15, location=(0, 0, suelo))
    bpy.context.object.data.materials.append(material("mesa", ((0.38, 0.37, 0.34), 0, 0.7)))
    centro = Vector((0.001, 0.035, 0.002))
    for posicion, potencia, ancho in [
        ((-0.28, -0.35, 0.5), 14, 0.42),
        ((0.40, -0.12, 0.32), 8, 0.35),
        ((-0.10, 0.43, 0.29), 10, 0.28),
    ]:
        bpy.ops.object.light_add(type="AREA", location=posicion)
        luz = bpy.context.object
        luz.data.energy = potencia
        luz.data.shape = "DISK"
        luz.data.size = ancho
        luz.rotation_euler = (centro - luz.location).to_track_quat("-Z", "Y").to_euler()
    escena.world = bpy.data.worlds.new("Estudio")
    escena.world.color = (0.34, 0.34, 0.34)
    n = Vector(vista["direccion"]).normalized()
    bpy.ops.object.camera_add(location=centro + n)
    cam = bpy.context.object
    cam.rotation_euler = (-n).to_track_quat("-Z", "Y").to_euler()
    cam.data.type = "ORTHO"
    cam.data.clip_start = 0.001
    bpy.context.view_layer.update()
    derecha = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    arriba = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
    xs = [p.dot(derecha) for p in vertices]
    ys = [p.dot(arriba) for p in vertices]
    cam.location = derecha * ((min(xs) + max(xs)) / 2) + arriba * ((min(ys) + max(ys)) / 2) + n * 0.8
    cam.data.ortho_scale = max(max(xs) - min(xs), (max(ys) - min(ys)) * 1.6) * 1.14
    escena.camera = cam
    escena.render.engine = "CYCLES"
    escena.cycles.samples = 28
    escena.cycles.use_denoising = False
    escena.cycles.seed = 7
    escena.render.resolution_x, escena.render.resolution_y = 1440, 900
    escena.render.resolution_percentage = 100
    escena.render.image_settings.file_format = "JPEG"
    escena.render.image_settings.quality = 90
    escena.render.filepath = str(destino / (vista["letra"] + ".jpg"))
    bpy.ops.render.render(write_still=True)
