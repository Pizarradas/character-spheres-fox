"""Las mismas esferas, convertidas en malla con Body Spheres y sin él.

    blender -b personaje/zorro.blend --python pruebas/comparativa/comparar.py

Escribe resultados.json aqui al lado y una imagen por método y zona en docs/imágenes/comparativa. No guarda el .blend.
Los métodos sin complemento solo usan la posición y el radio de cada esfera.
"""

import json
import os
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(AQUI)))
sys.dont_write_bytecode = True

import bpy
import bmesh
import numpy as np
import openvdb as vdb
from mathutils import Vector

from zorro.comun import BASE, F, activa, importlib

IMAGENES = os.path.join(os.path.dirname(os.path.dirname(AQUI)), "docs", "imagenes", "comparativa")
os.makedirs(IMAGENES, exist_ok=True)
sc = bpy.context.scene
Z = bpy.data.objects["ZORRO_esferas"]
t = F.load_tree(Z)
N = len(t)
CELDA = float(importlib.import_module(BASE + "core.field").prepare(t, 440, 1.0, False)[0])
VISTAS = {
    "cuerpo": ((2.6, -5.4, 1.3), (0.1, 0.1, 0.93), 75, (560, 720)),
    "mano": ((1.15, -0.62, 0.60), (0.27, -0.02, 0.47), 70, (560, 400)),
    "cara": ((0.75, -1.9, 1.2), (0, -0.2, 1.2), 75, (560, 400)),
}


def objeto(nombre, v, caras):
    me = bpy.data.meshes.new(nombre)
    me.from_pydata(v.tolist(), [], caras)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    ob = bpy.data.objects.new(nombre, me)
    sc.collection.objects.link(ob)
    return ob


# ---------- con el complemento ----------
def complemento(modo="PIECES"):
    Z.body_spheres.join = modo
    Z.body_spheres.density = 3
    activa(Z)
    bpy.ops.body_spheres.convert()
    ob = bpy.context.view_layer.objects.active
    Z.body_spheres.join = "PIECES"
    return ob


# ---------- sin el complemento: script propio ----------
def script(mezcla, tope, hueco):
    """Distancia a cada tramo, unión suave y malla con OpenVDB."""
    C, R, padre = t.C.astype(np.float32), t.R.astype(np.float32), t.P
    corte = {i for i in range(N) if t.J[i][0] == 1}
    grupo = np.zeros(N, int)
    for i in t.order():
        p = int(padre[i])
        grupo[i] = i if i in corte else (grupo[p] if p >= 0 else 0)
    vs, fs, total = [], [], 0

    def suma(v, f):
        nonlocal total
        vs.append(v)
        fs.extend((f + total).tolist())
        total += len(v)

    def pieza(tramos, huecos):
        q = np.concatenate([[C[a] - R[a], C[a] + R[a], C[b] - R[b], C[b] + R[b]] for a, b in tramos])
        o = q.min(0) - 6 * CELDA
        dim = np.ceil((q.max(0) + 6 * CELDA - o) / CELDA).astype(int)
        D = np.full(dim, 3 * CELDA, np.float32)

        def caja(bajo, alto):
            a = np.clip(np.floor((bajo - o) / CELDA).astype(int), 0, dim)
            b = np.clip(np.ceil((alto - o) / CELDA).astype(int) + 1, 0, dim)
            ejes = [np.arange(x, y, dtype=np.float32) * CELDA + c for x, y, c in zip(a, b, o)]
            return tuple(slice(x, y) for x, y in zip(a, b)), np.stack(np.meshgrid(*ejes, indexing="ij"), -1)

        for a, b in tramos:
            k = float(min(mezcla * min(R[a], R[b]), tope))
            m = k + 3 * CELDA
            s, g = caja(np.minimum(C[a] - R[a], C[b] - R[b]) - m, np.maximum(C[a] + R[a], C[b] + R[b]) + m)
            eje = C[b] - C[a]
            u = np.clip(((g - C[a]) @ eje) / max(eje @ eje, 1e-9), 0, 1)
            d = np.linalg.norm(g - C[a] - u[..., None] * eje, axis=-1) - (R[a] + (R[b] - R[a]) * u)
            w = np.clip(0.5 + 0.5 * (D[s] - d) / k, 0, 1)
            D[s] = D[s] * (1 - w) + d * w - k * w * (1 - w)
        for i in huecos:
            k = float(hueco or 0.25 * R[i])
            s, g = caja(C[i] - R[i] - k - 2 * CELDA, C[i] + R[i] + k + 2 * CELDA)
            d = R[i] - np.linalg.norm(g - C[i], axis=-1)
            w = np.clip(0.5 + 0.5 * (d - D[s]) / k, 0, 1)
            D[s] = D[s] * (1 - w) + d * w + k * w * (1 - w)
        rejilla = vdb.FloatGrid(3 * CELDA)
        rejilla.copyFromArray(np.clip(D, -3 * CELDA, 3 * CELDA))
        rejilla.transform = vdb.createLinearTransform(CELDA)
        v, f = rejilla.convertToQuads(0.0)
        suma(v + o, f[:, ::-1])

    for g in np.unique([grupo[i] for i in range(N) if t.V[i] == 0]):
        tramos = [
            (int(p), int(i)) for p, i in t.segments() if t.V[i] == 0 and grupo[i] == g and grupo[p] == g
        ]
        pieza(tramos, [i for i in range(N) if t.V[i] == -1 and grupo[int(padre[i])] == g])
    v0, f0 = bola(4)
    for i in range(N):
        if t.V[i] == 2:
            suma(C[i] + v0 * R[i], f0)
    return objeto("script", np.concatenate(vs), fs)


