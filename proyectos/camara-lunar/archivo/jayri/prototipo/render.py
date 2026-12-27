"""Uso desde reconstruir.py. Los STL temporales ya están en posición de montaje."""
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argumentos = sys.argv[sys.argv.index('--') + 1:]
entrada, salida = map(Path, argumentos[:2])
revision = argumentos[2] if len(argumentos) > 2 else 'P1'
bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene
escena.unit_settings.system = 'METRIC'
escena.unit_settings.length_unit = 'MILLIMETERS'


def material(nombre, color, metal=0.0, rugosidad=.45):
    mat = bpy.data.materials.new(nombre)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color,1)
    shader.inputs['Metallic'].default_value = metal
    shader.inputs['Roughness'].default_value = rugosidad
    return mat


def apuntar(objeto, destino):
    objeto.rotation_euler = (Vector(destino) - objeto.location).to_track_quat('-Z','Y').to_euler()


acabados = {'A': (.018,.02,.021), 'B': (.60,.62,.61), 'C': (.015,.016,.017), 'D': (.02,.021,.022),
            'E': (.035,.04,.043), 'K': (.075,.08,.083), 'G-estenopo': (.12,.12,.11), 'H-papel': (.8,.8,.7),
            'P-pomo': (.02,.021,.022), 'Q-pomo-1': (.02,.021,.022), 'Q-pomo-2': (.02,.021,.022)}
gris = material('Estudio de volumen',(.40,.40,.40),rugosidad=.78)
piezas = []
for nombre, color in acabados.items():
    bpy.ops.wm.stl_import(filepath=str(entrada / (nombre+'.stl')))
    pieza = bpy.context.object
    for vertice in pieza.data.vertices:
        x, y, z = vertice.co
        vertice.co = (x/1000, z/1000, y/1000)
    pieza.data.flip_normals()
    pieza.data.materials.append(gris)
    piezas.append((pieza, material(nombre,color,.12 if nombre == 'B' else .04, .5 if nombre in ('B','K') else .42)))

bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-.06005))
bpy.context.object.data.materials.append(material('Mesa',(.41,.40,.37)))
bpy.ops.object.camera_add(location=(.165,-.245,.112))
cam = bpy.context.object
apuntar(cam,(.010,.022,-.0015))
cam.data.type = 'ORTHO'
cam.data.ortho_scale = .219
cam.data.clip_start = .001
escena.camera = cam
for pos, potencia, ancho in [((-.1,-.2,.3),3,.30),((.2,.1,.2),2.6,.20),((.04,-.2,.03),.58,.16)]:
    bpy.ops.object.light_add(type='AREA',location=pos)
    luz = bpy.context.object
    luz.data.energy, luz.data.size = potencia, ancho
    luz.data.shape = 'DISK'
    apuntar(luz,(0,0,0))

escena.world = bpy.data.worlds.new('Estudio')
escena.world.color = (.26,.26,.26)
escena.render.engine = 'CYCLES'
escena.cycles.samples = 42
escena.cycles.seed = 7
escena.cycles.use_denoising = False
escena.render.resolution_x, escena.render.resolution_y = 1050,780
escena.render.resolution_percentage = 100
escena.render.image_settings.file_format = 'JPEG'
escena.render.filepath = str(salida / 'volumen.jpg')
bpy.ops.render.render(write_still=True)
for pieza, acabado in piezas:
    pieza.data.materials[0] = acabado
escena.render.filepath = f'//{revision}.jpg'
escena.render.image_settings.color_mode = 'RGB'
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(salida / f'{revision}.blend'),compress=True)
bpy.ops.render.render(write_still=True)
# Vista trasera desde la izquierda: estrías del respaldo, pomos, líneas de mira y ranura de sombra.
cam.location = (-.175, .335, .118)
apuntar(cam, (.012, .028, -.004))
escena.render.filepath = str(salida / f'{revision}-atras.jpg')
bpy.ops.render.render(write_still=True)
