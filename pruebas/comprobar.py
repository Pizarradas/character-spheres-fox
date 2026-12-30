"""Comprueba que personaje/zorro.blend está sano. Termina con error si algo falla.

blender -b personaje/zorro.blend --python-exit-code 1 --python pruebas/comprobar.py
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True

import bpy
import numpy as np

from zorro.animacion import mide

PIEZAS = ("ZORRO", "CAMISA", "MANGAS", "CUELLO", "PANTALON")
rig = bpy.data.objects["ZORRO_esqueleto"]
sc = bpy.context.scene
fallos = []


def prueba(nombre, bien, dato=""):
    print("BIEN " if bien else "FALLO", nombre, dato)
    if not bien:
        fallos.append(nombre)


def usa(nombre):
    rig.animation_data.action = bpy.data.actions[nombre]
    rig.animation_data.action_slot = bpy.data.actions[nombre].slots[0]


for n in PIEZAS:
    me = bpy.data.objects[n].data
    aristas = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("edge_index", aristas)
    malas = int((np.bincount(aristas, minlength=len(me.edges)) != 2).sum())
    prueba(f"{n}: malla cerrada", malas == 0, f"{len(me.vertices)} vertices, {malas} aristas malas")
    sin_peso = sum(1 for v in me.vertices if not v.groups)
    prueba(f"{n}: todos los vertices siguen al esqueleto", sin_peso == 0, f"{sin_peso} sin peso")

usa("Caminar")
m = mide(rig)
prueba("Caminata: la rodilla no se estira del todo", m["extension"] < 0.99, m["extension"])
prueba("Caminata: el pie apoyado no patina", m["patina_mm"][-1][0] < 1, f"{m['patina_mm'][-1][0]} mm")
prueba("Caminata: el pie no atraviesa el suelo", min(m["suelo_mm"]) > -0.5, f"{min(m['suelo_mm'])} mm")

claves = bpy.data.objects["ZORRO"].data.shape_keys
valor = (
    lambda ojo: claves.evaluated_get(bpy.context.evaluated_depsgraph_get()).key_blocks["parpadeo" + ojo].value
)
sc.frame_set(22)
prueba("Parpadeo: se cierran los dos ojos", min(valor(".L"), valor(".R")) > 0.99)
sc.frame_set(40)
prueba("Parpadeo: se vuelven a abrir", max(valor(".L"), valor(".R")) < 0.01)
usa("Cara")
sc.frame_set(58)
prueba("Guiño: solo se cierra un ojo", valor(".L") > 0.99 and valor(".R") < 0.01)

print("RESULTADO", "todo bien" if not fallos else f"{len(fallos)} fallos")
if fallos:
    raise RuntimeError(", ".join(fallos))
