"""Caminata, parpadeo y prueba de la cara, a 24 fotogramas por segundo."""

from bpy_extras import anim_utils
from .comun import *
from .esqueleto import duenos, pon

CIC, AV, APOYO = (
    24,
    0.42,
    0.58,
)  # fotogramas por ciclo, avance por ciclo (m) y parte del ciclo con el pie en el suelo


def pie(p):
    """Tobillo (y, z respecto al reposo) e inclinación (grados, + punta arriba) en la fase p."""
    a = AV * APOYO / 2
    tal = (V((-0.062, -0.030)), 0.055)
    bol = (V((-0.120, -0.051)), 0.030)  # esferas sobre las que rueda el pie: centro desde el tobillo y radio

    def apoyo(s):
        g = 22 * (1 - paso(0, 0.20, s)) - 46 * paso(0.56, 1.0, s)
        pv, ra = tal if g > 0 else bol
        an = math.radians(g)
        c, q = math.cos(an), math.sin(an)
        # girar alrededor del punto que toca el suelo; y+ es atrás
        d = -pv
        r = V((d[0] * c + d[1] * q, -d[0] * q + d[1] * c))
        return -a + 2 * a * s + pv[0] + r[0] + ra * an, pv[1] + r[1] + 0.0026, g

    p %= 1
    if p <= APOYO:
        return apoyo(p / APOYO)
    u = (p - APOYO) / (1 - APOYO)
    y0, z0, g0 = apoyo(1.0)
    y1, z1, g1 = apoyo(0.0)
    e = 0.35 * u + 0.65 * float(paso(0, 1, u))
    g = float(np.interp(u, (0, 0.35, 0.75, 1), (g0, -30, 12, g1)))
    return y0 + (y1 - y0) * e, z0 + (z1 - z0) * e + 0.064 * math.sin(math.pi * u) ** 1.2, g


def camina(rig, ciclos=4):
    A = bpy.data.actions.get("Caminar")
    if A:
        bpy.data.actions.remove(A)
    A = bpy.data.actions.new("Caminar")
    A.use_fake_user = True
    for b in rig.pose.bones:
        b.matrix_basis.identity()
        b.rotation_mode = "XYZ"
    rig.animation_data_create().action = A
    pb = rig.pose.bones
    c = lambda f, fase, k=1: math.cos(2 * math.pi * k * (f - fase) / CIC)
    R = math.radians

    def rot(n, f, x=0, y=0, z=0):
        pb[n].rotation_euler = (R(x), R(y), R(z))
        pb[n].keyframe_insert("rotation_euler", frame=f + 1, group=n)

    for f in range(0, CIC + 1):
        for s, o in ((".L", 0), (".R", 0.5)):
            y, z, g = pie(f / CIC + o)
            b = pb["IK_pie" + s]
            M = b.bone.matrix_local.to_3x3().inverted()
            b.location = M @ Vector((0, y, z))
            q = (M @ Vector((1, 0, 0))).normalized()
            from mathutils import Quaternion

            b.rotation_euler = Quaternion(q, R(-g)).to_euler("XYZ", b.rotation_euler)
            b.keyframe_insert("location", frame=f + 1, group=b.name)
            b.keyframe_insert("rotation_euler", frame=f + 1, group=b.name)
    for f in range(0, CIC + 1, 2):
        h = pb["cadera"]
        h.location = (0.016 * c(f, 7), -0.032 + 0.017 * c(f, 8.5, 2), 0.0)
        h.keyframe_insert("location", frame=f + 1, group="cadera")
        rot("cadera", f, 3, -8 * c(f, 0), 3.0 * c(f, 7))
        rot("columna", f, 2 + 1.5 * c(f, 3, 2), 6 * c(f, 0.5), -2.0 * c(f, 7.5))
        rot("pecho", f, 1 + 1.5 * c(f, 4, 2), 11 * c(f, 1), -2.6 * c(f, 8))
        rot("cuello", f, -2 - 1.5 * c(f, 4.5, 2), -4 * c(f, 1.5), 0.8 * c(f, 9))
        rot("cabeza", f, -2 + 3.0 * c(f, 5.5, 2), -4 * c(f, 2), 3.2 * c(f, 9.5))
        for s, o, sd in ((".L", 12, 1), (".R", 0, -1)):
            rot("clavicula" + s, f, 0, 0, sd * 2 * c(f, 3, 2))
            rot("brazo" + s, f, 2 + 31 * c(f, o + 0.5), 0, sd * 9)
            rot("antebrazo" + s, f, 27 + 17 * c(f, o + 2.2))
            rot("mano" + s, f, 8, 0, 14 * c(f, o + 4) * -1)
            for n, g in (("indice", 26), ("corazon", 33), ("menique", 38)):
                for k in (1, 2):
                    rot(f"{n}.{k}{s}", f, g + 6 * c(f, o + 5 + k))
            rot("pulgar.1" + s, f, 8)
            rot("oreja.1" + s, f, -2 + 5.0 * c(f, 6.5, 2), 0, sd * 2 * c(f, 7, 2))
            rot("oreja.2" + s, f, 8.0 * c(f, 8, 2))
        for n in range(1, 6):
            rot(
                f"cola.{n}",
                f,
                (3, 2.5, 2.5, 3, 3)[n - 1] * c(f, 4 + 1.3 * n, 2) + (4 if n < 3 else 0),
                0,
                (7, 7, 8, 9, 10)[n - 1] * c(f, 5 + 1.8 * n),
            )
    r = pb["raiz"]
    for k in (0, ciclos):
        r.location = (0, -AV * k + AV * ciclos / 2, 0)
        r.keyframe_insert("location", frame=1 + k * CIC, group="raiz")
    cb = anim_utils.action_get_channelbag_for_slot(A, rig.animation_data.action_slot)
    for fc in cb.fcurves:
        ra = '"raiz"' in fc.data_path
        ik = "IK_pie" in fc.data_path
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR" if ra or ik else "BEZIER"
            if not (ra or ik):
                k.handle_left_type = k.handle_right_type = "AUTO"
        if ra:
            fc.extrapolation = "LINEAR"
        else:
            fc.modifiers.new("CYCLES")
        fc.update()
    B_ = bpy.data.actions.get("Caminar_en_el_sitio")
    if B_:
        bpy.data.actions.remove(B_)
    B_ = A.copy()
    B_.name = "Caminar_en_el_sitio"
    B_.use_fake_user = True
    q = B_.layers[0].strips[0].channelbags[0]
    for fc in [x for x in q.fcurves if '"raiz"' in x.data_path]:
        q.fcurves.remove(fc)
    sc = bpy.context.scene
    sc.render.fps = 24
    sc.frame_start, sc.frame_end = 1, CIC * ciclos
    return A


