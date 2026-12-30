"""Esqueleto común, pesos del cuerpo y de la ropa, parpadeo y poses."""

from .comun import *
from .esferas import dedos


def huesos(t):
    """[(nombre, padre, cabeza, punta, eje z)] sacados del árbol de esferas."""
    H = []
    fr = (0, -1, 0)
    a = lambda n, p, h, q, z=fr: H.append((n, p, V(h, float), V(q, float), z))
    a("raiz", None, (0, 0, 0), (0, 0.25, 0), (0, 0, 1))
    a("cadera", "raiz", (0, 0.02, 0.42), (0, 0.018, 0.54))
    a("columna", "cadera", (0, 0.018, 0.54), (0, 0.015, 0.70))
    a("pecho", "columna", (0, 0.015, 0.70), (0, 0.005, 0.92))
    a("cuello", "pecho", (0, 0.005, 0.92), (0, 0.0, 1.04))
    a("cabeza", "cuello", (0, 0, 1.04), (0, 0, 1.62))
    a("mandibula", "cabeza", (0, -0.110, 1.150), (0, -0.335, 1.130), (0, 0, 1))
    cola = [i for i in t.order() if t.T[i] == "tail"]
    p = "cadera"
    for n, (i, j) in enumerate(zip(cola, cola[1:]), 1):
        a(f"cola.{n}", p, t.C[i], t.C[j], (0, 0, 1))
        p = f"cola.{n}"
    lados = t.sides()
    for sd, s in ((1, ".L"), (-1, ".R")):
        f = lambda c: V(c) * (sd, 1, 1)
        inw = (-sd, 0, 0)
        a("clavicula" + s, "pecho", f((0.025, 0.010, 0.84)), f((0.115, 0.010, 0.84)))
        a("brazo" + s, "clavicula" + s, f((0.115, 0.010, 0.84)), f((0.212, 0.010, 0.69)))
        a("antebrazo" + s, "brazo" + s, f((0.212, 0.010, 0.69)), f((0.262, -0.012, 0.580)))
        a("mano" + s, "antebrazo" + s, f((0.262, -0.012, 0.580)), f((0.277, -0.026, 0.485)), inw)
        _, ds = dedos(t, sd)
        for n, c in zip(("indice", "corazon", "menique", "pulgar"), ds):
            p = "mano" + s
            for k, (i, j) in enumerate(zip(c, c[1:]), 1):
                q = t.C[j] + (unit(t.C[j] - t.C[i]) * t.R[j] if j == c[-1] else 0)
                a(f"{n}.{k}{s}", p, t.C[i], q, inw)
                p = f"{n}.{k}{s}"
        a("muslo" + s, "cadera", f((0.095, 0.015, 0.34)), f((0.112, -0.004, 0.20)))
        a("pierna" + s, "muslo" + s, f((0.112, -0.004, 0.20)), f((0.116, 0.022, 0.085)))
        a("pie" + s, "pierna" + s, f((0.116, 0.022, 0.085)), f((0.122, -0.115, 0.034)), (0, 0, 1))
        e0, e1 = f((0.205, 0.02, 1.52)), f((0.350, 0.035, 1.885))
        m = e0 + (e1 - e0) * 0.45
        a("oreja.1" + s, "cabeza", e0, m)
        a("oreja.2" + s, "oreja.1" + s, m, e1)
        o = next(i for i in range(len(t)) if t.N[i] == "Ojo" and t.C[i][0] * sd > 0)
        l = next(i for i in range(len(t)) if t.N[i] == "Parpado" and t.C[i][0] * sd > 0)
        a("ojo" + s, "cabeza", t.C[o], t.C[o] + V((0, -0.20, 0)), (0, 0, 1))
        a("parpado" + s, "cabeza", t.C[o] + V((0, 0, 0.0)), t.C[o] + V((0, -0.16, 0.05)), (0, 0, 1))
        cj = [i for i in range(len(t)) if t.N[i] == "Ceja" and t.C[i][0] * sd > 0]
        c = t.C[cj].mean(0)
        a("ceja" + s, "cabeza", c + V((0, 0.04, 0)), c + V((0, -0.06, 0)), (0, 0, 1))
    return H


