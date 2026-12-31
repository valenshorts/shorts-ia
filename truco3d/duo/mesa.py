"""Mesa, sillas, vasos, botellas, cartas y cámaras del mano a mano. Mesa más chica que la de a 6: los dos se miran de cerca."""
import os
import math
from base import *
import lugares

AQUI = os.path.dirname(os.path.abspath(__file__))
CARTAS = os.path.join(AQUI, "..", "cartas")
TAPA = 0.77
MX, MY = 0.47, 0.64          # medio ancho (entre jugadores) y medio largo de la mesa
R = 0.76                     # distancia del centro al asiento de cada uno
ESC = 0.55
CW, CH = 0.24 * ESC, 0.37 * ESC
LADO = {"claude": -1, "gpt": 1}
YAW = {"claude": math.pi / 2, "gpt": -math.pi / 2}      # se miran de frente

CAMS = {      # posición, hacia dónde mira, lente
    "general": ((0.0, -3.35, 1.46), (0.0, 0.0, 1.13), 44),
    "alta": ((0.0, -2.05, 2.62), (0.0, 0.0, 0.95), 29),
    "claude": ((0.66, -1.10, 1.46), (-0.74, 0.02, 1.25), 38),
    "gpt": ((-0.66, -1.10, 1.46), (0.74, 0.02, 1.25), 38),
    "hombro_claude": ((1.80, -0.95, 1.62), (-0.66, -0.06, 1.22), 46),      # por arriba del hombro de Sonnet
    "hombro_gpt": ((-1.80, -0.95, 1.62), (0.66, -0.06, 1.22), 46),
    "muestra": ((0.0, -1.30, 1.60), (0.0, -0.075, 0.77), 44),
    "retrato_claude": ((0.30, -1.55, 1.44), (-0.74, 0.0, 1.355), 48),
    "retrato_gpt": ((-0.30, -1.55, 1.44), (0.74, 0.0, 1.355), 48),
    "mesa": ((0.0, -1.02, 1.42), (0.0, 0.02, 0.77), 46),
}

# Shorts verticales (1080x1920, VERT=1): las mismas tomas, reencuadradas para que la cara quede entre la libreta y el subtítulo.
CAMS_V = {
    "general": ((0.0, -4.35, 1.75), (0.0, 0.0, 1.05), 33),
    "alta_claude": ((1.55, -1.75, 2.75), (-0.472, 0.0, 0.84), 28.6),      # se ve la cara de Opus y las cartas de los dos
    "alta_gpt": ((-1.55, -1.75, 2.75), (0.472, 0.0, 0.84), 28.6),
    "claude": ((0.66, -1.10, 1.46), (-0.722, 0.0, 1.194), 29.9),
    "gpt": ((-0.66, -1.10, 1.46), (0.722, 0.0, 1.194), 29.9),
    "hombro_claude": ((1.80, -0.95, 1.62), (-0.591, 0.0, 1.143), 36.9),
    "hombro_gpt": ((-1.80, -0.95, 1.62), (0.591, 0.0, 1.143), 36.9),
    "muestra": ((0.0, -1.15, 1.95), (0.0, -0.02, 0.77), 26),
    "cerca_claude": ((0.04, 0.0, 2.12), (-0.045, 0.0, 0.77), 42),          # 31/12, shorts vivos: las cartas de cerca, casi desde arriba: ninguna cabeza se mete adelante
    "cerca_gpt": ((-0.04, 0.0, 2.12), (0.045, 0.0, 0.77), 42),
}
ABRE_V = {"cerca_claude": 0, "cerca_gpt": 0, "general": 42, "alta_claude": {"claude": 26, "gpt": 0}, "alta_gpt": {"claude": 0, "gpt": 26}, "claude": 30, "gpt": 30, "hombro_claude": 10, "hombro_gpt": 10, "muestra": 38}

