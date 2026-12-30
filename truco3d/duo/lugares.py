"""Lugares de los partidos (25/12, Valentín: "un lugar distinto en cada partido"). Técnicas del video de Instagram que él
pasó (relieve, texturas procedurales, follaje, copias, sombras suaves, luz a través de las hojas, reflejos, agua con olas,
bruma y luces con brillo), con una escena propia. Todo sale de fórmulas con semilla fija: nada salta entre cuadros.

Los jugadores están en x = -/+ y la cámara siempre del lado de -Y, así que el paisaje va de y > 0.
"""
import math
from base import *

USADOS = {"patio con parrilla": "partidos hasta el 24/12", "campo": "sonnet1 (26/12)", "parque": "gemini3 (29/12)", "bodegon": "haiku1 (30/12)"}
HORAS = ("dorada", "ocaso", "noche")


# ---------------------------------------------------------------- copias por miles
def copias(nombre, pts, giros, escalas, objs, cual=None):
    """Instance on Points con giro, tamaño y modelo por punto (objs = lista de objetos modelo, quedan ocultos)."""
    n = len(pts)
    me = bpy.data.meshes.new(nombre); me.from_pydata([tuple(p) for p in pts], [], [])
    for nom, tipo, dat, campo in (("giro", "FLOAT_VECTOR", giros, "vector"), ("esc", "FLOAT", escalas, "value"), ("cual", "INT", cual if cual is not None else np.arange(n) % len(objs), "value")):
        a = me.attributes.new(nom, tipo, "POINT"); a.data.foreach_set(campo, np.asarray(dat).ravel())
    o = bpy.data.objects.new(nombre, me); bpy.context.scene.collection.objects.link(o)
    c = bpy.data.collections.new(nombre + "_modelos"); bpy.context.scene.collection.children.link(c)
    for m in objs:
        for cc in list(m.users_collection): cc.objects.unlink(m)
        c.objects.link(m)
    ng = bpy.data.node_groups.new(nombre, "GeometryNodeTree")
    ng.interface.new_socket("G", in_out="INPUT", socket_type="NodeSocketGeometry"); ng.interface.new_socket("G", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes.new; L = ng.links.new
    gi, go = N("NodeGroupInput"), N("NodeGroupOutput")
    ip = N("GeometryNodeInstanceOnPoints"); ci = N("GeometryNodeCollectionInfo")
    ci.inputs["Collection"].default_value = c; ci.inputs["Separate Children"].default_value = True; ci.inputs["Reset Children"].default_value = True
    def atr(nom, tipo):
        a = N("GeometryNodeInputNamedAttribute"); a.data_type = tipo; a.inputs["Name"].default_value = nom; return a.outputs[0]
    er = N("FunctionNodeEulerToRotation")
    L(atr("giro", "FLOAT_VECTOR"), er.inputs[0]); L(gi.outputs[0], ip.inputs["Points"]); L(ci.outputs[0], ip.inputs["Instance"])
    ip.inputs["Pick Instance"].default_value = True
    L(atr("cual", "INT"), ip.inputs["Instance Index"]); L(er.outputs[0], ip.inputs["Rotation"]); L(atr("esc", "FLOAT"), ip.inputs["Scale"])
    L(ip.outputs[0], go.inputs[0])
    md = o.modifiers.new("c", "NODES"); md.node_group = ng
    lc = bpy.context.view_layer.layer_collection.children[c.name]; lc.exclude = True
    return o


def ruido2(x, y, semilla=0):
    """Ruido suave barato y repetible (suma de senos), entre -1 y 1."""
    r = np.random.default_rng(semilla); s = 0
    for i in range(7):
        f = 1.0 * 1.7 ** i; a = r.random() * 6.28; p = r.random(2) * 6.28
        s = s + np.sin(f * (x * math.cos(a) + y * math.sin(a)) + p[0]) * 0.62 ** i
    return s / 2.4


# ---------------------------------------------------------------- materiales con translucidez (luz a través de la hoja)
def mat_hoja(nombre, c1, c2, trans=0.5, rug=0.55):
    m = bpy.data.materials.new(nombre); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; out = nt.nodes["Material Output"]
    oi = nt.nodes.new("ShaderNodeObjectInfo"); r = rampa(nt, [(0.0, c1), (1.0, c2)])
    nt.links.new(oi.outputs["Random"], r.inputs[0]); nt.links.new(r.outputs[0], ent(b, "Base Color")); ent(b, "Roughness").default_value = rug
    t = nt.nodes.new("ShaderNodeBsdfTranslucent"); nt.links.new(r.outputs[0], t.inputs[0])
    mx = nt.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = trans
    nt.links.new(b.outputs[0], mx.inputs[1]); nt.links.new(t.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def mata(nombre, m, hojas, alto, ancho, abre, rng, espiga=None):
    """Una mata de pasto: hojas angostas que se curvan."""
    vs, fs = [], []
    for _ in range(hojas):
        a = rng.random() * 6.283; r0 = rng.random() ** 0.5 * abre * 0.35; h = alto * (0.55 + 0.5 * rng.random()); inc = abre * (0.4 + rng.random()); g = rng.random() * 6.283
        b = np.array([math.cos(a) * r0, math.sin(a) * r0, 0]); d = np.array([math.cos(a), math.sin(a), 0]); l = np.array([math.cos(g), math.sin(g), 0]) * ancho
        i0 = len(vs)
        for j in range(5):
            q = j / 4; p = b + d * inc * q ** 1.9 + np.array([0, 0, h * (q - 0.18 * q ** 3)]); w = (1 - q ** 1.6) * 0.92 + 0.08
            vs += [p - l * w, p + l * w]
        fs += [(i0 + 2 * j, i0 + 2 * j + 1, i0 + 2 * j + 3, i0 + 2 * j + 2) for j in range(4)]
    return malla(nombre, vs, fs, m)


def madera(nombre, c1, c2, c3, escala=(1, 1, 1), rug=0.6, capa=0.0, fibra=14.0):
    m = bpy.data.materials.new(nombre); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = escala
    oi = nt.nodes.new("ShaderNodeObjectInfo"); mu = nt.nodes.new("ShaderNodeVectorMath"); mu.operation = "ADD"
    nt.links.new(tc.outputs["Object"], mu.inputs[0]); nt.links.new(oi.outputs["Random"], mu.inputs[1]); nt.links.new(mu.outputs[0], mp.inputs[0])
    n1 = nt.nodes.new("ShaderNodeTexNoise"); ent(n1, "Scale").default_value = fibra; ent(n1, "Detail").default_value = 9; ent(n1, "Distortion").default_value = 0.6
    nt.links.new(mp.outputs[0], ent(n1, "Vector"))
    r = rampa(nt, [(0.30, c1), (0.52, c2), (0.70, c3)]); nt.links.new(n1.outputs[0], r.inputs[0])
    nt.links.new(r.outputs[0], ent(b, "Base Color")); ent(b, "Roughness").default_value = rug; ent(b, "Coat Weight").default_value = capa; ent(b, "Coat Roughness").default_value = 0.25
    bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.35; ent(bu, "Distance").default_value = 0.003
    nt.links.new(n1.outputs[0], ent(bu, "Height")); nt.links.new(bu.outputs[0], ent(b, "Normal"))
    return m


def tubo(p, q, r, m, r2=None, n=12, padre=None):
    v, f = capsula(p, q, r, r2, n)
    return malla("tubo", v, f, m, padre=padre)


# ---------------------------------------------------------------- cielo
def cielo(hora, sol_az=-0.035, otro=None):
    """Mundo: degradé por altura, resplandor alrededor del sol y nubes finas; de noche, estrellas. otro = colores de un lugar
    que no quiere los de siempre: dict(rampa, halo, nube, alto del sol)."""
    ot = otro or {}
    w = bpy.data.worlds.new("cielo_" + hora); bpy.context.scene.world = w; nt = w.node_tree; bg = nt.nodes["Background"]
    N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"], sp.inputs[0])
    P = dict(dorada=[(0.0, (0.80, 0.42, 0.17)), (0.035, (0.90, 0.50, 0.21)), (0.12, (0.66, 0.46, 0.34)), (0.26, (0.26, 0.37, 0.55)), (0.75, (0.07, 0.17, 0.42))],
             ocaso=[(0.0, (0.62, 0.16, 0.06)), (0.04, (0.70, 0.20, 0.08)), (0.13, (0.42, 0.17, 0.18)), (0.32, (0.12, 0.10, 0.20)), (0.75, (0.03, 0.045, 0.13))],
             noche=[(0.0, (0.030, 0.040, 0.075)), (0.06, (0.022, 0.034, 0.075)), (0.20, (0.010, 0.019, 0.052)), (0.75, (0.004, 0.008, 0.026))])[hora]
    r = rampa(nt, ot.get("rampa", P)); L(sp.outputs["Z"], r.inputs[0])
    sd = Vector((math.sin(sol_az), math.cos(sol_az), ot.get("alto", {"dorada": 0.075, "ocaso": 0.0, "noche": 0.42}[hora]))).normalized()
    no = N("ShaderNodeVectorMath"); no.operation = "NORMALIZE"; L(tc.outputs["Generated"], no.inputs[0])
    dt = N("ShaderNodeVectorMath"); dt.operation = "DOT_PRODUCT"; L(no.outputs[0], dt.inputs[0]); dt.inputs[1].default_value = sd
    halo = dict(dorada=[(0.0, (0, 0, 0)), (0.70, (0, 0, 0)), (0.95, (0.38, 0.19, 0.06)), (0.992, (1.0, 0.62, 0.26)), (0.9985, (1.0, 0.86, 0.58)), (0.9992, (1, 1, 0.9))],
                ocaso=[(0.0, (0, 0, 0)), (0.72, (0, 0, 0)), (0.96, (0.34, 0.09, 0.025)), (1.0, (0.90, 0.30, 0.07))],
                noche=[(0.0, (0, 0, 0)), (0.90, (0, 0, 0)), (0.99, (0.02, 0.028, 0.045)), (0.99925, (0.09, 0.11, 0.15)), (0.9994, (0.95, 0.95, 0.86))])[hora]
    h = rampa(nt, ot.get("halo", halo)); L(dt.outputs["Value"], h.inputs[0])
    # nubes: ruido estirado proyectado en un plano alto
    dv = N("ShaderNodeVectorMath"); dv.operation = "DIVIDE"; cm = N("ShaderNodeCombineXYZ")
    zz = N("ShaderNodeMath"); zz.operation = "ADD"; zz.inputs[1].default_value = 0.10; L(sp.outputs["Z"], zz.inputs[0])
    for i in range(3): L(zz.outputs[0], cm.inputs[i])
    L(tc.outputs["Generated"], dv.inputs[0]); L(cm.outputs[0], dv.inputs[1])
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 1.5, 0.0); mp.inputs["Location"].default_value = (3.1, 1.7, 0); L(dv.outputs[0], mp.inputs[0])
    nb = N("ShaderNodeTexNoise"); ent(nb, "Scale").default_value = 1.15; ent(nb, "Detail").default_value = 8; ent(nb, "Roughness").default_value = 0.58; ent(nb, "Distortion").default_value = 0.35; L(mp.outputs[0], ent(nb, "Vector"))
    c0, c1 = dict(dorada=(0.46, 0.64), ocaso=(0.47, 0.70), noche=(0.52, 0.80))[hora]
    rn = rampa(nt, [(c0, (0, 0, 0)), (c1, (1, 1, 1))]); L(nb.outputs[0], rn.inputs[0])
    rz = rampa(nt, [(0.02, (0, 0, 0)), (0.12, (1, 1, 1)), (0.6, (0.7, 0.7, 0.7)), (0.9, (0.2, 0.2, 0.2))]); L(sp.outputs["Z"], rz.inputs[0])
    def mez(modo, a, b, fac=1.0):
        x = N("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = modo; x.clamp_result = False
        ent(x, "Factor_Float").default_value = 1.0
        if isinstance(fac, (int, float)): ent(x, "Factor_Float").default_value = fac
        else: L(fac, ent(x, "Factor_Float"))
        for s, v in ((ent(x, "A_Color"), a), (ent(x, "B_Color"), b)):
            if isinstance(v, tuple): s.default_value = (*v, 1)
            else: L(v, s)
        return ent2(x, "Result_Color")
    def ent2(n, nom):
        return [s for s in n.outputs if s.identifier == nom][0]
    fac = mez("MULTIPLY", rn.outputs[0], rz.outputs[0])
    cn = dict(dorada=(1.55, 0.72, 0.34), ocaso=(0.85, 0.17, 0.12), noche=(0.020, 0.027, 0.050))[hora]
    cn = ot.get("nube", cn)
    col = mez("MIX", r.outputs[0], cn, fac)
    col = mez("ADD", col, h.outputs[0])
    if hora == "noche":
        vo = N("ShaderNodeTexVoronoi"); ent(vo, "Scale").default_value = 190; L(tc.outputs["Generated"], ent(vo, "Vector"))
        es = rampa(nt, [(0.0, (0.9, 0.95, 1.0)), (0.035, (0.25, 0.28, 0.33)), (0.075, (0, 0, 0))]); L(vo.outputs["Distance"], es.inputs[0])
        col = mez("ADD", col, mez("MULTIPLY", es.outputs[0], rz.outputs[0]))
    L(col, bg.inputs[0]); bg.inputs[1].default_value = dict(dorada=0.85, ocaso=0.80, noche=1.0)[hora]
    return sd


def luz(nombre, tipo, loc, e, c, tam=0.5, a=None, padre=None):
    l = bpy.data.lights.new(nombre, tipo); l.energy = e; l.color = c
    if tipo == "AREA": l.size = tam
    elif tipo == "SUN": l.angle = tam
    else: l.shadow_soft_size = tam
    o = bpy.data.objects.new(nombre, l); bpy.context.scene.collection.objects.link(o); o.location = loc
    if a is not None: o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if padre: o.parent = padre
    return o


# ---------------------------------------------------------------- EL CAMPO: laguna, molino, ombú y alambrado
def altura(x, y):
    """Relieve del terreno: loma suave, playa de la laguna y ondas finas; liso debajo de la mesa."""
    d = np.hypot((x - 1.0) / 1.0, (y - 21) / 0.62)          # laguna (elipse) centrada en (1, 21)
    orilla = np.clip((d - 13.0) / 5.0, 0, 1)
    h = 0.55 * (orilla ** 1.5 - 1) + 0.05
    h = h + 0.10 * ruido2(x * 0.35, y * 0.35, 3) * orilla + 0.030 * ruido2(x * 1.6, y * 1.6, 5) * orilla
    cer = np.exp(-(np.hypot(x, y) / 2.2) ** 4)
    return h * (1 - cer) + 0.0 * cer


def luces(hora):
    """Cielo y luces, iguales para el fondo y para la capa de los jugadores."""
    sd = cielo(hora)
    # luces: sol bajo de atrás (contraluz), relleno grande del lado de la cámara para que las caras se lean
    if hora == "dorada":
        luz("sol", "SUN", (0, 0, 5), 4.2, (1.0, 0.60, 0.28), math.radians(2.0), a=(0.72, -0.78, 4.83))
        luz("relleno", "AREA", (-0.6, -3.4, 2.7), 125, (1.0, 0.86, 0.72), 2.6, a=(0, 0, 1.0))
        luz("relleno2", "AREA", (2.6, -2.2, 1.9), 34, (1.0, 0.80, 0.62), 1.6, a=(0, 0, 1.1))
    elif hora == "ocaso":
        luz("sol", "SUN", (0, 0, 5), 1.1, (1.0, 0.36, 0.16), math.radians(6.0), a=(0.72, -0.78, 4.86))
        luz("relleno", "AREA", (-0.6, -3.4, 2.7), 75, (0.96, 0.74, 0.68), 2.6, a=(0, 0, 1.0))
        luz("calida", "AREA", (-1.0, -1.5, 2.5), 18, (1.0, 0.62, 0.32), 0.7, a=(0.1, 0, 1.0))
    else:
        luz("luna", "SUN", (0, 0, 5), 0.55, (0.55, 0.70, 1.0), math.radians(1.5), a=(-0.70, -0.78, 4.45))
        luz("relleno", "AREA", (-0.6, -3.4, 2.7), 40, (0.62, 0.74, 1.0), 2.6, a=(0, 0, 1.0))
        luz("calida", "AREA", (-1.0, -1.5, 2.5), 46, (1.0, 0.62, 0.32), 0.7, a=(0.1, 0, 1.0))
        luz("calida2", "AREA", (1.5, -1.2, 2.3), 20, (1.0, 0.62, 0.34), 0.7, a=(-0.6, 0, 1.2))
    return sd


def campo(hora, detalle=1.0):
    rng = np.random.default_rng(11); sc = bpy.context.scene
    sd = luces(hora)
    # ---- tierra con relieve
    m = bpy.data.materials.new("tierra"); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); n1 = N("ShaderNodeTexNoise"); ent(n1, "Scale").default_value = 0.8; ent(n1, "Detail").default_value = 12; ent(n1, "Roughness").default_value = 0.65; L(tc.outputs["Object"], ent(n1, "Vector"))
    r = rampa(nt, [(0.30, (0.105, 0.062, 0.030)), (0.50, (0.20, 0.125, 0.062)), (0.68, (0.30, 0.205, 0.110))]); L(n1.outputs[0], r.inputs[0]); L(r.outputs[0], ent(b, "Base Color"))
    n2 = N("ShaderNodeTexNoise"); ent(n2, "Scale").default_value = 38; ent(n2, "Detail").default_value = 8; L(tc.outputs["Object"], ent(n2, "Vector"))
    vo = N("ShaderNodeTexVoronoi"); ent(vo, "Scale").default_value = 24; L(tc.outputs["Object"], ent(vo, "Vector"))
    ad = N("ShaderNodeMath"); ad.operation = "ADD"; L(n2.outputs[0], ad.inputs[0]); L(vo.outputs["Distance"], ad.inputs[1])
    bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.8; ent(bu, "Distance").default_value = 0.02; L(ad.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal")); ent(b, "Roughness").default_value = 0.95
    ux = np.concatenate([np.linspace(-90, -14, 40), np.linspace(-13.8, 13.8, 180), np.linspace(14, 90, 40)]); uy = np.concatenate([np.linspace(-6, 12, 130), np.linspace(12.2, 42, 110), np.linspace(43, 180, 50)])
    X, Y = np.meshgrid(ux, uy); Z = altura(X, Y); nx = len(ux)
    fs = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(uy) - 1) for i in range(nx - 1)]
    malla("tierra", np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), fs, m)
    # ---- laguna: espejo con olitas (ruido 4D: W se anima)
    a = bpy.data.materials.new("agua"); nt = a.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    ent(b, "Base Color").default_value = (0.012, 0.022, 0.024, 1); ent(b, "Roughness").default_value = 0.045; ent(b, "Specular IOR Level").default_value = 0.9
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.8, 2.6, 1); L(tc.outputs["Object"], mp.inputs[0])
    on = N("ShaderNodeTexNoise"); on.noise_dimensions = "4D"; on.name = "olas"; ent(on, "Scale").default_value = 2.2; ent(on, "Detail").default_value = 4; L(mp.outputs[0], ent(on, "Vector"))
    bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.22; ent(bu, "Distance").default_value = 0.05; L(on.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal"))
    malla("agua", [(-16, 11, -0.28), (18, 11, -0.28), (18, 32, -0.28), (-16, 32, -0.28)], [(0, 1, 2, 3)], a, False)
    # ---- pastos: miles de copias de pocas matas
    verde = mat_hoja("pasto", (0.13, 0.17, 0.035), (0.34, 0.30, 0.085)); seco = mat_hoja("seco", (0.42, 0.31, 0.12), (0.62, 0.47, 0.21)); junco = mat_hoja("junco", (0.10, 0.15, 0.04), (0.24, 0.25, 0.08))
    matas = [mata(f"m{i}", verde, 34, 0.17, 0.0030, 0.12, rng) for i in range(4)] + [mata(f"s{i}", seco, 26, 0.34, 0.0024, 0.15, rng) for i in range(3)]
    def sembrar(nom, n, x0, x1, y0, y1, objs, e0, e1, fil):
        x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n); ok = fil(x, y); x, y = x[ok], y[ok]
        z = altura(x, y) - 0.01; k = len(x)
        g = np.stack([rng.normal(0, 0.10, k), rng.normal(0, 0.10, k), rng.uniform(0, 6.28, k)], 1)
        s = rng.uniform(e0, e1, k) * (1 + 0.35 * ruido2(x * 0.9, y * 0.9, 8))
        return copias(nom, np.stack([x, y, z], 1), g, s, objs, rng.integers(0, len(objs), k))
    lag = lambda x, y: np.hypot(x - 1, (y - 21) / 0.62)
    limpio = lambda x, y: np.hypot(x / 1.75, y / 1.30) + 0.35 * ruido2(x * 1.3, y * 1.3, 9) * 0.6         # patio de tierra apisonada alrededor de la mesa
    sembrar("pasto_cerca", int(26000 * detalle), -8, 8, -1.5, 8.5, matas, 0.6, 1.25, lambda x, y: (limpio(x, y) > 1.0) & (rng.random(len(x)) < np.clip((limpio(x, y) - 0.95) * 2.2, 0, 1)) & (lag(x, y) > 14.6))
    lejos = [mata(f"l{i}", seco if i % 2 else verde, 40, 0.34, 0.009, 0.30, rng) for i in range(4)]
    sembrar("pasto_medio", int(44000 * detalle), -34, 34, -1.5, 46, lejos, 0.8, 1.7, lambda x, y: (lag(x, y) > 14.9) & ((y > 8) | (np.abs(x) > 7.2)))
    grandes = [mata(f"g{i}", seco if i else verde, 60, 0.55, 0.03, 0.9, rng) for i in range(3)]
    sembrar("pasto_lejos", int(16000 * detalle), -90, 90, 40, 120, grandes, 0.8, 1.6, lambda x, y: x < 1e9)
    jun = [mata(f"j{i}", junco, 22, 1.05, 0.006, 0.22, rng) for i in range(3)]
    sembrar("juncos", int(5000 * detalle), -20, 22, 9, 34, jun, 0.55, 1.15, lambda x, y: (np.abs(lag(x, y) - 14.2) < 0.55) & (ruido2(x * 0.5, y * 0.5, 14) > 0.02) & ~((np.abs(x - 1.5) < 5) & (y < 21)))
    # cortaderas (plumeros)
    pl = mat_hoja("pluma", (0.72, 0.60, 0.44), (0.88, 0.76, 0.58), 0.6)
    for (x, y, s) in ((-5.2, 7.4, 1.0), (-6.4, 8.6, 1.2), (6.6, 7.2, 1.05), (7.8, 9.4, 1.25), (4.9, 9.3, 0.8), (-9.5, 11, 1.3)):
        z = float(altura(np.array(x), np.array(y)))
        o = mata("cortadera", junco, 150, 0.95 * s, 0.006, 0.75 * s, rng); o.location = (x, y, z)
        for _ in range(11):
            a_ = rng.random() * 6.28; inc = 0.10 + 0.28 * rng.random(); h = (1.35 + 0.4 * rng.random()) * s
            p0 = Vector((x, y, z)); p1 = p0 + Vector((math.cos(a_) * inc * h, math.sin(a_) * inc * h, h)); q = p0.lerp(p1, 0.68)
            tubo(p0, p1, 0.005, junco, 0.003, 5)
            vs, fs = [], []
            for k in range(150):
                u = rng.random(); c = q.lerp(p1 + (p1 - q) * 0.25, u); rr = 0.075 * s * math.sin(math.pi * min(1, u * 0.9 + 0.08)); an = rng.random() * 6.28
                d = Vector((math.cos(an) * rr, math.sin(an) * rr, 0.07 * s)); t = Vector((-math.sin(an), math.cos(an), 0)) * 0.004
                i0 = len(vs); vs += [c - t, c + t, c + d]; fs.append((i0, i0 + 1, i0 + 2))
            malla("pluma", vs, fs, pl, False)
    # ---- alambrado
    poste = madera("poste", (0.09, 0.065, 0.045), (0.20, 0.155, 0.115), (0.34, 0.28, 0.21), (3, 3, 0.35), 0.9, 0, 10)
    ala = mat("alambre", (0.35, 0.33, 0.30), 0.35, metal=1.0)
    xs = [-17, -13.6, -10.2, -6.8, -3.4, 0.0, 3.4, 6.8, 10.2, 13.6, 17]; yf = lambda x: 9.2 + 0.0 * x
    for i, x in enumerate(xs):
        z = float(altura(np.array(x), np.array(yf(x)))); t = Vector((rng.normal(0, 0.03), rng.normal(0, 0.03), 0))
        tubo((x, yf(x), z - 0.2), Vector((x, yf(x), z + 1.12)) + t, 0.060, poste, 0.052, 10)
    for h in (0.35, 0.62, 0.88, 1.06):
        for x0, x1 in zip(xs, xs[1:]):
            z0, z1 = [float(altura(np.array(x), np.array(yf(x)))) for x in (x0, x1)]
            curva("alambre", [(x0, yf(x0), z0 + h), ((x0 + x1) / 2, yf(0), (z0 + z1) / 2 + h - 0.025), (x1, yf(x1), z1 + h)], [0.0042] * 3, ala, None, 1)
    # ---- molino
    molino((3.3, 34.0), 4.7)
    # ---- ombú: tronco con raíces y copa de hojas
    ombu((-4.7, 5.1), rng, detalle)
    # ---- eucaliptos y monte lejano, sierras
    monte(rng)
    bruma(hora)
    farol((-1.75, 1.35), hora)
    if hora == "noche":
        lu = mat("bicho", (0, 0, 0), emis=((0.70, 1.0, 0.20), 14))
        for _ in range(46):
            x, y = rng.uniform(-7, 7), rng.uniform(1.8, 12)
            esfera("bicho", 0.0035 + 0.0006 * y, (x, y, rng.uniform(0.25, 1.9)), lu, nu=8, nv=6)
    return sd