def bola(cortes):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=cortes, radius=1)
    v = np.array([x.co[:] for x in bm.verts])
    f = np.array([[x.index for x in c.verts] for c in bm.faces])
    bm.free()
    return v, f


# ---------- sin el complemento: herramientas de Blender ----------
def puntos(paso, maximo):
    for p, i in t.segments():
        if t.V[i] == 0:
            k = int(np.linalg.norm(t.C[i] - t.C[p]) / (paso * min(t.R[i], t.R[p]) + 1e-6))
            for u in np.linspace(0, 1, int(np.clip(k, 2, maximo))):
                yield t.C[p] * (1 - u) + t.C[i] * u, t.R[p] * (1 - u) + t.R[i] * u


def evaluado(ob):
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    nuevo = bpy.data.objects.new(ob.name + "_malla", me)
    sc.collection.objects.link(nuevo)
    return nuevo


def remesh():
    v0, f0 = bola(3)
    copias = list(puntos(0.12, 40)) + [(t.C[i], t.R[i]) for i in range(N) if t.V[i] == 2]
    v = np.concatenate([c + v0 * r for c, r in copias])
    f = np.concatenate([f0 + k * len(v0) for k in range(len(copias))])
    ob = objeto("remesh", v, f.tolist())
    m = ob.modifiers.new("Remesh", "REMESH")
    m.mode, m.voxel_size, m.use_smooth_shade = "VOXEL", CELDA, True
    s = ob.modifiers.new("Suavizado", "SMOOTH")
    s.factor, s.iterations = 0.5, 6
    return evaluado(ob)


def metaballs():
    mb = bpy.data.metaballs.new("metaballs")
    mb.resolution = mb.render_resolution = 0.012
    ob = bpy.data.objects.new("metaballs", mb)
    sc.collection.objects.link(ob)
    for c, r in puntos(0.7, 6):
        e = mb.elements.new()
        e.co, e.radius, e.stiffness = c.tolist(), float(max(r * 1.35, 0.013)), 2
    return evaluado(ob)


