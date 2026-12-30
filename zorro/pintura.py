"""Materiales y color por zonas."""

from .comun import *


def mat(name, col, rough=0.55, emit=0, vc=False, sss=0, coat=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = next(x for x in nt.nodes if x.type == "BSDF_PRINCIPLED")
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Coat Weight"].default_value = coat
    p.inputs["Subsurface Weight"].default_value = sss
    p.inputs["Subsurface Scale"].default_value = 0.03
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = emit
    if vc:
        a = next((x for x in nt.nodes if x.type == "VERTEX_COLOR"), None) or nt.nodes.new(
            "ShaderNodeVertexColor"
        )
        a.layer_name = "Color"
        nt.links.new(a.outputs[0], p.inputs["Base Color"])
    m.diffuse_color = (*col, 1)
    return m


def pinta(z, m):
    t = F.load_tree(z)
    me = m.data
    P, Nn = leer(me)
    n = len(P)
    fs = np.empty(len(me.polygons), np.int32)
    me.attributes[".sculpt_face_set"].data.foreach_get("value", fs)
    lv = np.empty(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    fv = lv.reshape(-1, 4)
    mats = [
        mat("zorro_piel", NAR, 0.65, vc=True, sss=0.05),
        mat("zorro_ojo", (0.97, 0.95, 0.90), 0.15, coat=1),
        mat("zorro_iris", (0.105, 0.205, 0.022), 0.2, coat=1),
        mat("zorro_pupila", (0.022, 0.007, 0.010), 0.12, coat=1),
        mat("zorro_brillo", (1, 1, 1), 0.2, emit=1.5),
        mat("zorro_parpado", (0.045, 0.012, 0.014), 0.5),
        mat("zorro_nariz", (0.052, 0.026, 0.068), 0.28, coat=0.5),
        mat("zorro_boca", (0.16, 0.03, 0.03), 0.7),
        mat("zorro_ceja", CRE, 0.65),
        mat("zorro_lengua", (0.62, 0.12, 0.13), 0.35, coat=0.3),
        mat("zorro_diente", (0.95, 0.92, 0.84), 0.25, coat=0.5),
        mat("zorro_parpado_piel", NAR, 0.65, sss=0.05),
    ]
    slot = dict(
        Ojo=1,
        Iris=2,
        Pupila=3,
        Brillo=4,
        Parpado=5,
        Nariz=6,
        Boca=7,
        Ceja=8,
        Lengua=9,
        DienteS=10,
        DienteI=10,
        ParpadoS=11,
        ParpadoI=11,
    )
    me.materials.clear()
    [me.materials.append(x) for x in mats]
    loose = [i for i in range(len(t)) if t.V[i] == 2]
    LC, LR = t.C[loose], t.R[loose]
    mi = np.zeros(len(fs), np.int32)
    gs, cn = np.unique(fs, return_counts=True)
    piel = gs[np.argmax([np.ptp(P[np.unique(fv[fs == g])][:, 2]) for g in gs])]
    vb = np.zeros(n, bool)
    vb[np.unique(fv[fs == piel])] = True
    mandi = np.zeros(n, bool)
    for g in gs:
        if g == piel:
            continue
        f = fs == g
        ids = np.unique(fv[f])
        q = P[ids]
        if np.linalg.norm((q.min(0) + q.max(0)) / 2 - V((0, -0.21, 1.12))) < 0.07 and np.ptp(q[:, 0]) > 0.15:
            mandi[ids] = True
            continue
        e = np.linalg.norm((q.min(0) + q.max(0)) / 2 - LC, axis=1) + np.abs(np.ptp(q, axis=0).max() / 2 - LR)
        mi[f] = slot[t.N[loose[int(np.argmin(e))]]]
    me.polygons.foreach_set("material_index", mi)
    best = np.full(n, 9.0)
    own = np.zeros(n, int)
    for p, i in t.segments():
        d = t.C[i] - t.C[p]
        u = np.clip((P - t.C[p]) @ d / max(d @ d, 1e-9), 0, 1)
        e = np.linalg.norm(P - t.C[p] - u[:, None] * d, axis=1) - (t.R[p] * (1 - u) + t.R[i] * u)
        b = e < best
        best[b] = e[b]
        own[b] = i
    tag = np.array(t.T, object)[own]
    col = np.tile(NAR, (n, 1))
    I = lambda *a: np.isin(tag, a)

    def mez(w, c):
        col[:] = col * (1 - w[:, None]) + c * w[:, None]

    X, Y, Z = np.abs(P[:, 0]), P[:, 1], P[:, 2]
    zb = np.interp(
        X, [0, 0.03, 0.08, 0.16, 0.26, 0.36, 0.46], [1.205, 1.215, 1.232, 1.222, 1.205, 1.185, 1.178]
    )
    mez(
        I("head", "neck", "torso", "shoulder")
        * (1 - paso(-0.005, 0.005, Z - zb))
        * (
            1
            - paso(
                -0.006,
                0.006,
                Y + 0.035 - 0.06 * np.clip((X - 0.2) / 0.25, 0, 1) - 0.075 * (1 - paso(1.02, 1.10, Z)),
            )
        )
        * (Z > 0.5),
        CRE,
    )
    # orejas: hueco crema y punta oscura en degradado
    e0, e1 = V((0.205, 0.02, 1.52)), V((0.350, 0.035, 1.885))
    ex = unit(e1 - e0)
    sd = unit(np.cross(ex, (0, 1, 0)))
    q = P * V((1, 1, 1))
    q[:, 0] = X
    q = q - e0
    f = q @ ex / np.linalg.norm(e1 - e0)
    la = np.abs(q @ sd)
    borde = np.interp(f, (-0.12, 0.0, 0.35, 0.72, 0.84), (0.030, 0.074, 0.064, 0.026, -0.012))
    hu = (
        paso(-0.003, 0.003, borde - la)
        * paso(-0.03, -0.015, f)
        * (q[:, 1] < 0.03)
        * (q[:, 1] > -0.085)
        * (Nn[:, 1] < 0.25)
        * I("ear", "head")
    )
    ear = (Z > 1.50) & (X > 0.08) & I("ear")
    mez(ear * paso(1.66, 1.80, Z + 0.10 * (X - 0.3)), OSC)
    mez(hu, CRE)
    mez(I("arm", "hand", "leg", "foot").astype(float), OSC)
    # línea de la boca: donde la mandíbula se mete bajo el hocico
    if mandi.any():
        col[mandi] = CRE
        F0 = fv[fs == piel]
        bv = BVHTree.FromPolygons(P.tolist(), F0.tolist())
        for i in np.flatnonzero(mandi & (Z > 1.08) & (Y < -0.12)):
            h = bv.find_nearest(Vector(P[i]))
            w = 0.0065 * (1 - float(paso(0.095, 0.130, X[i])))
            e = (V(P[i]) - V(h[0])) @ V(h[1])
            k = float((1 - paso(w * 0.3, w * 1.7 + 1e-5, e)) * paso(1.128, 1.140, h[0][2]))
            col[i] = CRE * (1 - k) + V((0.16, 0.03, 0.03)) * k
    # punta de la cola en picos
    ax = unit(
        t.C[[i for i in range(len(t)) if t.T[i] == "tail"][-1]]
        - t.C[[i for i in range(len(t)) if t.T[i] == "tail"][-3]]
    )
    i3 = [i for i in range(len(t)) if t.T[i] == "tail"][-3]
    r_ = P - t.C[i3]
    e1 = unit(np.cross(ax, (1, 0, 0)))
    e2 = np.cross(ax, e1)
    an = np.arctan2(r_ @ e1, r_ @ e2)
    saw = np.abs(((an * 6 / (2 * math.pi)) % 1) * 2 - 1)
    mez(I("tail") * paso(-0.005, 0.005, r_ @ ax - 0.035 - 0.075 * saw + 0.02 * np.sin(an * 2)), CRE)
    cols(me, col)


def ropa():
    out = []
    for src, name, c in (
        ("CAMISA_esferas", "CAMISA", TEL),
        ("MANGAS_esferas", "MANGAS", TEL),
        ("CUELLO_esferas", "CUELLO", TEL * 1.04),
        ("PANTALON_esferas", "PANTALON", PAN),
    ):
        m = malla(bpy.data.objects[src], name)
        me = m.data
        me.materials.clear()
        me.materials.append(mat("zorro_" + name.lower(), c, 0.85, vc=True))
        P, N = leer(me)
        col = np.tile(c, (len(P), 1))
        if name == "CAMISA":  # tapeta de la botonadura
            w = (
                (1 - paso(0.0022, 0.0042, np.abs(P[:, 0] - 0.020)))
                * (N[:, 1] < -0.2)
                * (P[:, 2] < 0.90)
                * (P[:, 2] > 0.35)
            )
            col = col * (1 - w[:, None] * 0.45)
        cols(me, col)
        out.append(len(P))
    return out