# La cara es un disco: de perfil exacto no se ve nada. En cada toma los dos se abren hacia la cámara lo justo (grados), y los
# ojos siguen en el rival. No es un movimiento: queda fijo toda la toma.
ABRE = {"general": 42, "alta": 38, "claude": 30, "gpt": 30, "hombro_claude": 10, "hombro_gpt": 10, "muestra": 38, "mesa": 38, "retrato_claude": 45, "retrato_gpt": 45}
CAMS_SALON = {"alta": ((0.0, -2.75, 2.42), (0.0, 0.30, 0.98), 30)}          # 30/12, Mundial: desde acá siempre se ven otras mesas atrás
if os.environ.get("LUGAR") == "salon": CAMS.update(CAMS_SALON)
if os.environ.get("VERT"): CAMS, ABRE = CAMS_V, ABRE_V


def caja(nombre, tam, loc, m, bisel=0.006, padre=None, rot=None):
    x, y, z = [t / 2 for t in tam]
    o = malla(nombre, [(a * x, b * y, c * z) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)],
              [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False, padre)
    b = o.modifiers.new("b", "BEVEL"); b.width = bisel; b.segments = 3
    o.data.shade_smooth(); w = o.modifiers.new("w", "WEIGHTED_NORMAL")
    o.location = loc
    if rot: o.rotation_euler = rot
    return o


def mesa():
    t = lugares.madera("tabla", (0.105, 0.048, 0.020), (0.235, 0.115, 0.048), (0.37, 0.205, 0.092), (7, 0.55, 5), 0.42, 0.25, 9)
    p = lugares.madera("pata", (0.08, 0.036, 0.016), (0.17, 0.083, 0.036), (0.27, 0.15, 0.07), (5, 5, 0.5), 0.55, 0.1, 9)
    obs = []; n = 6; w = 2 * MX / n
    for i in range(n):
        obs.append(caja("tablon", (w - 0.004, 2 * MY, 0.040), (-MX + w * (i + 0.5), 0.006 * math.sin(i * 2.1), TAPA - 0.020), t, 0.005))
    obs.append(caja("bajo", (2 * MX - 0.02, 2 * MY - 0.03, 0.012), (0, 0, TAPA - 0.047), mat("oscuro", (0.02, 0.012, 0.008), 0.9)))
    for s in (-1, 1):
        obs.append(caja("faldon", (2 * MX - 0.12, 0.030, 0.085), (0, s * (MY - 0.10), TAPA - 0.085), p)); obs.append(caja("faldon", (0.030, 2 * MY - 0.20, 0.085), (s * (MX - 0.06), 0, TAPA - 0.085), p))
        for u in (-1, 1): obs.append(caja("pata", (0.062, 0.062, TAPA - 0.04), (s * (MX - 0.065), u * (MY - 0.105), (TAPA - 0.04) / 2), p, 0.008))
    return obs


def silla(k):
    m = lugares.madera("silla", (0.10, 0.055, 0.025), (0.21, 0.12, 0.055), (0.33, 0.20, 0.10), (5, 5, 0.6), 0.55, 0.15, 9)
    pj = mat("paja_silla", (0.56, 0.40, 0.19), 0.85, bump=(110, 1.0))
    g = vacio("silla", (LADO[k] * (R + 0.02), 0, 0)); g.rotation_euler = (0, 0, YAW[k])
    for s in (-1, 1):
        tubo = lugares.tubo
        tubo((s * 0.20, -0.17, 0), (s * 0.20, -0.17, 0.46), 0.019, m, padre=g); tubo((s * 0.20, 0.20, 0), (s * 0.20, 0.215, 0.47), 0.019, m, padre=g)
        tubo((s * 0.20, 0.215, 0.47), (s * 0.205, 0.30, 1.04), 0.019, m, 0.017, padre=g)
        for h in (0.16, 0.30): tubo((s * 0.20, -0.17, h), (s * 0.20, 0.205, h), 0.011, m, padre=g)
    for h in (0.20, 0.34): lugares.tubo((-0.20, -0.17, h), (0.20, -0.17, h), 0.011, m, padre=g)
    for h, y in ((0.66, 0.245), (0.80, 0.265), (0.95, 0.288)): caja("respaldo", (0.40, 0.016, 0.062), (0, y, h), m, 0.007, g)
    torno("asiento", [(0.02, 0.462), (0.17, 0.468), (0.225, 0.474), (0.235, 0.460), (0.222, 0.446), (0.02, 0.446)], pj, (1.0, 0.92), 48, g).location = (0, 0.015, 0)
    return g