def molino(xy, alto):
    x, y = xy; z = float(altura(np.array(x), np.array(y)))
    m = mat("chapa", (0.30, 0.28, 0.26), 0.45, metal=0.8, bump=(14, 0.4)); ox = mat("oxido", (0.24, 0.10, 0.045), 0.8, metal=0.3, bump=(20, 0.6))
    pie, top = 0.75, 0.13
    pata = lambda s, t, q: Vector((x + s * (pie * (1 - q) + top * q), y + t * (pie * (1 - q) + top * q), z + alto * q))
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)): tubo(pata(s, t, 0), pata(s, t, 1), 0.030, ox, 0.024, 6)
    lados = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))]
    for i in range(6):
        q0, q1 = i / 6, (i + 1) / 6
        for A, B in lados:
            tubo(pata(*A, q1), pata(*B, q1), 0.012, ox, None, 5); tubo(pata(*A, q0), pata(*B, q1), 0.009, ox, None, 5); tubo(pata(*B, q0), pata(*A, q1), 0.009, ox, None, 5)
    g = vacio("rueda", (x, y - 0.42, z + alto + 0.28)); g.rotation_euler = (0, 0.2, math.radians(24))
    vs, fs = [], []
    for k in range(18):
        a = 2 * math.pi * k / 18; i0 = len(vs)
        for r, w, tw in ((0.36, 0.055, 0.05), (1.12, 0.135, 0.05)):
            for s in (-1, 1):
                vs.append((math.cos(a) * r - math.sin(a) * w * s, tw * s * 0.9, math.sin(a) * r + math.cos(a) * w * s))
        fs.append((i0, i0 + 1, i0 + 3, i0 + 2))
    o = malla("aspas", vs, fs, m, False, g); so = o.modifiers.new("g", "SOLIDIFY"); so.thickness = 0.006
    for r in (0.40, 0.98):
        curva("aro", [(math.cos(t) * r, 0, math.sin(t) * r) for t in np.linspace(0, 2 * math.pi, 40)], [0.010] * 40, ox, g, 2)
    tubo((0, 0, 0), (0, 0.85, 0), 0.045, ox, 0.03, 8, g)
    c = malla("cola", [(0, 0.8, -0.05), (0, 1.75, -0.30), (0, 1.80, 0.30), (0, 0.8, 0.05)], [(0, 1, 2, 3)], m, False, g); so = c.modifiers.new("g", "SOLIDIFY"); so.thickness = 0.01
    # tanque australiano
    torno("tanque", [(1.05, 0), (1.05, 0.62), (1.0, 0.62), (1.0, 0.45), (0.01, 0.45)], m, n=60, tapas=False).location = (x - 2.0, y + 0.2, z)
    return g


