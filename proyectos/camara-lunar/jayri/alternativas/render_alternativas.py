"""Render uniforme de las alternativas (Blender 4.3 o el módulo bpy).

    blender --background --python render_alternativas.py -- CARPETA_STL CARPETA_SALIDA
"""
import json
import os
import sys
from pathlib import Path

import bpy
from mathutils import Vector

entrada, salida = map(Path, sys.argv[sys.argv.index('--') + 1:][:2])
salida.mkdir(parents=True, exist_ok=True)
MATERIALES = {  # color lineal, metal, rugosidad
    'claro': ((.60, .62, .61), .1, .5),
    'negro': ((.018, .02, .021), .04, .45),
    'gris': ((.075, .08, .083), .04, .5),
    'oscuro': ((.006, .006, .007), .25, .3),
    'pcb': ((.02, .12, .05), .1, .4),
    'celda': ((.03, .06, .16), .1, .35),
    'modulo': ((.20, .03, .02), .1, .4),
    'blanco': ((.72, .72, .70), 0.0, .42),        # borradores de Jayri de litio
    'aluminio': ((.62, .63, .64), 1.0, .26),
    'cera': ((.66, .61, .52), 0.0, .75),
    'violeta': ((.12, .03, .22), 0.0, .5),
    'rojo': ((.55, .02, .02), 0.0, .35),
    'vidrio': ((.94, .98, .96), 0.0, .04),
    'laton': ((.55, .36, .10), 1.0, .3),
}


def material(nombre):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    color, metal, rugosidad = MATERIALES[nombre]
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*color, 1)
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Roughness'].default_value = rugosidad
    if nombre == "vidrio":
        bsdf.inputs["Transmission Weight"].default_value = 1.0
        bsdf.inputs["IOR"].default_value = 1.52
    return mat


def escena_para(alternativa):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    escena = bpy.context.scene
    objetos = []
    for pieza in alternativa['piezas']:
        bpy.ops.wm.stl_import(filepath=str(entrada / pieza['archivo']))
        obj = bpy.context.object
        for v in obj.data.vertices:              # CAD: Y arriba, Z hacia atrás (mm) -> Blender (m)
            x, y, z = v.co
            v.co = (x/1000, z/1000, y/1000)
        obj.data.flip_normals()
        obj.data.materials.append(material(pieza['material']))
        objetos.append(obj)
    # Extremos desde los vértices: el bound_box de Blender no se actualiza tras editar la malla.
    puntos = [o.matrix_world @ v.co for o in objetos for v in o.data.vertices]
    lo = Vector((min(p.x for p in puntos), min(p.y for p in puntos), min(p.z for p in puntos)))
    hi = Vector((max(p.x for p in puntos), max(p.y for p in puntos), max(p.z for p in puntos)))
    esquinas = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
    zmin = min(c.z for c in esquinas)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, zmin - .00005))
    piso = bpy.context.object
    mat = bpy.data.materials.new('Mesa'); mat.use_nodes = True
    mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .41, .39, 1)
    piso.data.materials.append(mat)
    centro = sum(esquinas, Vector()) / len(esquinas)
    for pos, energia, tam in [((-.15, -.3, .4), 5.5, .5), ((.35, .1, .3), 4.0, .4), ((.05, -.3, .05), 1.2, .3)]:
        bpy.ops.object.light_add(type='AREA', location=centro + Vector(pos))
        luz = bpy.context.object
        luz.data.energy, luz.data.size = energia, tam
        luz.rotation_euler = (centro - luz.location).to_track_quat('-Z', 'Y').to_euler()
    escena.world = bpy.data.worlds.new('Estudio'); escena.world.color = (.27, .27, .27)
    # Cámara ortográfica desde adelante, a la derecha y arriba, encuadrada sobre todas las piezas.
    direccion = Vector(alternativa.get('direccion', (.42, -.78, .46))).normalized()
    bpy.ops.object.camera_add(location=centro + direccion)
    cam = bpy.context.object
    cam.rotation_euler = (-direccion).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.view_layer.update()
    derecha = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    arriba = cam.matrix_world.to_3x3() @ Vector((0, 1, 0))
    us = [c.dot(derecha) for c in esquinas]
    vs = [c.dot(arriba) for c in esquinas]
    ancho, alto = max(us) - min(us), max(vs) - min(vs)
    escena.render.resolution_x, escena.render.resolution_y = 1200, 760
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(ancho, alto * 1200 / 760) * 1.12
    cam.data.clip_start, cam.data.clip_end = .001, 5
    # Centro del encuadre en el plano de la cámara y, a lo largo de la mirada, delante de todo.
    um, vm = (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2
    adelante = max(c.dot(direccion) for c in esquinas) + .5
    cam.location = derecha * um + arriba * vm + direccion * adelante
    escena.camera = cam
    escena.render.engine = 'CYCLES'
    if os.environ.get("JAYRI_SIN_DENOISE") == "1":
        escena.cycles.use_denoising = False
    escena.cycles.samples = 40
    escena.cycles.seed = 5
    escena.render.image_settings.file_format = 'JPEG'
    return escena


indice = json.loads((entrada / 'indice.json').read_text())
for alternativa in indice:
    escena = escena_para(alternativa)
    escena.render.filepath = str(salida / f"{alternativa['letra']}.jpg")
    bpy.ops.render.render(write_still=True)
    print('render', alternativa['letra'])