def esqueleto(t):
    o = bpy.data.objects.get("ZORRO_esqueleto")
    if o:
        d = o.data
        bpy.data.objects.remove(o)
        bpy.data.armatures.remove(d)
    d = bpy.data.armatures.new("ZORRO_esqueleto")
    rig = bpy.data.objects.new("ZORRO_esqueleto", d)
    bpy.data.collections["ZORRO_personaje"].objects.link(rig)
    activa(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, p, h, q, z in huesos(t):
        b = d.edit_bones.new(n)
        b.head, b.tail = h, q
        b.align_roll(Vector(z))
        b.use_deform = n != "raiz"
        if p:
            b.parent = d.edit_bones[p]
            b.use_connect = (b.parent.tail - b.head).length < 1e-5
    for s_ in (".L", ".R"):
        b = d.edit_bones.new("IK_pie" + s_)
        q = d.edit_bones["pie" + s_]
        b.head, b.tail, b.roll = q.head, q.tail, q.roll
        b.parent = d.edit_bones["raiz"]
        b.use_deform = False
    bpy.ops.object.mode_set(mode="OBJECT")
    G = {"Cuerpo": "THEME09", "Lado L": "THEME04", "Lado R": "THEME01", "Dedos": "THEME03", "Cara": "THEME06"}
    C_ = {k: d.collections.new(k) for k in G}
    for b in d.bones:
        n = b.name
        k = (
            "Dedos"
            if n.split(".")[0] in ("indice", "corazon", "menique", "pulgar")
            else (
                "Cara"
                if n.split(".")[0] in ("ojo", "parpado", "ceja", "mandibula", "oreja")
                else "Lado L" if n.endswith(".L") else "Lado R" if n.endswith(".R") else "Cuerpo"
            )
        )
        C_[k].assign(b)
        b.color.palette = G[k]
    for pb in rig.pose.bones:
        pb.rotation_mode = "XYZ"
    rig["IK_piernas"] = 1.0
    rig.id_properties_ui("IK_piernas").update(
        min=0, max=1, description="1: los pies siguen a IK_pie; 0: piernas hueso a hueso"
    )
    for s_ in (".L", ".R"):
        sh, ft = rig.pose.bones["pierna" + s_], rig.pose.bones["pie" + s_]
        sh.lock_ik_y = sh.lock_ik_z = True
        c = sh.constraints.new("IK")
        c.target = rig
        c.subtarget = "IK_pie" + s_
        c.chain_count = 2
        c.use_stretch = False
        e = ft.constraints.new("COPY_ROTATION")
        e.target = rig
        e.subtarget = "IK_pie" + s_
        for k in (c, e):
            dr = k.driver_add("influence").driver
            dr.type = "AVERAGE"
            v = dr.variables.new()
            v.targets[0].id = rig
            v.targets[0].data_path = '["IK_piernas"]'
    d.display_type = "STICK"
    rig.show_in_front = True
    return rig


def duenos(t, P, ropa=False):
    """Hueso de cada punto según el tramo de esferas más cercano."""
    lados = t.sides()
    de = {}
    for sd, s in ((1, ".L"), (-1, ".R")):
        _, ds = dedos(t, sd)
        for n, c in zip(("indice", "corazon", "menique", "pulgar"), ds):
            for k, j in enumerate(c[1:], 1):
                de[j] = f"{n}.{k}{s}"
    cola = [i for i in t.order() if t.T[i] == "tail"]
    de.update({j: f"cola.{n}" for n, j in enumerate(cola[1:], 1)})
    de[cola[0]] = "cadera"
    for i in range(len(t)):
        if i in de or t.V[i]:
            continue
        T_ = t.T[i]
        s = ".L" if lados[i] > 0 else ".R"
        pt = t.T[int(t.P[i])] if t.P[i] >= 0 else ""
        de[i] = {
            "torso": "torso",
            "neck": "neck",
            "head": "cabeza",
            "ear": "oreja",
            "shoulder": "clavicula" + s,
            "hand": "mano" + s,
            "hip": "cadera",
            "foot": "pie" + s,
        }.get(T_)
        if T_ == "arm":
            de[i] = ("brazo" if pt == "shoulder" else "antebrazo") + s
        if T_ == "leg":
            de[i] = "muslo" + s
        if T_ == "foot" and pt == "leg":
            de[i] = "pierna" + s
        if T_ == "ear":
            de[i] = "oreja" + s
    best = np.full(len(P), 9.0)
    own = np.zeros(len(P), int)
    for p, i in t.segments():
        d = t.C[i] - t.C[p]
        u = np.clip((P - t.C[p]) @ d / max(d @ d, 1e-9), 0, 1)
        e = np.linalg.norm(P - t.C[p] - u[:, None] * d, axis=1) - (t.R[p] * (1 - u) + t.R[i] * u)
        b = e < best
        best[b] = e[b]
        own[b] = i
    n = np.array([de.get(i) or "cabeza" for i in range(len(t))], object)[own]
    Z = P[:, 2]
    n[(n == "torso")] = "columna"
    to = np.isin(n, ["columna", "neck"])
    n[to & (Z < 0.54)] = "cadera"
    n[to & (Z > 0.70)] = "pecho"
    n[(n == "pecho") & (Z > 0.92)] = "cuello"
    n[np.isin(n, ["cuello", "cabeza"]) & (Z < 1.04) & (Z > 0.8)] = "cuello"
    for s, sd in ((".L", 1), (".R", -1)):
        e0, e1 = V((0.205 * sd, 0.02, 1.52)), V((0.350 * sd, 0.035, 1.885))
        f = (P - e0) @ (e1 - e0) / ((e1 - e0) @ (e1 - e0))
        o = n == "oreja" + s
        n[o] = np.where(f[o] > 0.45, "oreja.2" + s, np.where(f[o] > -0.02, "oreja.1" + s, "cabeza"))
    return n


def suaviza(W, E, it):
    n = len(W)
    a = np.r_[E[:, 0], E[:, 1]]
    b = np.r_[E[:, 1], E[:, 0]]
    dg = np.maximum(np.bincount(a, minlength=n), 1)
    W = W.copy()
    for k in range(W.shape[1]):
        w = W[:, k]
        if w.max() == 0 or w.min() == 1:
            continue
        for _ in range(it):
            w = 0.4 * w + 0.6 * np.bincount(a, w[b], n) / dg
        W[:, k] = w
    return W


def enlaza(ob, rig, N, W):
    if W.shape[1] > 4:
        W[W < np.sort(W, 1)[:, -4][:, None]] = 0
    W[W < 0.004] = 0
    W /= W.sum(1, keepdims=True)
    ob.vertex_groups.clear()
    for k, n in enumerate(N):
        q = np.round(W[:, k] * 100).astype(int)
        if not q.any():
            continue
        g = ob.vertex_groups.new(name=n)
        o = np.argsort(q, kind="stable")
        v, i = np.unique(q[o], return_index=True)
        for w, ids in zip(v, np.split(o, i[1:])):
            if w:
                g.add(ids.tolist(), w / 100, "REPLACE")
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    m = ob.modifiers.new("Esqueleto", "ARMATURE")
    m.object = rig
    m.use_deform_preserve_volume = True
    ob.parent = rig
    ob.matrix_parent_inverse = rig.matrix_world.inverted()


def uno(n, N):
    return (n[:, None] == np.array(N, object)[None]).astype(np.float32)


def pesos_cuerpo(z, m, rig):
    t = F.load_tree(z)
    me = m.data
    P, Nn_ = leer(me)
    n = len(P)
    N = [b.name for b in rig.data.bones if b.use_deform]
    own = duenos(t, P)
    fs = np.empty(len(me.polygons), np.int32)
    me.attributes[".sculpt_face_set"].data.foreach_get("value", fs)
    lv = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    fv = lv.reshape(-1, 4)
    mi = np.empty(len(fs), np.int32)
    me.polygons.foreach_get("material_index", mi)
    gs = np.unique(fs)
    piel = gs[np.argmax([np.ptp(P[np.unique(fv[fs == g])][:, 2]) for g in gs])]
    suelto = np.ones(n, bool)
    suelto[np.unique(fv[fs == piel])] = False
    mandi = np.zeros(n, bool)
    SU = [i for i in range(len(t)) if t.V[i] == 2]
    PZ = []
    len_ = []
    for g in gs:
        if g == piel:
            continue
        f = fs == g
        ids = np.unique(fv[f])
        s = ".L" if P[ids][:, 0].mean() > 0 else ".R"
        k = int(mi[f][0])
        if k:
            q = P[ids]
            e = np.linalg.norm((q.min(0) + q.max(0)) / 2 - t.C[SU], axis=1) + np.abs(
                np.ptp(q, axis=0).max() / 2 - t.R[SU]
            )
            i = SU[int(np.argmin(e))]
            nm = t.N[i]
            PZ.append((nm, s, ids, i))
            if nm == "Lengua":
                len_.append(ids)
            own[ids] = {
                "Ojo": "ojo" + s,
                "Iris": "ojo" + s,
                "Pupila": "ojo" + s,
                "Brillo": "ojo" + s,
                "Ceja": "ceja" + s,
                "DienteI": "mandibula",
                "Lengua": "lengua.1",
            }.get(nm, "cabeza")
            continue
        own[ids] = {
            0: "mandibula",
            1: "cabeza",
            2: "ojo" + s,
            3: "ojo" + s,
            4: "ojo" + s,
            5: "parpado" + s,
            8: "ceja" + s,
        }.get(k, "cabeza")
        if k == 0:
            mandi[ids] = True
    for nm, s, ids, i in PZ:
        P[ids] = (
            t.C[i] + (P[ids] - t.C[i]) * (t.R[i] / np.linalg.norm(P[ids] - t.C[i], axis=1))[:, None]
        )  # esferas exactas: bordes limpios
    me.vertices.foreach_set("co", P.astype(np.float32).ravel())
    me.update()
    suelto_no = ~suelto
    E = aristas(me)
    W0 = uno(own, N)
    fino = np.array([x.split(".")[0] in ("indice", "corazon", "menique", "pulgar", "mano") for x in own])
    Wf = suaviza(W0, E, 9)
    Wg = suaviza(W0, E, 60)
    mk = suaviza(fino.astype(np.float32)[:, None], E, 9)
    W = Wf * mk + Wg * (1 - mk)
    W[suelto] = W0[suelto]
    if len_:  # la lengua se reparte a lo largo de sus tres huesos
        L_ = np.concatenate(len_)
        c = [
            (rig.data.bones[f"lengua.{k}"].head_local.y + rig.data.bones[f"lengua.{k}"].tail_local.y) / 2
            for k in (1, 2, 3)
        ]
        W[L_] = 0
        y = P[L_, 1]
        for k in range(3):
            W[L_, N.index(f"lengua.{k+1}")] = np.interp(-y, [-v for v in c], np.eye(3)[k])
    enlaza(m, rig, N, W)
    # interior de la boca: lo que en reposo queda tapado entre hocico y mandíbula
    col = np.empty(n * 4, np.float32)
    at = me.color_attributes["Color"]
    at.data.foreach_get("color", col)
    col = col.reshape(-1, 4)
    a_ = BVHTree.FromPolygons(P.tolist(), fv[fs == piel].tolist())
    b_ = BVHTree.FromPolygons(P.tolist(), fv[np.isin(fs, np.unique(fs[mandi[fv[:, 0]]]))].tolist())
    cerca = (np.abs(P[:, 0]) < 0.17) & (P[:, 2] > 1.0) & (P[:, 2] < 1.27) & (P[:, 1] < -0.08)
    den = np.zeros(n)
    hondo = np.zeros(n)
    for i in np.flatnonzero(cerca & (mandi | ~suelto)):
        h = (a_ if mandi[i] else b_).find_nearest(Vector(P[i]))
        sd = (V(P[i]) - V(h[0])) @ V(h[1])
        den[i] = float(1 - paso(-0.0060, -0.0010, sd))
        hondo[i] = float((not mandi[i]) and sd < -0.0045)
    hu_ = [i for i in range(len(t)) if t.N[i] == "Boca hueca"]
    bh = np.zeros(n, bool)
    for i in hu_:
        bh |= np.linalg.norm(P - t.C[i], axis=1) < t.R[i] + 0.006
    den[bh & (mandi | ~suelto) & (P[:, 1] > -0.30)] = 1
    den = paso(0.38, 0.68, suaviza(den[:, None], E, 45)[:, 0]) * np.maximum(
        paso(1.100, 1.122, P[:, 2]), paso(0.45, 0.8, suaviza(hondo[:, None], E, 6)[:, 0])
    )
    den = np.maximum(den, paso(0.45, 0.8, suaviza(hondo[:, None], E, 6)[:, 0]))
    c = int((den > 0.5).sum())
    col[:, :3] = col[:, :3] * (1 - den[:, None]) + OSB * den[:, None]
    # piel tapada por la ropa: se oculta para que no asome al doblar
    tg = np.array([x.split(".")[0] for x in own])
    Z = P[:, 2]
    cola_ = [i for i in range(len(t)) if t.T[i] == "tail"]
    lejos = np.linalg.norm(P - t.C[cola_[0]], axis=1) > 0.12
    oc = (
        np.isin(tg, ["columna", "clavicula", "brazo"])
        | ((tg == "pecho") & (Z < 0.84))
        | ((tg == "cuello") & (Z < 0.84))
        | ((tg == "antebrazo") & (Z > 0.655))
        | ((tg == "cadera") & lejos)
        | ((tg == "muslo") & (Z > 0.235))
    ) & suelto_no
    g = m.vertex_groups.new(name="bajo_la_ropa")
    g.add(np.flatnonzero(oc).tolist(), 1, "REPLACE")
    k_ = m.modifiers.get("Ocultar bajo la ropa") or m.modifiers.new("Ocultar bajo la ropa", "MASK")
    k_.vertex_group = g.name
    k_.invert_vertex_group = True
    m.modifiers.move(len(m.modifiers) - 1, 0)
    at.data.foreach_set("color", col.ravel())
    me.update()
    claves(rig, m, t, P, PZ)
    return c


def pesos_ropa(z, rig):
    t = F.load_tree(z)
    N = [b.name for b in rig.data.bones if b.use_deform]
    ix = {n: k for k, n in enumerate(N)}
    O = bpy.data.objects

    def it(me, ancho):
        E = aristas(me)
        P, _ = leer(me)
        h = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1).mean()
        return E, P, int(np.clip((ancho / h) ** 2, 4, 260))

    # camisa: tronco por altura; el bajo acompaña algo a los muslos
    me = O["CAMISA"].data
    E, P, k = it(me, 0.045)
    Z = P[:, 2]
    W = np.zeros((len(P), len(N)), np.float32)
    a = paso(0.47, 0.61, Z)
    b = paso(0.62, 0.78, Z)
    W[:, ix["cadera"]] = 1 - a
    W[:, ix["columna"]] = a * (1 - b)
    W[:, ix["pecho"]] = b
    q = 0.60 * (1 - paso(0.34, 0.50, Z))
    l = paso(-0.09, 0.09, P[:, 0])
    W *= (1 - q)[:, None]
    W[:, ix["muslo.L"]] += q * l
    W[:, ix["muslo.R"]] += q * (1 - l)
    for s, sd in ((".L", 1), (".R", -1)):
        c = 0.55 * paso(0.07, 0.14, P[:, 0] * sd) * paso(0.72, 0.84, Z)
        W *= (1 - c)[:, None]
        W[:, ix["clavicula" + s]] += c
    enlaza(O["CAMISA"], rig, N, W)
    # mangas: por el eje del brazo
    me = O["MANGAS"].data
    E, P, k = it(me, 0.022)
    own = np.full(len(P), "pecho", object)
    for s, sd in ((".L", 1), (".R", -1)):
        S = V((0.115 * sd, 0.010, 0.84))
        El = V((0.212 * sd, 0.010, 0.69))
        Wr = V((0.262 * sd, -0.012, 0.580))
        lado = P[:, 0] * sd > 0.03
        own[lado] = "clavicula" + s
        own[lado & ((P - S) @ unit(El - S) > 0.0)] = "brazo" + s
        own[lado & ((P - El) @ unit(unit(El - S) + unit(Wr - El)) > 0)] = "antebrazo" + s
    enlaza(O["MANGAS"], rig, N, suaviza(uno(own, N), E, k))
    me = O["CUELLO"].data
    P, _ = leer(me)
    W = np.zeros((len(P), len(N)), np.float32)
    W[:, ix["cuello"]] = 0.30 * paso(0.90, 0.96, P[:, 2])
    W[:, ix["pecho"]] = 1 - W[:, ix["cuello"]]
    enlaza(O["CUELLO"], rig, N, W)
    me = O["PANTALON"].data
    E, P, k = it(me, 0.040)
    own = np.full(len(P), "cadera", object)
    for s, sd in ((".L", 1), (".R", -1)):
        lado = P[:, 0] * sd > 0
        own[lado & (P[:, 2] < 0.335)] = "muslo" + s
        own[lado & (P[:, 2] < 0.200)] = "pierna" + s
    enlaza(O["PANTALON"], rig, N, suaviza(uno(own, N), E, k))


