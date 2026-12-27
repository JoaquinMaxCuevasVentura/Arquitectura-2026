"""Par estéreo de Jayri para probar el parpadeo de Ken Jacobs.

Importa las piezas del STEP de fabricación (vía los STL del paquete) y las
renderiza desde dos puntos de vista separados en horizontal 1/30 de la
distancia a la cámara, la regla habitual para el estéreo. Alternadas en el
visor, las dos imágenes fijas dan volumen sin movimiento.

Uso, con Blender 4.3 (o el módulo bpy):
    blender --background --python par_estereo_jayri.py -- ../../archivo/jayri/prototipo/fabricacion.zip pares/
"""
import math
import sys
import tempfile
import zipfile
from pathlib import Path

import bpy
from mathutils import Vector

zip_ruta, salida = map(Path, sys.argv[sys.argv.index('--') + 1:][:2])
salida.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
escena = bpy.context.scene

colores = {'A': (.018, .02, .021), 'B': (.60, .62, .61), 'C': (.015, .016, .017), 'D': (.02, .021, .022),
           'E': (.035, .04, .043), 'K': (.075, .08, .083)}
with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(zip_ruta) as z:
    for nombre, color in colores.items():
        ruta = z.extract(f'{nombre}.stl', tmp)
        bpy.ops.wm.stl_import(filepath=ruta)
        pieza = bpy.context.object
        for v in pieza.data.vertices:              # CAD: Y arriba, Z hacia el papel (mm)
            x, y, zz = v.co
            v.co = (x / 1000, zz / 1000, y / 1000)
        pieza.data.flip_normals()
        mat = bpy.data.materials.new(nombre)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Base Color'].default_value = (*color, 1)
        bsdf.inputs['Roughness'].default_value = .45
        bsdf.inputs['Metallic'].default_value = .12 if nombre == 'B' else .04
        pieza.data.materials.append(mat)
# Los STL de fabricación vienen en posición baja: C y la tapa D (puesta) se suben 10 mm.
for nombre in ('C', 'D'):
    bpy.data.objects[nombre].location.z += .010

bpy.ops.mesh.primitive_plane_add(size=4, location=(0, 0, -.06005))
piso = bpy.context.object
mat = bpy.data.materials.new('Mesa'); mat.use_nodes = True
mat.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.36, .35, .33, 1)
piso.data.materials.append(mat)

objetivo = Vector((.008, .02, -.004))
centro = Vector((.20, -.30, .13))
distancia = (centro - objetivo).length
base = distancia / 30
lateral = (centro - objetivo).cross(Vector((0, 0, 1))).normalized()
for pos, energia, tam in [((-.1, -.2, .3), 3, .3), ((.2, .1, .2), 2.6, .2), ((.04, -.2, .03), .58, .16)]:
    bpy.ops.object.light_add(type='AREA', location=pos)
    luz = bpy.context.object
    luz.data.energy, luz.data.size = energia, tam
    luz.rotation_euler = (objetivo - luz.location).to_track_quat('-Z', 'Y').to_euler()
escena.world = bpy.data.worlds.new('Estudio'); escena.world.color = (.22, .22, .22)
escena.render.engine = 'CYCLES'
escena.cycles.samples = 48
escena.cycles.seed = 3
escena.render.resolution_x, escena.render.resolution_y = 960, 720
escena.render.image_settings.file_format = 'JPEG'
bpy.ops.object.camera_add()
cam = bpy.context.object
cam.data.lens = 50
escena.camera = cam
for lado, signo in (('izquierda', -1), ('derecha', 1)):
    cam.location = centro + lateral * (signo * base / 2)
    cam.rotation_euler = (objetivo - cam.location).to_track_quat('-Z', 'Y').to_euler()
    escena.render.filepath = str(salida / f'jayri_{lado}.jpg')
    bpy.ops.render.render(write_still=True)
print(f'Distancia {distancia*1000:.0f} mm, base estéreo {base*1000:.1f} mm')
