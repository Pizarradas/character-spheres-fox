"""Las figuras de esferas: cuerpo, camisa, mangas, cuello y pantalón."""

from .comun import *

CORTE = []  # esferas donde la siguiente figura se separa en otra pieza
# Párpados abiertos: (desplazamiento desde el ojo, radio de más)
PAR_S = ((0.003, 0.022, 0.021), -0.0020)
PAR_I = ((0, 0, -0.012), -0.0160)


def figura(nombre, t, res, blend, smooth=4, join="PIECES"):
    wipe(nombre)
    bpy.ops.body_spheres.new(radius=0.05)
    ob = bpy.context.view_layer.objects.active
    ob.name = nombre
    s = ob.body_spheres
    t.J[:] = (-2, 0)
    for i in CORTE:
        t.J[i] = (1, 0)
    CORTE.clear()
    s.symmetry = t.is_symmetric()
    s.join = join
    s.blend = blend
    s.smooth = smooth
    s.resolution = res
    F.commit(ob, t)
    return ob


def raiz(c, r, tag):
    t = T.Tree()
    t._append(c, r, -1, 0, tag=tag)
    return t


def cap(ec, R, dr, a, p):
    """Esfera que asoma p y dibuja un disco de radio a sobre otra de radio R."""
    dr = unit(V(dr))
    h = math.sqrt(R * R - a * a)
    q = R + p - h
    r = (a * a + q * q) / (2 * q)
    return V(ec) + dr * (R + p - r), r


