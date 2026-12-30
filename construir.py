"""Reconstruye el zorro desde cero y lo guarda en personaje/zorro.blend.

blender -b --python construir.py              solo el personaje
blender -b --python construir.py -- --medios  y ademas las imagenes y los videos
"""

import os
import sys

RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, RAIZ)
sys.dont_write_bytecode = True

import bpy

from zorro import animacion, esferas, esqueleto, estudio, pintura
from zorro.comun import F, activa, malla

PIEZAS = ("ZORRO", "CAMISA", "MANGAS", "CUELLO", "PANTALON")


def escena():
    bpy.ops.wm.read_homefile(use_empty=True)
    sc = bpy.context.scene
    for nombre in ("ZORRO_personaje", "ZORRO_estudio"):
        sc.collection.children.link(bpy.data.collections.new(nombre))
    sc.world = bpy.data.worlds.new("ZORRO_mundo")
    camara = bpy.data.objects.new("ZORRO_camara", bpy.data.cameras.new("ZORRO_camara"))
    bpy.data.collections["ZORRO_estudio"].objects.link(camara)
    sc.camera = camara
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 48
    capa = bpy.context.view_layer
    capa.active_layer_collection = capa.layer_collection.children["ZORRO_personaje"]


def personaje():
    z = esferas.cuerpo(440)
    esferas.camisa(210)
    esferas.mangas(200)
    esferas.cuello(120)
    esferas.pantalon(120)
    m = malla(z, "ZORRO")
    pintura.pinta(z, m)
    pintura.ropa()
    rig = esqueleto.esqueleto(F.load_tree(z))
    esqueleto.cara(rig)
    esqueleto.pesos_cuerpo(z, m, rig)
    esqueleto.pesos_ropa(z, rig)
    for n in PIEZAS:
        o = bpy.data.objects[n + "_esferas"]
        o.body_spheres.show_skin = False
        o.hide_render = True
        o.hide_set(True)
    return rig


def accion(rig, nombre):
    datos = rig.animation_data
    datos.action = bpy.data.actions[nombre] if nombre else None
    if nombre:
        datos.action_slot = datos.action.slots[0]
        bpy.context.scene.frame_set(1)


def animaciones(rig):
    animacion.camina(rig)
    animacion.parpadea(rig)
    animacion.prueba_cara(rig)
    accion(rig, "Caminar")


def guarda(rig):
    sc = bpy.context.scene
    estudio.encuadra(33, 6.3, 0.90, 1.2, 1080, 1080)
    sc.frame_start, sc.frame_end = 1, 96
    sc.render.filepath = "//zorro.png"
    activa(rig)
    destino = os.path.join(RAIZ, "personaje")
    os.makedirs(destino, exist_ok=True)
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(destino, "zorro.blend"), compress=True)


if __name__ == "__main__":
    escena()
    rig = personaje()
    estudio.estudio()
    animaciones(rig)
    guarda(rig)
    print(
        "ZORRO listo:",
        len(bpy.data.objects["ZORRO"].data.vertices),
        "vertices,",
        len(rig.data.bones),
        "huesos",
    )