def pon(rig, **g):
    """Pose en grados: nombre con __ por punto, (x,y,z) en ejes del hueso."""
    for b in rig.pose.bones:
        b.matrix_basis.identity()
    for n, r in g.items():
        rig.pose.bones[n.replace("__", ".")].rotation_euler = [math.radians(x) for x in r]
    bpy.context.view_layer.update()


def claves(rig, m, t, P, PZ):
    """Parpadeo: cada párpado es una esfera, y la clave la lleva de abierta a cerrada."""
    me = m.data
    if me.shape_keys:
        m.shape_key_clear()
    m.shape_key_add(name="reposo", from_mix=False)
    CI = {
        "Parpado": ((0, 0, 0), 0.0090),
        "ParpadoS": ((0, 0, 0.005), 0.0107),
        "ParpadoI": ((0, 0, -0.012), 0.0042),
    }
    for s in (".L", ".R"):
        k = m.shape_key_add(name="parpadeo" + s, from_mix=False)
        k.value = 0
        Q = P.copy()
        o = next(i for n, q, _, i in PZ if n == "Ojo" and q == s)
        ec, R = t.C[o], t.R[o]
        for n, q, ids, i in PZ:
            if q == s and n in CI:
                Q[ids] = ec + V(CI[n][0]) + (P[ids] - t.C[i]) * ((R + CI[n][1]) / t.R[i])
        k.data.foreach_set("co", Q.astype(np.float32).ravel())
        d = k.driver_add("value").driver
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name = "los_dos"
        v.targets[0].id = rig
        v.targets[0].data_path = '["parpadeo"]'
        v = d.variables.new()
        v.name = "giro"
        v.type = "TRANSFORMS"
        q = v.targets[0]
        q.id = rig
        q.bone_target = "parpado" + s
        q.transform_type = "ROT_X"
        q.transform_space = "LOCAL_SPACE"
        d.expression = "min(1,max(0,max(los_dos,giro/0.6981)))"