def cuerpo(res=420):
    t = raiz((0, 0.02, 0.42), 0.14, "torso")
    A = lambda p, c, r, tag, sym=True: t.add(p, c, r, sym, tag=tag)
    ch = A(0, (0, 0.015, 0.70), 0.115, "torso")
    nk = A(ch, (0, 0.0, 0.93), 0.082, "neck")
    sk = A(nk, (0, 0.0, 1.315), 0.292, "head")
    A(sk, (0.055, 0.0, 1.325), 0.280, "head")
    # mandíbula, hocico y mejillas en punta
    A(sk, (0, -0.110, 1.130), 0.130, "head")
    m = A(sk, (0, -0.245, 1.200), 0.088, "head")
    A(m, (0, -0.362, 1.200), 0.046, "head")
    bf = A(m, (0.050, -0.275, 1.200), 0.062, "head")
    A(bf, (0.026, -0.350, 1.196), 0.038, "head")  # belfos
    mand = [A(sk, (0, -0.110, 1.140), 0.080, "head")]  # bisagra, dentro de la cabeza
    j = A(mand[0], (0, -0.195, 1.120), 0.092, "head")  # mandíbula: pieza propia, en U
    f = A(j, (0, -0.285, 1.130), 0.054, "head")
    k = f
    for u in np.linspace(0, 1, 14):  # labio inferior: arco continuo
        q = [
            float(np.interp(u, (0, 0.33, 0.7, 1), v))
            for v in (
                (0, 0.043, 0.080, 0.100),
                (-0.322, -0.302, -0.255, -0.212),
                (1.139, 1.141, 1.153, 1.172),
                (0.043, 0.044, 0.044, 0.036),
            )
        ]
        k = A(k if u else f, q[:3], q[3], "head")
    for u in np.linspace(0, 1, 9):
        t.add_volume(
            j,
            (0.030 * (1 - 0.25 * u), -0.175 - 0.118 * u, 1.190 - 0.002 * u),
            0.050 - 0.008 * u,
            True,
            -1,
            name="Boca hueca",
        )
    c = A(sk, (0.215, -0.075, 1.185), 0.128, "head")
    k = A(c, (0.335, -0.050, 1.165), 0.070, "head")
    A(k, (0.455, -0.020, 1.175), 0.010, "head")
    k = A(c, (0.290, -0.035, 1.105), 0.055, "head")
    A(k, (0.385, -0.015, 1.070), 0.009, "head")
    # orejas anchas: tres cadenas que se juntan en la punta, con hueco delante
    e0, e1 = V((0.205, 0.02, 1.52)), V((0.350, 0.035, 1.885))
    ax = unit(e1 - e0)
    sd = unit(np.cross(ax, (0, 1, 0)))
    b = A(sk, e0, 0.085, "ear")
    k = b
    for f, r in ((0.35, 0.070), (0.70, 0.040), (1.0, 0.012)):
        k = A(k, e0 + (e1 - e0) * f, r, "ear")
    for sg in (-1, 1):
        k = b
        for f, r, w in (
            (0.02, 0.064, 0.080),
            (0.38, 0.050, 0.066),
            (0.70, 0.031, 0.034),
            (0.92, 0.016, 0.008),
        ):
            k = A(k, e0 + (e1 - e0) * f + sd * w * sg, r, "ear")
    for f in np.linspace(0.17, 0.78, 24):
        r = np.interp(f, (0, 0.35, 0.8), (0.092, 0.080, 0.026))
        hy = -np.interp(f, (0, 0.35, 0.8), (0.100, 0.088, 0.034))
        t.add_volume(b, e0 + (e1 - e0) * f + V((0, hy, 0)), r, True, -1, name="Hueco")
    # flequillo de punta
    for x, y, z, dx, dy, h, r in (
        (0, -0.075, 1.590, 0.018, -0.045, 0.085, 0.034),
        (0.052, -0.055, 1.588, 0.050, -0.030, 0.070, 0.030),
        (-0.050, -0.055, 1.588, -0.030, -0.030, 0.068, 0.030),
        (0.0, 0.01, 1.60, -0.02, 0.02, 0.055, 0.032),
    ):
        k = A(sk, (x, y, z), r, "head", False)
        A(k, (x + dx, y + dy, z + h), 0.006, "head", False)
    # brazos cortos y manos
    k = A(ch, (0.115, 0.01, 0.84), 0.055, "shoulder")
    k = A(k, (0.212, 0.010, 0.69), 0.044, "arm")
    k = A(k, (0.262, -0.012, 0.580), 0.040, "arm")
    # palma ancha; cada dedo: nudillo, articulación y yema, en abanico
    h = A(k, (0.274, -0.026, 0.524), 0.043, "hand")
    A(h, (0.272, -0.058, 0.510), 0.036, "hand")
    A(h, (0.274, 0.004, 0.508), 0.035, "hand")  # ancho de la palma
    for y, yt, x, l in (
        (-0.081, -0.112, 0.272, 0.080),
        (-0.026, -0.029, 0.280, 0.090),
        (0.029, 0.056, 0.276, 0.078),
    ):
        q = h
        for f, r in ((0, 0.0235), (0.52, 0.0225), (1, 0.0210)):
            q = A(q, (x - 0.012 * f * f, y + (yt - y) * f, 0.474 - l * f), r, "hand")
    q = A(h, (0.252, -0.078, 0.535), 0.0260, "hand")
    q = A(q, (0.226, -0.116, 0.514), 0.0235, "hand")
    A(q, (0.210, -0.143, 0.484), 0.0215, "hand")
    # piernas y pies
    k = A(0, (0.095, 0.015, 0.34), 0.09, "hip")
    k = A(k, (0.112, 0.012, 0.20), 0.054, "leg")
    k = A(k, (0.116, 0.022, 0.085), 0.047, "foot")
    f = A(k, (0.120, -0.040, 0.055), 0.055, "foot")
    for dx in (-0.036, 0, 0.036):
        A(f, (0.122 + dx, -0.098 + abs(dx) * 0.35, 0.034), 0.030, "foot")
    # cola enorme, algo ladeada
    k = 0
    for x, y, z, r in (
        (0.02, 0.17, 0.36, 0.052),
        (0.06, 0.29, 0.33, 0.120),
        (0.13, 0.45, 0.37, 0.200),
        (0.21, 0.60, 0.49, 0.188),
        (0.265, 0.69, 0.67, 0.100),
        (0.290, 0.725, 0.84, 0.010),
    ):
        k = A(k, (x, y, z), r, "tail", False)
    # cara, apoyada en la piel real
    body = t.copy()
    body.J[:] = (-2, 0)
    body.J[mand[0]] = (1, 0)
    vv, ff, gg = pc.pieces_mesh(body, 220, 0.42, 4, 1.0)
    bvh = BVHTree.FromPolygons(vv.tolist(), ff.tolist())

    def ray(x, z):
        h = bvh.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
        return V(h[0]) if h[0] else None

    P = lambda c, r, n, sym=True: t.add_volume(sk, c, r, sym, 2, name=n)
    R = 0.122
    ec = V((0.128, ray(0.128, 1.322)[1] + R - 0.036, 1.322))
    dr = (0.20, -0.98, 0.0)
    P(ec, R, "Ojo")
    P(ec + V((0.003, 0.0185, 0.0185)), R + 0.0012, "Parpado")
    P(ec + V(PAR_S[0]), R + PAR_S[1], "ParpadoS")
    P(ec + V(PAR_I[0]), R + PAR_I[1], "ParpadoI")
    for a, p, n in ((0.080, 0.0022, "Iris"), (0.062, 0.0042, "Pupila")):
        P(*cap(ec, R, dr, a, p), n)
    # el brillo cae al mismo lado en los dos ojos
    for s in (1, -1):
        for d, a in (((0.20 * s + 0.17, -0.95, 0.23), 0.0145), ((0.20 * s - 0.20, -0.95, -0.20), 0.0075)):
            c_, r_ = cap(ec * (s, 1, 1), R, d, a, 0.0056)
            P(c_, r_, "Brillo", False)
    P((0, -0.408, 1.226), 0.029, "Nariz")
    [P((x, -0.408 + x * 0.25, 1.226 + x * 0.15), 0.029 - x * 0.18, "Nariz") for x in (0.006, 0.012, 0.018)]
    for u in np.linspace(0, 1, 26):
        q = ray(0.085 + 0.075 * u, 1.492 + 0.014 * math.sin(u * math.pi) - 0.004 * u)
        P(q + V((0, 0.008, 0)), 0.0265 * (1 - 0.8 * (u - 0.45) ** 2), "Ceja")
    CORTE[:] = [mand[0]]
    # dientes y lengua: en reposo quedan dentro de hocico y mandíbula
    g0 = np.bincount(gg).argmax()
    cab = BVHTree.FromPolygons(vv.tolist(), ff[gg == g0].tolist())
    man = BVHTree.FromPolygons(vv.tolist(), ff[gg != g0].tolist())
    D_ = [
        unit(V((math.cos(a_) * math.cos(b_), math.sin(a_) * math.cos(b_), math.sin(b_))))
        for a_ in np.linspace(0, 2 * math.pi, 12, False)
        for b_ in (-1.5, -0.8, -0.3, 0.3, 0.8)
    ]

    def dentro(bv, p):
        h = bv.find_nearest(Vector(p))
        return (V(p) - V(h[0])) @ V(h[1]) < -0.0012

    tapado = lambda c_, q: all(dentro(cab, c_ + d_ * q) or dentro(man, c_ + d_ * q) for d_ in D_)

    def frente(bv, x, z, y0=-1):
        h = bv.ray_cast(Vector((x, y0, z)), Vector((0, 1, 0)))[0]
        return h.y if h else 9.0

    def baja(bv, x, y):
        h = bv.ray_cast(Vector((x, y, 1.32)), Vector((0, 0, -1)))[0]
        return h.z if h else None

    SUP = []
    for n, (x, q) in enumerate(((0.0115, 0.0118), (0.0335, 0.0108), (0.0540, 0.0100), (0.0725, 0.0090))):
        zl = max(
            (z_ for z_ in np.arange(1.10, 1.21, 0.001) if frente(man, x, z_) < frente(cab, x, z_)),
            default=None,
        )
        if zl is None:
            continue
        for dz in np.arange(0.006, 0.060, 0.001):
            c_ = V((x, frente(cab, x, zl - dz) + 0.30 * q, zl - dz))
            if c_[1] < -0.15 and tapado(c_, q):
                P(c_, q, "DienteS")
                SUP.append((n, c_, q))
                break
        if n == 2 and SUP and SUP[-1][0] == 2:  # colmillo
            for f in np.linspace(0.1, 1, 8):
                p_ = SUP[-1][1] + V((0, 0.004, -0.018)) * f
                if tapado(p_, q * (1 - 0.62 * f)):
                    P(p_, q * (1 - 0.62 * f), "DienteS")
    INF = 0
    for x, q in ((0.0088, 0.0094), (0.0262, 0.0090), (0.0430, 0.0084)):  # abajo: en lo alto del borde, juntos
        op = []
        for y in np.arange(-0.350, -0.24, 0.002):
            z_ = baja(man, x, y)
            if z_ and tapado(V((x, y, z_ - 0.001)), q):
                op.append((z_, y))
        if op:
            z_ = max(o_[0] for o_ in op)
            y = max(y_ for q_, y_ in op if q_ > z_ - 0.0015)
            P((x, y + 0.002, z_ - 0.001), q, "DienteI")
            INF += 1
    for u in np.linspace(0, 1, 30):
        y = -0.165 - 0.142 * u
        q = 0.0245 - 0.0065 * u**3
        x = 0.0165 * (1 - 0.3 * u**2)
        z_ = (baja(man, 0, y) or 1.145) + 0.012
        for _ in range(14):
            if tapado(V((x, y, z_)), q):
                break
            z_ -= 0.001
        P((x, y, z_), q, "Lengua")
    print("dientes", len(SUP), INF)
    return figura("ZORRO_esferas", t, res, 0.42, 8)


