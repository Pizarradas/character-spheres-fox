"""Piezas compartidas: acceso a Body Spheres, colores y utilidades de malla."""

import bpy, math, importlib, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

BASE = "bl_ext.user_default.body_spheres."
try:
    F = importlib.import_module(BASE + "blender.figure")
    T = importlib.import_module(BASE + "core.tree")
    pc = importlib.import_module(BASE + "core.pieces")
except ImportError as error:
    raise SystemExit(
        "Falta el complemento Body Spheres 0.15 o posterior. Instálalo y actívalo en Blender."
    ) from error
V = np.array

# Colores en espacio lineal
NAR = V((0.90, 0.150, 0.032))
CRE = V((0.98, 0.80, 0.61))
OSC = V((0.085, 0.028, 0.032))
TEL = V((0.72, 0.62, 0.49))
PAN = V((0.235, 0.062, 0.060))
OSB = V((0.13, 0.022, 0.022))  # interior de la boca


def wipe(*names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            m = o.data
            bpy.data.objects.remove(o)
            if m and m.users == 0:
                bpy.data.meshes.remove(m)


def activa(ob):
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.hide_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def unit(v):
    return v / max(np.linalg.norm(v), 1e-9)


def paso(a, b, x):
    u = np.clip((x - a) / (b - a), 0, 1)
    return u * u * (3 - 2 * u)


def malla(src, name):
    wipe(name)
    activa(src)
    bpy.ops.body_spheres.convert()
    m = bpy.context.view_layer.objects.active
    src.hide_render = True
    m.name = name
    m.data.name = name
    return m


def cols(me, col):
    n = len(col)
    at = me.color_attributes.get("Color") or me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    at.data.foreach_set("color", np.c_[col, np.ones(n)].astype(np.float32).ravel())
    me.color_attributes.active_color = at
    me.update()


def leer(me):
    n = len(me.vertices)
    P = np.empty(n * 3)
    me.vertices.foreach_get("co", P)
    N = np.empty(n * 3)
    me.vertices.foreach_get("normal", N)
    return P.reshape(-1, 3), N.reshape(-1, 3)


def aristas(me):
    e = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", e)
    return e.reshape(-1, 2)