# ---------- medidas ----------
def islas(n, aristas):
    p = np.arange(n)
    while True:
        m = np.minimum(p[aristas[:, 0]], p[aristas[:, 1]])
        q = p.copy()
        np.minimum.at(q, aristas[:, 0], m)
        np.minimum.at(q, aristas[:, 1], m)
        q = q[q]
        if (q == p).all():
            return p
        p = q


def mide(ob, segundos):
    me = ob.data
    n = len(me.vertices)
    P = np.empty(n * 3)
    me.vertices.foreach_get("co", P)
    P = P.reshape(-1, 3)
    usos = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("edge_index", usos)
    e = np.empty(len(me.edges) * 2, np.int64)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    lados = np.empty(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", lados)
    grupo = islas(n, e)
    aparte = False
    for g, cuantos in zip(*np.unique(grupo, return_counts=True)):
        if cuantos > 1000:
            q = P[grupo == g]
            centro = (q.min(0) + q.max(0)) / 2
            aparte |= bool(np.linalg.norm(centro - (0, -0.21, 1.12)) < 0.07 and np.ptp(q[:, 0]) > 0.15)
    # corte horizontal a la altura de los nudillos izquierdos: cuántos dedos salen separados
    a, b = P[e[:, 0]], P[e[:, 1]]
    corta = ((a[:, 2] - 0.455) * (b[:, 2] - 0.455) < 0) & (a[:, 0] > 0.20) & (a[:, 0] < 0.33) & (a[:, 1] < 0.12)
    y = np.sort(a[corta][:, 1])
    dedos = int((np.diff(y) > 2.2 * CELDA).sum() + 1) if len(y) else 0
    return {
        "dedos_en_los_nudillos": dedos,
        "segundos": round(segundos, 1),
        "vertices": n,
        "cuadrilateros": round(float((lados == 4).mean()), 3),
        "aristas_malas": int((np.bincount(usos, minlength=len(me.edges)) != 2).sum()),
        "mandibula_aparte": aparte,
    }


def retrata(nombre, ob):
    for o in bpy.data.objects:
        o.hide_render = True
    ob.hide_render = False
    cam = sc.camera
    for vista, (lugar, punto, lente, medida) in VISTAS.items():
        cam.location, cam.data.lens = lugar, lente
        cam.rotation_euler = (Vector(punto) - Vector(lugar)).to_track_quat("-Z", "Y").to_euler()
        sc.render.resolution_x, sc.render.resolution_y = medida
        sc.render.filepath = os.path.join(IMAGENES, f"{nombre}-{vista}.webp")
        bpy.ops.render.render(write_still=True)


METODOS = {
    "complemento": complemento,
    "script-1": lambda: script(0.55, 9.0, None),
    "script-2": lambda: script(0.30, 0.016, 0.008),
    "remesh": remesh,
    "metaballs": metaballs,
    "ligera": lambda: complemento("ADAPTIVE"),
}

sc.render.engine = "BLENDER_WORKBENCH"
sc.render.film_transparent = True
sc.render.image_settings.file_format = "WEBP"
sc.render.image_settings.color_mode = "RGBA"
sc.render.image_settings.quality = 85
sombra = sc.display.shading
sombra.light, sombra.color_type, sombra.single_color, sombra.show_cavity = (
    "STUDIO",
    "SINGLE",
    (0.8, 0.8, 0.8),
    True,
)
tabla = {"esferas": N, "blender": bpy.app.version_string, "metodos": {}}
for nombre, hace in METODOS.items():
    t0 = time.perf_counter()
    ob = hace()
    tabla["metodos"][nombre] = mide(ob, time.perf_counter() - t0)
    retrata(nombre, ob)
    print("METODO", nombre, tabla["metodos"][nombre])
with open(os.path.join(AQUI, "resultados.json"), "w", encoding="utf8", newline="\n") as f:
    json.dump(tabla, f, indent=2, ensure_ascii=False)