def camisa(res=330):
    t = raiz((0, 0.012, 0.70), 0.160, "torso")
    A = lambda p, c, r, sym=True: t.add(p, c, r, sym, tag="torso")
    c = A(0, (0, 0.012, 0.82), 0.128)
    A(c, (0, 0.005, 0.905), 0.092)
    A(c, (0.062, 0.012, 0.820), 0.095)
    b = A(0, (0, 0.012, 0.55), 0.192)
    b = A(b, (0, 0.012, 0.42), 0.214)
    b = A(b, (0, 0.012, 0.30), 0.226)
    vol = lambda h, c, r: t.add_volume(h, c, r, True, -1, name="Corte")
    vol(b, (0, 0.012, -0.43), 0.80)  # bajo
    for z, r in np.c_[np.linspace(0.350, 0.520, 24), np.linspace(0.060, 0.004, 24)]:
        vol(b, (0, -0.222, z), r)  # abertura
    vol(c, (0, -0.115, 0.945), 0.066)
    vol(c, (0, -0.128, 0.885), 0.030)
    vol(c, (0, -0.03, 1.03), 0.092)
    return figura("CAMISA_esferas", t, res, 0.08, 8)


def mangas(res=380):
    t = raiz((0, 0.012, 0.83), 0.050, "torso")
    A = lambda p, c, r: t.add(p, c, r, True, tag="arm")
    s = A(0, (0.120, 0.012, 0.828), 0.080)
    s = A(s, (0.203, 0.010, 0.728), 0.078)
    s = A(s, (0.246, 0.0, 0.640), 0.080)
    s = A(s, (0.268, -0.008, 0.580), 0.072)
    d = unit(V((0.268, -0.008, 0.580)) - V((0.246, 0.0, 0.640)))
    cc = V((0.251, -0.0015, 0.627))
    for f in np.linspace(0, 0.13, 8):
        t.add_volume(s, cc + d * (0.062 + f), 0.066 + 0.12 * f, True, -1, name="Corte")
    u = unit(np.cross(d, (0, 1, 0)))
    w = np.cross(d, u)
    for h, rr in ((0, 0.0765), (-0.018, 0.0775)):  # vuelta del puño
        k = None
        for j in range(37):
            a = 2 * math.pi * j / 36
            k = A(s if k is None else k, cc + d * h + (u * math.cos(a) + w * math.sin(a)) * rr, 0.0125)
    return figura("MANGAS_esferas", t, res, 0.25, 14)