def cara(rig):
    """Añade al esqueleto existente la lengua y el control de parpadeo, sin tocar las acciones."""
    d = rig.data
    activa(rig)
    bpy.ops.object.mode_set(mode="EDIT")
    pts = [(0, -0.165, 1.163), (0, -0.212, 1.163), (0, -0.256, 1.163), (0, -0.300, 1.163)]
    for k in (1, 2, 3):
        b = d.edit_bones.get(f"lengua.{k}") or d.edit_bones.new(f"lengua.{k}")
        b.head, b.tail = pts[k - 1], pts[k]
        b.align_roll(Vector((0, 0, 1)))
        b.parent = d.edit_bones["mandibula" if k == 1 else f"lengua.{k-1}"]
        b.use_connect = k > 1
    bpy.ops.object.mode_set(mode="OBJECT")
    for k in (1, 2, 3):
        b = d.bones[f"lengua.{k}"]
        d.collections["Cara"].assign(b)
        b.color.palette = "THEME06"
        rig.pose.bones[b.name].rotation_mode = "XYZ"
    for s in (".L", ".R"):
        d.bones["parpado" + s].use_deform = False
    if "parpadeo" not in rig:
        rig["parpadeo"] = 0.0
    rig.id_properties_ui("parpadeo").update(
        min=0,
        max=1,
        description="0: ojos abiertos; 1: cerrados. Para un solo ojo, gira parpado.L o parpado.R en X (40 grados = cerrado)",
    )
