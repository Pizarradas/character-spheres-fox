"""Vuelve a hacer las imágenes y los vídeos de docs/medios/ a partir de personaje/zorro.blend.

blender -b personaje/zorro.blend --python renderizar.py                  todo
blender -b personaje/zorro.blend --python renderizar.py -- cara pose     solo esos
"""

import math
import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
sys.dont_write_bytecode = True

import bpy

from zorro import esqueleto, estudio

PIEZAS = ("ZORRO", "CAMISA", "MANGAS", "CUELLO", "PANTALON")
rig = bpy.data.objects["ZORRO_esqueleto"]
fondo = bpy.data.objects["ZORRO_fondo"]
sc = bpy.context.scene


def ruta(nombre):
    return os.path.join(RAIZ, "docs", "medios", nombre)


def accion(nombre):
    rig.animation_data.action = bpy.data.actions[nombre]
    rig.animation_data.action_slot = bpy.data.actions[nombre].slots[0]


def limpia():
    """Cada render parte del mismo estado, haya corrido antes el que haya corrido."""
    rig.animation_data.action = None
    rig["parpadeo"] = 0.0
    esqueleto.pon(rig)
    fondo.rotation_euler.z = 0
    fondo.hide_render = sc.render.film_transparent = False
    sc.render.use_border = sc.render.use_crop_to_border = False
    for n in PIEZAS:
        bpy.data.objects[n].hide_render = False
    esferas = bpy.data.objects["ZORRO_esferas"]
    esferas.hide_render = True
    esferas.hide_set(True)
    sc.eevee.taa_render_samples = 48


def quieto(**pose):
    esqueleto.pon(rig, **pose)
    sc.eevee.taa_render_samples = 96


def caminata():
    accion("Caminar")
    estudio.video(ruta("caminata.mp4"), 33, 6.3, 0.90, 1.2, 1080, 1080)


def lado():
    accion("Caminar_en_el_sitio")
    fondo.rotation_euler.z = math.radians(90)
    estudio.video(ruta("caminata-lado.mp4"), 90, 6.0, 0.93, 1.1, 900, 900)


def cara():
    accion("Cara")
    estudio.video(ruta("cara.mp4"), 18, 2.2, 1.30, 1.32, 900, 900, fin=72)


def pose():
    puno = {f"{d}__{k}__R": (70, 0, 0) for d in ("indice", "corazon", "menique") for k in (1, 2)}
    quieto(
        brazo__L=(10, 0, 75),
        antebrazo__L=(10, 0, 55),
        antebrazo__R=(75, 0, 0),
        pulgar__1__R=(25, 0, 0),
        mandibula=(-20, 0, 0),
        cabeza=(0, 0, -6),
        **puno,
    )
    estudio.foto(ruta("pose.webp"), 24, 4.4, 1.0, 1.25, 1000, 1100)


def recortes():
    """Zorro acabado y zorro de esferas con el mismo encuadre y sin fondo."""
    quieto()
    esferas = bpy.data.objects["ZORRO_esferas"]
    sc.render.film_transparent = True
    sc.render.use_border = sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = 0.30, 0.775
    sc.render.border_min_y, sc.render.border_max_y = 0.13, 0.87
    fondo.hide_render = True
    estudio.foto(ruta("zorro.webp"), 24, 5.6, 0.95, 1.2, 1100, 1300)
    for n in PIEZAS:
        bpy.data.objects[n].hide_render = True
    esferas.hide_set(False)
    esferas.hide_render = False
    estudio.foto(ruta("esferas.webp"), 24, 5.6, 0.95, 1.2, 1100, 1300)


TODO = {f.__name__: f for f in (caminata, lado, cara, pose, recortes)}
pedidos = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else list(TODO)
for nombre in pedidos:
    limpia()
    TODO[nombre]()
    print("RENDER", nombre)