# ---------------------------------------------------------------- botellas y vasos (sin marcas reales: etiquetas inventadas)
def etiqueta(ruta, fondo, tinta, lineas, filete):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", (900, 420), fondo); d = ImageDraw.Draw(im)
    fu = [f for f in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "prueba4", "fuentes", "VT323-Regular.ttf"), "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf") if os.path.exists(f)]
    d.rectangle((14, 14, 886, 406), outline=filete, width=8); d.rectangle((30, 30, 870, 390), outline=filete, width=3)
    for rep in (225, 675):
        for t, y, s in lineas:
            f = ImageFont.truetype(fu[0], s) if fu else ImageFont.load_default(s); d.text((rep, y), t, fill=tinta, font=f, anchor="mm")
    im.save(ruta)


def mat_imagen(nombre, ruta, rug=0.5, emis=0.0):
    m = bpy.data.materials.new(nombre); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(ruta); t.interpolation = "Cubic"
    nt.links.new(t.outputs[0], ent(b, "Base Color")); ent(b, "Roughness").default_value = rug
    if emis: nt.links.new(t.outputs[0], ent(b, "Emission Color")); ent(b, "Emission Strength").default_value = emis
    return m


def botella(nombre, xy, perfil, vidrio, liquido, nivel, tapa, eti, z0, z1, giro):
    g = vacio(nombre, (*xy, TAPA)); g.rotation_euler = (0, 0, giro)
    torno("vidrio", perfil, vidrio, padre=g, n=64)
    dentro = [(max(0.004, r - 0.004), z) for r, z in perfil if 0.004 < z <= nivel]
    torno("liquido", [(dentro[0][0] * 0.9, 0.006)] + dentro + [(dentro[-1][0], nivel)], liquido, padre=g, n=48)
    rt, zt = perfil[-1]; torno("tapa", [(rt + 0.003, zt - 0.020), (rt + 0.003, zt + 0.004), (rt * 0.8, zt + 0.007)], tapa, padre=g, n=32)
    re = max(float(np.interp(z, [q[1] for q in perfil], [q[0] for q in perfil])) for z in np.linspace(z0, z1, 9)) + 0.0012; n = 64
    vs = [(re * math.sin(2 * math.pi * i / n), -re * math.cos(2 * math.pi * i / n), z) for z in (z0, z1) for i in range(n + 1)]
    o = malla("etiqueta", vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], eti, padre=g)
    uv = o.data.uv_layers.new(name="u")
    for p in o.data.polygons:
        for li in p.loop_indices:
            v = o.data.loops[li].vertex_index; uv.data[li].uv = ((v % (n + 1)) / n, v // (n + 1))
    return g


def vaso(xy, nivel, vid, liq, espuma, hielo, semilla):
    g = vacio("vaso", (*xy, TAPA)); r0, r1, h = 0.028, 0.035, 0.125; rr = lambda z: r0 + (r1 - r0) * z / h
    torno("vaso", [(r0 * 0.6, 0.0), (r0, 0.0), (r1, h), (r1 - 0.0022, h), (rr(0.010) - 0.0025, 0.010), (0.002, 0.010)], vid, padre=g, n=48, tapas=False)
    torno("bebida", [(0.002, 0.0105), (rr(0.0105) - 0.0030, 0.0105), (rr(nivel) - 0.0027, nivel)], liq, padre=g, n=40)
    torno("espuma", [(rr(nivel) - 0.0028, nivel), (rr(nivel + 0.014) - 0.0028, nivel + 0.014), (0.012, nivel + 0.017)], espuma, padre=g, n=40)
    rng = np.random.default_rng(semilla)
    for i in range(2): caja("hielo", (0.021,) * 3, (0.011 * (-1) ** i, 0.007 * (-1) ** i, nivel + 0.010 + 0.004 * i), hielo, 0.004, g, tuple(rng.uniform(0, 1.2, 3)))
    return g


OBST = [(-0.30, 0.44, 0.036), (0.30, 0.50, 0.036), (-0.02, 0.53, 0.042), (0.12, 0.44, 0.046)]      # vasos y botellas, para la validación de las cartas
if os.environ.get("LUGAR") == "salon": OBST = [(-0.300, 0.560, 0.034), (0.300, 0.560, 0.034), (-0.215, 0.492, 0.036), (0.215, 0.492, 0.036)]          # en el Mundial, agua


def agua(padre=None):
    """31/12 (Valentín): en el Mundial no hay Fernet. Para cada jugador, su botellita de agua sin marca y su vaso (la misma de mundial/sedes.py)."""
    pet = mat("pet", (0.86, 0.95, 1.0), 0.04, trans=1.0, alfa=0.30); aq = mat("agua_b", (0.62, 0.84, 0.95), 0.03, trans=0.9, alfa=0.45); ta = mat("tapa_agua", (0.05, 0.28, 0.70), 0.4); et = mat("faja", (0.30, 0.62, 0.90), 0.5); vi = mat("vidrio_v", (1, 1, 1), 0.02, trans=1.0, alfa=0.28); out = []
    pf = [(0.024, 0), (0.030, 0.005), (0.031, 0.04), (0.029, 0.058), (0.031, 0.075), (0.031, 0.130), (0.027, 0.152), (0.015, 0.178), (0.0125, 0.188), (0.0125, 0.203)]; rr = lambda z: 0.026 + 0.007 * z / 0.105
    for s, h, niv in ((-1, 0.070, 6), (1, 0.052, 5)):
        b = vacio("botella", (s * 0.300, 0.560, TAPA), padre); torno("pet", pf, pet, padre=b, n=28); torno("agua", [(max(0.004, r - 0.003), z + 0.002) for r, z in pf[:niv]], aq, padre=b, n=24); torno("tapa", [(0.0155, 0.191), (0.0155, 0.210), (0.012, 0.213)], ta, padre=b, n=18); torno("faja", [(0.0318, 0.078), (0.0318, 0.122)], et, padre=b, n=28, tapas=False)
        v = vacio("vaso", (s * 0.215, 0.492, TAPA), padre); torno("vaso", [(0.016, 0), (0.026, 0), (0.033, 0.105), (0.0308, 0.105), (rr(0.010) - 0.0025, 0.010), (0.002, 0.010)], vi, padre=v, n=26, tapas=False); torno("agua", [(0.002, 0.0105), (rr(0.0105) - 0.003, 0.0105), (rr(h) - 0.003, h)], aq, padre=v, n=22); out += [b, v]
    return out


def bebidas():
    if os.environ.get("LUGAR") == "salon": return agua()
    e1, e2 = "/tmp/eti_f.png", "/tmp/eti_c.png"
    etiqueta(e1, (232, 220, 186), (28, 58, 38), [("FERNET", 150, 84), ("DEL PAGO", 235, 48), ("amargo de campo", 300, 30)], (28, 58, 38))
    etiqueta(e2, (150, 22, 24), (246, 236, 214), [("COLA", 175, 110), ("la de siempre", 275, 38)], (246, 236, 214))
    vv = mat("vidrio_verde", (0.03, 0.10, 0.04), 0.04, trans=0.85, capa=0.5); va = mat("plastico", (0.75, 0.80, 0.80), 0.06, trans=1.0, alfa=0.35)
    negro = mat("fernet", (0.012, 0.006, 0.003), 0.1); cola = mat("cola", (0.030, 0.010, 0.004), 0.1, capa=0.4)
    vid = mat("vidrio", (1, 1, 1), 0.02, trans=1.0, alfa=0.30); esp = mat("espuma", (0.62, 0.44, 0.25), 0.8, sss=0.2, bump=(320, 0.8)); hie = mat("hielo", (0.85, 0.93, 1.0), 0.08, trans=0.8, alfa=0.55)
    pf = [(0.030, 0.0), (0.0385, 0.004), (0.0390, 0.02), (0.0390, 0.175), (0.036, 0.200), (0.022, 0.232), (0.0150, 0.252), (0.0140, 0.300), (0.0155, 0.305), (0.0155, 0.316)]
    pc = [(0.026, 0.0), (0.040, 0.008), (0.0435, 0.03), (0.0415, 0.075), (0.0435, 0.11), (0.0440, 0.19), (0.040, 0.225), (0.026, 0.262), (0.0145, 0.285), (0.0135, 0.300), (0.0135, 0.312)]
    a = botella("bot_fernet", OBST[2][:2], pf, vv, negro, 0.15, mat("tapa_f", (0.45, 0.33, 0.10), 0.3, metal=0.8), mat_imagen("eti_f", e1, 0.6), 0.055, 0.150, 0.2 - math.pi / 2)
    b = botella("bot_cola", OBST[3][:2], pc, va, cola, 0.19, mat("tapa_c", (0.55, 0.03, 0.03), 0.4), mat_imagen("eti_c", e2, 0.4), 0.118, 0.188, -0.15 - math.pi / 2)
    return [a, b, vaso(OBST[0][:2], 0.075, vid, cola, esp, hie, 1), vaso(OBST[1][:2], 0.088, vid, cola, esp, hie, 2)]


# ---------------------------------------------------------------- cartas
_mat = {}


def carta(nombre):
    """Carta fina con las puntas redondeadas; la cara mira a +Z local y el dorso a -Z."""
    if not _mat:
        _mat["canto"] = mat("canto", (0.90, 0.88, 0.82), 0.5)
    for n in (nombre, "dorso"):
        if n not in _mat: _mat[n] = mat_imagen("c_" + n, os.path.join(CARTAS, n + ".png"), 0.5, 0.10)
    g = vacio("carta_" + nombre)
    r, k = 0.008, 6; pts = []
    for cx, cy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(k + 1):
            a = math.radians(a0 + 90 * i / k); pts.append((cx * (CW / 2 - r) + r * math.cos(a), cy * (CH / 2 - r) + r * math.sin(a)))
    n = len(pts); z = 0.0005
    o = malla("carta", [(*p, z) for p in pts] + [(*p, -z) for p in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], None, False, g)
    for m in (_mat[nombre], _mat["dorso"], _mat["canto"]): o.data.materials.append(m)
    uv = o.data.uv_layers.new(name="u")
    for i, p in enumerate(o.data.polygons):
        p.material_index = min(i, 2)
        for li in p.loop_indices:
            x, y = o.data.vertices[o.data.loops[li].vertex_index].co[:2]
            uv.data[li].uv = ((x / CW + 0.5) if i == 0 else (0.5 - x / CW), y / CH + 0.5)
    return g


def lugar_jugada(k, i):
    """Dónde queda la carta de la baza i: las dos de una misma baza quedan enfrentadas, sin taparse, mirando a su dueño."""
    s = LADO[k]
    return Vector((s * 0.135, (1 - i) * 0.150, TAPA + 0.0008 + 0.0004 * i)), YAW[k] + math.pi + math.radians((i - 1) * 4 + 1.5)


def mazo(xy=(-0.36, -0.52), giro=0.15, n=28):
    out = []
    for i in range(n):
        o = carta("dorso"); o.location = (xy[0] + 0.0006 * math.sin(i * 5.1), xy[1] + 0.0006 * math.cos(i * 3.7), TAPA + 0.0006 + 0.00105 * i); o.rotation_euler = (math.pi, 0, giro + 0.012 * math.sin(i * 2.3)); out.append(o)
    return out


def lugar_muestra(k, j):
    """Las cartas del tanto ("N en mesa"): a la izquierda de su dueño, separadas y a la vista."""
    s = LADO[k]
    return Vector((s * (0.135 + 0.215 * j), -s * 0.305, TAPA + 0.0008)), YAW[k] + math.pi + math.radians(2 - 5 * j)


def camara(nombre):
    pos, a, lente = CAMS[nombre]; sc = bpy.context.scene
    c = bpy.data.objects.get("cam_" + nombre)
    if not c:
        c = bpy.data.objects.new("cam_" + nombre, bpy.data.cameras.new(nombre)); sc.collection.objects.link(c)
        c.location = pos; c.rotation_euler = (Vector(a) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lente; c.data.clip_end = 600
        c.data.dof.use_dof = nombre != "alta" and nombre != "mesa"; c.data.dof.focus_distance = (Vector(a) - Vector(pos)).length; c.data.dof.aperture_fstop = 3.2 if nombre != "general" else 2.8
    sc.camera = c
    return c
