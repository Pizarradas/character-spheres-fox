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
import numpy as np

from zorro import esqueleto, estudio

PIEZAS = ("ZORRO", "CAMISA", "MANGAS", "CUELLO", "PANTALON")
rig = bpy.data.objects["ZORRO_esqueleto"]
fondo = bpy.data.objects["ZORRO_fondo"]
sc = bpy.context.scene
GRIS, AZUL = (0.86, 0.84, 0.80), (0.018, 0.093, 0.68)  # colores en espacio lineal


def ruta(nombre):
    return os.path.join(RAIZ, "docs", "medios", nombre)


def accion(nombre):
    rig.animation_data.action = bpy.data.actions[nombre]
    rig.animation_data.action_slot = bpy.data.actions[nombre].slots[0]


def pinta_fondo(color):
    for n in fondo.data.materials[0].node_tree.nodes:
        if n.type == "BSDF_PRINCIPLED":
            n.inputs["Base Color"].default_value = n.inputs["Emission Color"].default_value = (*color, 1)


def limpia():
    """Cada render parte del mismo estado, haya corrido antes el que haya corrido."""
    rig.animation_data.action = None
    rig["parpadeo"] = 0.0
    esqueleto.pon(rig)
    fondo.rotation_euler.z = 0
    pinta_fondo(GRIS)
    bpy.data.objects["ZORRO_camara"].data.shift_x = 0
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


def portada():
    """La caminata en bucle sobre un plató azul, con el zorro a la derecha para dejar sitio al titular."""
    accion("Caminar_en_el_sitio")
    pinta_fondo(AZUL)
    fondo.rotation_euler.z = math.radians(38)
    bpy.data.objects["ZORRO_camara"].data.shift_x = -0.2
    plano = (38, 8.5, 0.84, 1.15, 1600, 900)
    sc.frame_set(1)
    estudio.foto(ruta("portada.webp"), *plano)
    estudio.video(ruta("portada.mp4"), *plano)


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


def giro():
    """Vuelta completa en 24 vistas, acabado y en esferas. Cada una es una hoja de 6 x 4 sin fondo."""
    ancho, alto, columnas, filas = 480, 640, 6, 4
    esferas = bpy.data.objects["ZORRO_esferas"]
    quieto()
    sc.eevee.taa_render_samples = 32
    sc.render.film_transparent = True
    fondo.hide_render = True
    for nombre in ("giro-zorro", "giro-esferas"):
        if nombre == "giro-esferas":
            for n in PIEZAS:
                bpy.data.objects[n].hide_render = True
            esferas.hide_set(False)
            esferas.hide_render = False
        hoja = np.zeros((alto * filas, ancho * columnas, 4), dtype=np.float32)
        for i in range(columnas * filas):
            toma = os.path.join(bpy.app.tempdir, "toma.png")
            estudio.foto(toma, 24 + i * 15, 4.7, 0.92, 1.15, ancho, alto)
            im = bpy.data.images.load(toma)
            px = np.empty(ancho * alto * 4, dtype=np.float32)
            im.pixels.foreach_get(px)
            bpy.data.images.remove(im)
            x, y = i % columnas * ancho, (filas - 1 - i // columnas) * alto
            hoja[y : y + alto, x : x + ancho] = px.reshape(alto, ancho, 4)
        im = bpy.data.images.new(nombre, ancho * columnas, alto * filas, alpha=True)
        im.pixels.foreach_set(hoja.ravel())
        im.filepath_raw, im.file_format = ruta(nombre + ".webp"), "WEBP"
        im.save(quality=84)


TODO = {f.__name__: f for f in (portada, caminata, cara, pose, giro)}
pedidos = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else list(TODO)
for nombre in pedidos:
    limpia()
    TODO[nombre]()
    print("RENDER", nombre)