def parpadea(rig, cierres=(22, 64, 71), total=96):
    """Parpadeos en las dos acciones: cierra en 2 fotogramas, aguanta 1 y abre en 4. Se repite cada `total`."""
    ad = rig.animation_data_create()
    ruta = '["parpadeo"]'
    for n in ("Caminar_en_el_sitio", "Caminar"):
        A = bpy.data.actions[n]
        ad.action = A
        ad.action_slot = ad.action_slot or A.slots[0]
        cb = anim_utils.action_get_channelbag_for_slot(A, ad.action_slot)
        v = cb.fcurves.find(ruta)
        if v:
            cb.fcurves.remove(v)
        K = {1: 0, total + 1: 0}
        for f in cierres:
            K.update({f - 2: 0, f: 1, f + 1: 1, f + 3: 0.25, f + 5: 0})
        for f, x in sorted(K.items()):
            rig["parpadeo"] = float(x)
            rig.keyframe_insert(ruta, frame=f, group="Cara")
        fc = cb.fcurves.find(ruta)
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"
        fc.modifiers.new("CYCLES")
        fc.update()


def prueba_cara(rig):
    """Acción corta «Cara»: parpadeo, boca abierta con la lengua en movimiento y guiño. 72 fotogramas."""
    A = bpy.data.actions.get("Cara")
    if A:
        bpy.data.actions.remove(A)
    ad = rig.animation_data_create()
    ad.action = None
    pon(rig)
    rig["parpadeo"] = 0.0
    A = bpy.data.actions.new("Cara")
    A.use_fake_user = True
    ad.action = A
    R = math.radians
    for f, x in ((1, 0), (8, 0), (10, 1), (11, 1), (13, 0.25), (15, 0), (72, 0)):
        rig["parpadeo"] = float(x)
        rig.keyframe_insert('["parpadeo"]', frame=f, group="Cara")
    K = {
        "mandibula": ((1, 0), (17, 0), (22, -22), (44, -20), (50, 0), (72, 0)),
        "lengua.1": ((1, 0), (22, 0), (28, 10), (34, 2), (40, 10), (46, 0), (72, 0)),
        "lengua.2": ((1, 0), (23, 0), (29, 14), (35, 2), (41, 14), (47, 0), (72, 0)),
        "lengua.3": ((1, 0), (24, 0), (30, -12), (36, 4), (42, -12), (48, 0), (72, 0)),
        "parpado.L": ((1, 0), (54, 0), (56, 40), (61, 40), (65, 0), (72, 0)),
        "cabeza": ((1, 0), (18, 0), (24, -5), (44, -5), (52, 0), (56, 3), (62, 3), (68, 0), (72, 0)),
    }
    for n, q in K.items():
        for f, x in q:
            b = rig.pose.bones[n]
            b.rotation_euler = (R(x), 0, R(-4) if n == "cabeza" and 54 < f < 64 else 0)
            b.keyframe_insert("rotation_euler", frame=f, group=n)
    return A


def mide(rig):
    sc = bpy.context.scene
    z = bpy.data.objects["ZORRO_esferas"]
    P0, _ = leer(bpy.data.objects["ZORRO"].data)
    vg = np.flatnonzero(duenos(F.load_tree(z), P0) == "pie.L")
    prev = None
    al = []
    lo = []
    pat = []
    for f in range(1, 50):
        sc.frame_set(f)
        pb = rig.pose.bones
        for s in (".L", ".R"):
            al.append(
                (pb["muslo" + s].head - pb["pierna" + s].tail).length
                / (pb["muslo" + s].length + pb["pierna" + s].length)
            )
        q = pb["pie.L"].matrix @ rig.data.bones["pie.L"].matrix_local.inverted()
        Q = P0[vg] @ V(q.to_3x3()).T + V(q.translation)
        lo.append(round(float(Q[:, 2].min()) * 1000, 1))
        if prev is not None and ((f - 1) / CIC) % 1 <= APOYO and ((f - 2) / CIC) % 1 <= APOYO:
            k = np.argsort(np.maximum(Q[:, 2], prev[:, 2]))[:12]
            pat.append((round(float(np.linalg.norm((Q - prev)[k][:, :2], axis=1).mean()) * 1000, 1), f))
        prev = Q
    return {"extension": round(max(al), 3), "patina_mm": sorted(pat)[-5:], "suelo_mm": lo[:24]}