def cuello(res=170):
    # cuello de camisa: hilera que rodea la nuca y cae en dos picos delante
    t = raiz((0, 0.092, 0.945), 0.017, "neck")
    k = 0
    kk = 0
    pts = [
        (math.sin(a) * 0.100, 0.092 - 0.100 * (1 - math.cos(a)) * 0.93, 0.945 - 0.030 * (a / 2.6))
        for a in np.linspace(0.08, 2.6, 38)
    ]
    k = 0
    for n, p in enumerate(pts):
        p = V(p)
        k = t.add(k, p, 0.017, True, tag="neck")
        q = k
        out = unit(V((p[0], p[1] - 0.0, 0)))
        L = 0.030 + 0.050 * max(0, (n - 21) / 16) ** 1.3
        fr = max(0, (n - 21) / 16)
        for f in np.linspace(0.2, 1, 6):
            q = t.add(
                q,
                p + out * (0.035 * f * (1 - 0.2 * fr)) + V((0.028 * fr * f, -0.018 * fr * f, -L * f)),
                0.0150 * (1 - 0.25 * f),
                True,
                tag="neck",
            )
    return figura("CUELLO_esferas", t, res, 0.9, 45)


def pantalon(res=230):
    t = raiz((0, 0.018, 0.42), 0.150, "torso")
    A = lambda p, c, r, tag="leg": t.add(p, c, r, True, tag=tag)
    A(0, (0.050, 0.018, 0.41), 0.145, "torso")
    k = A(0, (0.102, 0.014, 0.315), 0.112, "hip")
    k = A(k, (0.118, 0.006, 0.235), 0.100)
    k = A(k, (0.118, 0.010, 0.185), 0.076)
    A(k, (0.117, 0.014, 0.130), 0.062)
    t.add_volume(k, (0.117, 0.014, 0.030), 0.125, True, -1, name="Corte")
    c = V((0.117, 0.012, 0.166))
    q = k
    for j in range(23):
        a = 2 * math.pi * j / 22
        q = A(q if j else k, c + V((math.cos(a), math.sin(a), 0)) * 0.062, 0.0125)
    return figura("PANTALON_esferas", t, res, 0.30, 5)


def dedos(t, sd=1):
    """[[nudillo, articulación, yema]...] de la mano de un lado; el último es el pulgar."""
    lados = t.sides()
    pa = next(i for i in range(len(t)) if t.T[i] == "hand" and t.T[int(t.P[i])] == "arm" and lados[i] == sd)
    out = []
    for i in t.links_from(pa):
        c = [i]
        while t.links_from(c[-1]):
            c.append(t.links_from(c[-1])[0])
        if len(c) > 2:
            out.append(c)
    return pa, out
