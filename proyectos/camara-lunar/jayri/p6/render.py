"""Imágenes de Jayri P6.1 (Blender 4.3 o el módulo bpy). Son simulaciones del CAD, no fotos.

    python p6.py CARPETA_STL
    blender --background --python render.py -- CARPETA_STL CARPETA_SALIDA [borrador] [vista ...]

Todas comparten fondo, luz y óptica. Los STL ya vienen espejados; aquí se pasa (x, y, z) a (-x, z, y)/1000,
que es una rotación y no vuelve a espejar.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--")+1:]
entrada, salida = Path(args[0]), Path(args[1])
borrador, pedidas = "borrador" in args, [a for a in args[2:] if a != "borrador"]
salida.mkdir(parents=True, exist_ok=True)

MATERIALES = {   # color lineal, metal, rugosidad
    "negro": ((.012, .012, .0125), 0, .46), "blanco": ((.66, .63, .56), 0, .5), "gris": ((.105, .105, .102), 0, .5),
    "aluminio": ((.60, .60, .59), 1, .3), "laton": ((.55, .36, .10), 1, .3), "plata": ((.80, .79, .76), 1, .22),
    "oscuro": ((.004, .004, .004), 0, .8), "terciopelo": ((.006, .006, .007), 0, 1), "cera": ((.30, .42, .12), 0, .15),
    "papel": ((.80, .78, .72), 0, .35),
}
# nombre: (estado, dirección desde el objeto a la cámara, centro en mm CAD, ancho del cuadro en mm, proporción)
VISTAS = {
    "frente":   ("frente", (.62, -1.0, .42), (18, 0, 24), 235, 4/3),
    "atras":    ("abierta", (-.66, 1.0, .62), (4, -4, 62), 285, 4/3),
    "arriba":   ("tapada", (.0, -.42, 1.0), (-4, 30, 24), 205, 4/3),
    "costado":  ("tapada", (-1.0, .62, .34), (0, 0, 26), 210, 4/3),
    "regla":    ("frente", (.34, -1.0, .30), (-12, 4, -6), 74, 4/3),
    "pestillo": ("tapada", (-.10, 1.0, .55), (0, 44, 62), 80, 4/3),
}


def material(nombre):
    if nombre in bpy.data.materials:
        return bpy.data.materials[nombre]
    color, metal, rug = MATERIALES[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    nodos, une = m.node_tree.nodes, m.node_tree.links
    b = nodos["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value, b.inputs["Roughness"].default_value = metal, rug
    filo = nodos.new("ShaderNodeBevel")                       # las aristas reales no son filos perfectos
    filo.inputs["Radius"].default_value, filo.samples = .00035, 6
    une.new(filo.outputs["Normal"], b.inputs["Normal"])
    return m


def fondo():
    """Un ciclorama: piso que sube en curva, sin borde a la vista."""
    bm, r, y0, z0 = [], .5, .9, 0
    perfil = [(-4, 0)] + [(y0+r*math.sin(a), r-r*math.cos(a)) for a in [i*math.pi/2/24 for i in range(25)]] + [(y0+r, 5)]
    vert, caras = [], []
    for i, (y, z) in enumerate(perfil):
        vert += [(-6, y, z+z0), (6, y, z+z0)]
        if i:
            k = 2*i
            caras.append((k-2, k-1, k+1, k))
    malla = bpy.data.meshes.new("fondo")
    malla.from_pydata(vert, [], caras)
    for p in malla.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("fondo", malla)
    bpy.context.scene.collection.objects.link(ob)
    m = bpy.data.materials.new("fondo")
    m.use_nodes = True
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (.36, .345, .315, 1)
    m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .9
    malla.materials.append(m)
    return ob


def escena(piezas, direccion, centro, ancho, prop):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    zmin = 1e9
    for p in piezas:
        bpy.ops.wm.stl_import(filepath=str(entrada/p["archivo"]))
        ob = bpy.context.object
        for v in ob.data.vertices:
            x, y, z = v.co
            v.co = (-x/1000, z/1000, y/1000)
            zmin = min(zmin, v.co.z)
        ob.data.materials.append(material(p["material"]))
        ob.data.shade_smooth()
        ob.data.set_sharp_from_angle(angle=math.radians(28))
    piso = fondo()
    d = Vector(direccion).normalized()
    giro = math.atan2(-d.x, d.y) + math.pi                     # el fondo siempre queda detrás del objeto
    piso.rotation_euler = (0, 0, giro)
    piso.location = (0, 0, zmin)
    c = Vector((-centro[0]/1000, centro[2]/1000, centro[1]/1000))
    eje = Vector((math.cos(giro), math.sin(giro), 0))          # derecha de la cámara, en el piso
    atras = Vector((-math.sin(giro), math.cos(giro), 0))
    for lado, prof, alto, w, tam in ((-.55, -.35, .75, 9, .45), (.7, .05, .5, 4.2, .6), (.1, .45, .8, 5, .5)):
        bpy.ops.object.light_add(type="AREA", location=c + eje*lado + atras*prof + Vector((0, 0, alto)))
        luz = bpy.context.object
        luz.data.energy, luz.data.size = w, tam
        luz.rotation_euler = (c-luz.location).to_track_quat("-Z", "Y").to_euler()
    sc.world = bpy.data.worlds.new("m")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs[0].default_value = (.9, .93, 1, 1)
    sc.world.node_tree.nodes["Background"].inputs[1].default_value = .32
    lente = 90
    bpy.ops.object.camera_add(location=c + d*(ancho/1000*lente/36))
    cam = bpy.context.object
    cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens, cam.data.clip_start = lente, .01
    sc.camera = cam
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.seed = (24 if borrador else 72), 5
    sc.cycles.use_denoising = True
    W = 640 if borrador else 1800
    sc.render.resolution_x, sc.render.resolution_y = W, round(W/prop)
    sc.view_settings.view_transform = "AgX"
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 90
    return sc


indice = {v["vista"]: v["piezas"] for v in json.loads((entrada/"indice.json").read_text())}
for nombre in pedidas or VISTAS:
    estado, *resto = VISTAS[nombre]
    sc = escena(indice[estado], *resto)
    sc.render.filepath = str(salida/f"P6-{nombre}.jpg")
    bpy.ops.render.render(write_still=True)
    print("imagen", nombre)
