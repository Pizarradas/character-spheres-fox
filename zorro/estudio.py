"""Luces, cámara, fotos y vídeos."""

import bpy
import math
import numpy as np
from mathutils import Vector

from .pintura import mat

# nombre: tipo, posición, punto al que mira, energía, color
LUCES = {
    "ZORRO_luz_principal": ("AREA", (-2.6, -3.6, 3.6), (0, 0, 1), 150, (1, 0.95, 0.88)),
    "ZORRO_luz_relleno": ("AREA", (3.4, -2.6, 1.6), (0, 0, 1), 62, (0.88, 0.92, 1)),
    "ZORRO_luz_contra": ("SPOT", (1.9, 2.4, 3.0), (0, 0, 1.1), 170, (1, 0.92, 0.84)),
}


def _mira(ob, punto):
    ob.rotation_euler = (Vector(punto) - ob.location).to_track_quat("-Z", "Y").to_euler()


def _fondo():
    """Suelo y pared en una sola curva, sin esquina."""
    ancho = 9
    perfil = [(-7, 0)]
    perfil += [(2.5 + 1.5 * math.sin(a), 1.5 - 1.5 * math.cos(a)) for a in np.linspace(0, math.pi / 2, 14)]
    perfil += [(4, 8)]
    v = [(x, y, z) for y, z in perfil for x in (-ancho, ancho)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(perfil) - 1)]
    me = bpy.data.meshes.new("ZORRO_fondo")
    me.from_pydata(v, [], f)
    me.polygons.foreach_set("use_smooth", [True] * len(f))
    me.materials.append(mat("zorro_fondo", (0.86, 0.84, 0.80), 0.95, emit=0.30))
    return bpy.data.objects.new("ZORRO_fondo", me)


def estudio():
    sc = bpy.context.scene
    grupo = bpy.data.collections["ZORRO_estudio"].objects
    for nombre, (tipo, lugar, punto, energia, color) in LUCES.items():
        luz = bpy.data.lights.new(nombre, tipo)
        luz.energy, luz.color = energia, color
        if tipo == "AREA":
            luz.size = 3
        else:
            luz.spot_size, luz.spot_blend, luz.shadow_soft_size = math.radians(50), 1, 0.5
        ob = bpy.data.objects.new(nombre, luz)
        ob.location = lugar
        _mira(ob, punto)
        grupo.link(ob)
    grupo.link(_fondo())
    sc.world.use_nodes = True
    cielo = next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND")
    cielo.inputs[0].default_value = (0.9, 0.92, 1, 1)
    cielo.inputs[1].default_value = 0.42
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.12


def encuadra(angulo, distancia, mira_z, altura, ancho, alto):
    """Cámara a `distancia` del centro; ángulo 0 es de frente y 90 el perfil izquierdo del zorro."""
    sc = bpy.context.scene
    cam = bpy.data.objects["ZORRO_camara"]
    a = math.radians(angulo)
    cam.data.lens = 75
    cam.location = (math.sin(a) * distancia, -math.cos(a) * distancia, altura)
    _mira(cam, (0, 0, mira_z))
    sc.render.resolution_x, sc.render.resolution_y = ancho, alto


def foto(ruta, *encuadre):
    """El formato sale de la extensión: .png o .webp."""
    encuadra(*encuadre)
    r = bpy.context.scene.render
    r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "WEBP" if ruta.endswith(".webp") else "PNG"
    r.image_settings.color_mode = "RGBA" if r.film_transparent else "RGB"
    r.image_settings.quality = 88
    r.filepath = ruta
    bpy.ops.render.render(write_still=True)


def video(ruta, *encuadre, inicio=1, fin=96):
    encuadra(*encuadre)
    sc = bpy.context.scene
    r = sc.render
    sc.frame_start, sc.frame_end = inicio, fin
    r.image_settings.media_type = "VIDEO"
    r.image_settings.file_format = "FFMPEG"
    r.ffmpeg.format, r.ffmpeg.codec = "MPEG4", "H264"
    r.ffmpeg.constant_rate_factor, r.ffmpeg.gopsize = "HIGH", 12
    r.filepath, r.use_file_extension = ruta, False
    bpy.ops.render.render(animation=True)
    r.use_file_extension = True
    r.image_settings.media_type = "IMAGE"
    r.image_settings.file_format = "PNG"