def hojas_copa(nombre, centros, radios, m, n, tam, rng):
    """Copa: hojas recortadas (malla con forma de hoja), repartidas en cáscaras de varias esferas."""
    hj = []
    for k in range(3):
        vs, fs = [], []
        for i in range(7):                           # ramito de siete hojas
            a = rng.random() * 6.28; e = rng.uniform(-0.5, 0.9); d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); l = d.cross(Vector((0, 0, 1))).normalized() if abs(d.z) < 0.99 else Vector((1, 0, 0))
            c = d * 0.25; i0 = len(vs); up = l.cross(d)
            for u, w, z in ((0, 0.0, 0), (0.3, 0.26, 0.05), (0.65, 0.22, 0.03), (1.0, 0.0, -0.10)):
                vs += [c + d * u + l * w + up * z, c + d * u - l * w + up * z]
            fs += [(i0 + 2 * j, i0 + 2 * j + 1, i0 + 2 * j + 3, i0 + 2 * j + 2) for j in range(3)]
        hj.append(malla(f"ramito{k}", vs, fs, m))
    pr = np.array(radios) ** 2; i = rng.choice(len(centros), n, p=pr / pr.sum())
    v = rng.normal(size=(n, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.where(v[:, 2] < -0.35, -v[:, 2] * 0.4, v[:, 2])
    p = np.array(centros)[i] + v * (np.array(radios)[i] * rng.uniform(0.72, 1.05, n))[:, None] * np.array([1, 1, 0.72])
    return copias(nombre, p, rng.uniform(0, 6.28, (n, 3)), tam * rng.uniform(0.7, 1.3, n), hj, rng.integers(0, 3, n))


def ombu(xy, rng, detalle):
    x, y = xy; z = float(altura(np.array(x), np.array(y)))
    co = madera("corteza", (0.10, 0.075, 0.055), (0.21, 0.165, 0.125), (0.33, 0.27, 0.21), (2, 2, 0.6), 0.95, 0, 5)
    pz = [capsula((0, 0, 0.1), (0.05, 0, 1.3), 0.62, 0.42, 20)]
    for a in np.linspace(0, 6.28, 9)[:-1]:
        a += rng.normal(0, 0.15); L = rng.uniform(1.1, 1.7)
        pz.append(capsula((0.35 * math.cos(a), 0.35 * math.sin(a), 0.35), (L * math.cos(a), L * math.sin(a), -0.05), 0.24, 0.08, 12))
    ramas = [((-1.5, -0.3, 3.0), 0.26), ((1.35, -0.9, 2.95), 0.24), ((0.2, 0.9, 3.4), 0.24), ((-0.4, -1.3, 3.2), 0.2), ((1.9, 0.6, 3.3), 0.18)]
    for (q, r) in ramas:
        m1 = Vector((0.05, 0, 1.1)).lerp(Vector(q), 0.5) + Vector((0, 0, -0.18))
        pz += [capsula((0.05, 0, 1.1), m1, r * 1.25, r, 12), capsula(m1, q, r, r * 0.55, 12)]
    t = fundir("tronco", pz, co, 0.045, 6); t.location = (x, y, z)
    d = t.modifiers.new("d", "DISPLACE"); tx = bpy.data.textures.new("cz", "CLOUDS"); tx.noise_scale = 0.22; d.texture = tx; d.strength = 0.10; d.mid_level = 0.5
    h = mat_hoja("hoja_ombu", (0.060, 0.105, 0.022), (0.17, 0.22, 0.050), 0.45, 0.4)
    cs = [(x + a, y + b, z + c) for a, b, c in ((-1.9, -0.3, 3.7), (1.7, -1.1, 3.75), (0.2, 1.0, 4.3), (-0.5, -1.7, 3.8), (2.6, 0.6, 3.95), (0.3, -0.2, 4.7), (-2.4, 1.1, 4.0), (3.0, -1.6, 3.55))]
    hojas_copa("copa", cs, [1.45, 1.35, 1.5, 1.3, 1.25, 1.5, 1.2, 0.95], h, int(17000 * detalle), 0.17, rng)


def monte(rng):
    """Horizonte: hilera de eucaliptos y sierras bajas en capas."""
    tr = mat("tronco_e", (0.30, 0.24, 0.18), 0.9); h = mat_hoja("hoja_e", (0.055, 0.085, 0.035), (0.13, 0.15, 0.055), 0.4)
    cs, rs = [], []
    for x in np.concatenate([np.linspace(-46, -14, 13), np.linspace(20, 58, 14)]):
        x += rng.normal(0, 0.9); y = 58 + rng.normal(0, 3); a = rng.uniform(8, 12.5); tubo((x, y, 0), (x + rng.normal(0, 0.5), y, a * 0.9), 0.24, tr, 0.08, 6)
        for q in (0.45, 0.62, 0.8, 0.95): cs.append((x + rng.normal(0, 0.8), y + rng.normal(0, 0.8), a * q)); rs.append(rng.uniform(1.0, 1.9) * (1.25 - q * 0.45))
    hojas_copa("eucaliptos", cs, rs, h, 30000, 0.42, rng)
    for k, (d, alto, c, s) in enumerate(((150, 9.5, (0.060, 0.062, 0.048), 21), (175, 17, (0.085, 0.080, 0.075), 23))):
        x = np.linspace(-190, 190, 300); prof = np.clip(alto * (0.45 + 0.65 * ruido2(x * 0.018, x * 0, s) + 0.06 * ruido2(x * 0.16, x * 0, s + 1)), 0.2, None)
        vs = [(a, d - 12, 0) for a in x] + [(a, d, b) for a, b in zip(x, prof)] + [(a, d + 25, 0) for a in x]; n = len(x)
        malla("sierra", vs, [(r * n + i, r * n + i + 1, (r + 1) * n + i + 1, (r + 1) * n + i) for r in range(2) for i in range(n - 1)], mat("sierra", c, 1.0, bump=(0.4, 1.0)))


def bruma(hora, otra=None):
    """Bruma por capas: planos casi transparentes con ruido (el volumen de verdad multiplicaba el tiempo de render)."""
    c, f = dict(dorada=((1.0, 0.60, 0.32), 0.62), ocaso=((0.55, 0.20, 0.16), 0.40), noche=((0.10, 0.14, 0.24), 0.16))[hora]
    k = 1.0
    if otra: c, f, k = otra          # (color, fuerza, cuánta)
    for i, (y, alto, den) in enumerate(((13, 0.9, 0.16), (24, 1.8, 0.20), (38, 3.6, 0.26), (52, 7.0, 0.30), (110, 16, 0.42), (160, 24, 0.45))):
        den *= k
        m = bpy.data.materials.new("bruma"); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = nt.nodes["Material Output"]
        em = N("ShaderNodeEmission"); em.inputs[0].default_value = (*c, 1); em.inputs[1].default_value = f
        tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); sp = N("ShaderNodeSeparateXYZ"); L(tc.outputs["UV"], sp.inputs[0])
        r = rampa(nt, [(0.0, (den,) * 3), (0.25, (den * 0.7,) * 3), (1.0, (0, 0, 0))]); L(sp.outputs["Y"], r.inputs[0])
        no = N("ShaderNodeTexNoise"); no.noise_dimensions = "4D"; no.name = "bruma"; ent(no, "Scale").default_value = 3.0; ent(no, "W").default_value = i * 7.0; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (5, 1.2, 1); L(tc.outputs["UV"], mp.inputs[0]); L(mp.outputs[0], ent(no, "Vector"))
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.use_clamp = True; mu2 = N("ShaderNodeMath"); mu2.operation = "MULTIPLY"; mu2.inputs[1].default_value = 1.9
        L(no.outputs[0], mu2.inputs[0]); L(mu2.outputs[0], mu.inputs[0]); L(r.outputs[0], mu.inputs[1]); L(mu.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
        w = 20 + y * 1.3; o = malla("bruma", [(-w, y, -0.6), (w, y, -0.6), (w, y, alto), (-w, y, alto)], [(0, 1, 2, 3)], m, False)
        uv = o.data.uv_layers.new(name="u")
        for li, q in zip(range(4), ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = q
        o.visible_shadow = False; o.visible_diffuse = False


def farol(xy, hora):
    """Farol a querosén colgado de un palo, al lado de la mesa."""
    x, y = xy; pal = madera("palo", (0.10, 0.07, 0.045), (0.22, 0.16, 0.11), (0.34, 0.27, 0.19), (3, 3, 0.3), 0.85, 0, 9)
    tubo((x, y, -0.2), (x, y, 2.12), 0.040, pal, 0.034, 10); tubo((x - 0.05, y, 2.02), (x + 0.40, y - 0.05, 2.06), 0.022, pal, 0.018, 8)
    fe = mat("hierro", (0.035, 0.032, 0.030), 0.45, metal=0.8, bump=(60, 0.3)); g = vacio("farol", (x + 0.36, y - 0.045, 1.66))
    torno("base", [(0.075, 0), (0.080, 0.02), (0.072, 0.055), (0.045, 0.072), (0.045, 0.085)], fe, padre=g, n=32)
    torno("tapa", [(0.050, 0.265), (0.062, 0.275), (0.040, 0.310), (0.026, 0.330), (0.022, 0.345)], fe, padre=g, n=32)
    vid = mat("vidrio_farol", (1, 0.97, 0.9), 0.05, trans=1.0, alfa=0.22)
    torno("tubo", [(0.045, 0.085), (0.066, 0.13), (0.070, 0.175), (0.055, 0.235), (0.046, 0.268)], vid, padre=g, n=32, tapas=False)
    for s in (-1, 1): curva("asa", [(s * 0.075, 0, 0.03), (s * 0.090, 0, 0.17), (s * 0.055, 0, 0.29)], [0.004] * 3, fe, g, 2)
    curva("gancho", [(-0.055, 0, 0.30), (0, 0, 0.42), (0.055, 0, 0.30)], [0.003] * 3, fe, g, 2)
    f = dict(dorada=5, ocaso=26, noche=48)[hora]
    esfera("llama", 1, (0, 0, 0.140), mat("llama", (1, 0.5, 0.1), emis=((1.0, 0.46, 0.13), f)), (0.015, 0.015, 0.040), g, 16, 12)
    luz("luz_farol", "POINT", (x + 0.36, y - 0.045, 1.80), dict(dorada=2, ocaso=24, noche=44)[hora], (1.0, 0.56, 0.24), 0.05)
