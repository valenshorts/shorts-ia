"""El bodegón porteño (30/12): salón de barrio con piso en damero, zócalo de madera, mostrador con estantería de botellas y
sifones, heladera antigua, pizarra con el menú, jamones colgados, mesas con mantel a cuadros y un ventanal a la calle por donde
se ve pasar la tarde. Mismas reglas que lugares.py y parque.py: semilla fija y la cámara siempre del lado de -Y.
Las marcas, los cuadros y el menú son inventados."""
import math, os
from base import *
import lugares as L_
from lugares import luz, madera, tubo

XP, YP, ZT = 5.0, 3.75, 3.35          # medio ancho del salón, pared del fondo y altura del techo
FU = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "canal", "marca", "fuentes")


def mundo(c, e):
    w = bpy.data.worlds.new("salon"); bpy.context.scene.world = w; b = w.node_tree.nodes["Background"]
    b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e


def luces(hora):
    """Lo que ilumina a los jugadores (en las dos capas): la ventana a la izquierda, la lámpara de arriba y un relleno parejo para las caras."""
    if hora == "dorada":
        mundo((0.80, 0.74, 0.66), 0.30)
        luz("ventana_l", "AREA", (-3.9, -0.6, 2.2), 150, (1.0, 0.83, 0.60), 1.7, a=(0.2, 0, 1.0))
        luz("lampara_l", "AREA", (0, 0.35, 2.55), 26, (1.0, 0.74, 0.44), 0.45, a=(0, 0, 0.8))
        luz("relleno", "AREA", (0.7, -3.4, 2.6), 96, (1.0, 0.95, 0.89), 2.6, a=(0, 0, 1.0))
        luz("relleno2", "AREA", (2.7, -2.0, 1.9), 30, (1.0, 0.92, 0.84), 1.6, a=(0.2, 0, 1.1))
    elif hora == "ocaso":
        mundo((0.62, 0.44, 0.40), 0.24)
        luz("ventana_l", "AREA", (-3.9, -0.6, 2.0), 95, (1.0, 0.52, 0.30), 1.7, a=(0.2, 0, 1.0))
        luz("lampara_l", "AREA", (0, 0.35, 2.55), 46, (1.0, 0.70, 0.38), 0.45, a=(0, 0, 0.8))
        luz("relleno", "AREA", (0.4, -3.4, 2.6), 84, (1.0, 0.87, 0.77), 2.6, a=(0, 0, 1.0))
        luz("relleno2", "AREA", (2.7, -2.0, 1.9), 24, (1.0, 0.84, 0.72), 1.6, a=(0.2, 0, 1.1))
    else:
        mundo((0.30, 0.26, 0.30), 0.13)
        luz("ventana_l", "AREA", (-3.9, -0.6, 2.0), 20, (0.52, 0.64, 1.0), 1.7, a=(0.2, 0, 1.0))
        luz("lampara_l", "AREA", (0, 0.35, 2.55), 84, (1.0, 0.70, 0.38), 0.45, a=(0, 0, 0.8))
        luz("relleno", "AREA", (0.0, -3.4, 2.6), 58, (1.0, 0.84, 0.70), 2.6, a=(0, 0, 1.0))
        luz("relleno2", "AREA", (2.7, -2.0, 1.9), 22, (1.0, 0.80, 0.62), 1.6, a=(0.2, 0, 1.1))
    return None


# ---------------------------------------------------------------- materiales y carteles
def damero():
    m = mat("damero", (0.5, 0.5, 0.5), 0.22, capa=0.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); ck = N("ShaderNodeTexChecker"); ent(ck, "Scale").default_value = 1 / 0.36; L(tc.outputs["Object"], ck.inputs[0])
    n = N("ShaderNodeTexNoise"); ent(n, "Scale").default_value = 34; ent(n, "Detail").default_value = 10; L(tc.outputs["Object"], ent(n, "Vector"))
    cl = rampa(nt, [(0.36, (0.30, 0.245, 0.175)), (0.62, (0.44, 0.375, 0.285))]); os_ = rampa(nt, [(0.36, (0.030, 0.022, 0.020)), (0.66, (0.095, 0.058, 0.045))])
    L(n.outputs[0], cl.inputs[0]); L(n.outputs[0], os_.inputs[0]); L(cl.outputs[0], ck.inputs[1]); L(os_.outputs[0], ck.inputs[2]); L(ck.outputs[0], ent(b, "Base Color"))
    g = N("ShaderNodeTexNoise"); ent(g, "Scale").default_value = 2.1; ent(g, "Detail").default_value = 6; L(tc.outputs["Object"], ent(g, "Vector"))
    r = rampa(nt, [(0.35, (0.16,) * 3), (0.70, (0.42,) * 3)]); L(g.outputs[0], r.inputs[0]); L(r.outputs[0], ent(b, "Roughness"))
    return m


def revoque():
    """Pared crema con humo de años: manchas grandes y poros."""
    m = mat("revoque", (0.6, 0.5, 0.35), 0.92); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); n = N("ShaderNodeTexNoise"); ent(n, "Scale").default_value = 0.9; ent(n, "Detail").default_value = 9; L(tc.outputs["Object"], ent(n, "Vector"))
    r = rampa(nt, [(0.32, (0.42, 0.265, 0.115)), (0.55, (0.60, 0.415, 0.205)), (0.75, (0.68, 0.50, 0.28))]); L(n.outputs[0], r.inputs[0]); L(r.outputs[0], ent(b, "Base Color"))
    p = N("ShaderNodeTexNoise"); ent(p, "Scale").default_value = 26; ent(p, "Detail").default_value = 8; L(tc.outputs["Object"], ent(p, "Vector"))
    bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.35; ent(bu, "Distance").default_value = 0.008; L(p.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal"))
    return m


def mantel(nombre, c):
    m = mat(nombre, c, 0.9, tela=0.3); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; tc = N("ShaderNodeTexCoord"); sep = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0]); su = None
    for i in (0, 1):
        a = N("ShaderNodeMath"); a.operation = "PINGPONG"; a.inputs[1].default_value = 0.045; L(sep.outputs[i], a.inputs[0]); g = N("ShaderNodeMath"); g.operation = "GREATER_THAN"; g.inputs[1].default_value = 0.0225; L(a.outputs[0], g.inputs[0])
        if su is None: su = g
        else: h = N("ShaderNodeMath"); h.operation = "ADD"; L(su.outputs[0], h.inputs[0]); L(g.outputs[0], h.inputs[1]); su = h
    k = N("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 0.5; L(su.outputs[0], k.inputs[0]); r = rampa(nt, [(0.0, (0.80, 0.76, 0.68)), (0.5, tuple(0.45 * a + 0.36 for a in c)), (1.0, c)]); L(k.outputs[0], r.inputs[0]); L(r.outputs[0], ent(b, "Base Color"))
    return m


def cartel(ruta, tam, fondo, marco, lineas):
    """lineas = [(texto, y, tamaño, color, fuente)]"""
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("RGB", tam, fondo); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
    for _ in range(70): x, y = r.integers(0, tam[0]), r.integers(0, tam[1]); d.line((x, y, x + int(r.integers(-160, 160)), y + int(r.integers(-30, 30))), fill=tuple(min(255, a + 7) for a in fondo), width=int(r.integers(4, 26)))
    d.rectangle((18, 18, tam[0] - 18, tam[1] - 18), outline=marco, width=5)
    for t, y, s, c, f in lineas: d.text((tam[0] / 2, y), t, fill=c, font=(lambda z: ImageFont.truetype(os.path.join(FU, "..", "..", "..", "prueba4", "fuentes", "VT323-Regular.ttf"), z))(int(min(s * 1.4, (tam[0] - 90) / (0.4 * len(t))))), anchor="mm")          # 31/12: la letra de los subtítulos, también en los carteles
    im.save(ruta); return ruta


def cuadro(nombre, ruta, tam, loc, giro, md, rug=0.5):
    """Imagen enmarcada: mira a -Y con giro 0."""
    from mesa import caja, mat_imagen
    g = vacio(nombre, loc); g.rotation_euler = (0, 0, giro); w, h = tam
    o = malla("lamina", [(-w / 2, -0.018, -h / 2), (w / 2, -0.018, -h / 2), (w / 2, -0.018, h / 2), (-w / 2, -0.018, h / 2)], [(0, 1, 2, 3)], mat_imagen("im_" + nombre, ruta, rug), False, g)
    uv = o.data.uv_layers.new(name="u")
    for li, q in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = q
    for s in (-1, 1): caja("marco", (0.045, 0.04, h + 0.09), (s * (w / 2 + 0.022), -0.012, 0), md, 0.006, g); caja("marco", (w + 0.09, 0.04, 0.045), (0, -0.012, s * (h / 2 + 0.022)), md, 0.006, g)
    return g


def dibujo(ruta, i):
    """Fotos viejas en sepia, inventadas: una cancha, un puente de hierro, una esquina y una guitarra."""
    from PIL import Image, ImageDraw, ImageFilter
    W, H = 520, 400; im = Image.new("RGB", (W, H), (196, 170, 128)); d = ImageDraw.Draw(im); o, m = (62, 44, 28), (128, 98, 64)
    if i == 0:
        d.rectangle((0, 210, W, H), fill=m); [d.ellipse((x, 188 + (x * 7) % 13, x + 11, 200 + (x * 7) % 13), fill=o) for x in range(0, W, 12)]; d.rectangle((190, 180, 330, 262), outline=(225, 208, 172), width=5)
        for x in (110, 170, 240, 300, 370, 420): d.ellipse((x, 262, x + 18, 280), fill=o); d.rectangle((x - 2, 280, x + 20, 330), fill=o)
    elif i == 1:
        d.rectangle((0, 280, W, H), fill=m); d.rectangle((60, 90, 84, 300), fill=o); d.rectangle((430, 90, 454, 300), fill=o); d.rectangle((40, 88, 480, 112), fill=o); d.rectangle((40, 225, 480, 236), fill=o)
        for x in range(60, 440, 38): d.line((x, 112, x + 38, 88), fill=o, width=4)
    elif i == 2:
        d.polygon([(0, 90), (250, 130), (250, 330), (0, 360)], fill=m); d.polygon([(250, 130), (W, 70), (W, 370), (250, 330)], fill=(98, 72, 46))
        for x in (40, 110, 180): d.rectangle((x, 170, x + 34, 250), fill=o)
        for x in (300, 380, 455): d.rectangle((x, 160, x + 38, 255), fill=o)
        d.line((250, 60, 250, 340), fill=o, width=5); d.ellipse((238, 42, 262, 66), fill=(235, 220, 180))
    else:
        d.ellipse((170, 200, 350, 370), fill=o); d.ellipse((195, 120, 325, 240), fill=o); d.ellipse((232, 205, 288, 261), fill=(170, 140, 98)); d.rectangle((250, 20, 270, 210), fill=(88, 62, 38))
    im.filter(ImageFilter.GaussianBlur(1.6)).save(ruta); return ruta


# ---------------------------------------------------------------- piezas
PERF = {"vino": [(0.030, 0), (0.037, 0.004), (0.0375, 0.19), (0.030, 0.222), (0.0150, 0.250), (0.0140, 0.305), (0.0160, 0.307), (0.0160, 0.320)],
        "licor": [(0.034, 0), (0.043, 0.006), (0.0430, 0.150), (0.034, 0.182), (0.0165, 0.205), (0.0155, 0.255), (0.018, 0.257), (0.018, 0.275)],
        "sifon": [(0.030, 0), (0.046, 0.010), (0.0475, 0.03), (0.0475, 0.18), (0.040, 0.215), (0.022, 0.240), (0.020, 0.262)]}


def estante(x0, x1, y, zs, md, rng):
    """Estantería de botellas: cada modelo es una sola malla repetida con datos compartidos."""
    from mesa import caja
    vid = [mat(f"vb{i}", c, 0.08, trans=0.35, capa=0.5) for i, c in enumerate(((0.02, 0.09, 0.03), (0.16, 0.055, 0.012), (0.09, 0.012, 0.014), (0.42, 0.40, 0.30)))]
    eti = [mat(f"eb{i}", c, 0.6) for i, c in enumerate(((0.80, 0.74, 0.58), (0.55, 0.05, 0.04), (0.10, 0.17, 0.10), (0.85, 0.55, 0.12)))]
    cap = [mat(f"tb{i}", c, 0.35, metal=0.5) for i, c in enumerate(((0.45, 0.07, 0.05), (0.55, 0.40, 0.12), (0.04, 0.04, 0.04)))]; mod = []
    for i in range(10):
        f = "vino" if i % 3 else "licor"; pf = PERF[f]; g = [torno("mb", pf, vid[i % 4], n=24)]; r = pf[1][0] + 0.0010; a, b = ((0.055, 0.135) if f == "vino" else (0.040, 0.120))
        g.append(torno("me", [(r, a), (r, b)], eti[(i * 3 + i // 4) % 4], n=24, tapas=False)); rt, zt = pf[-1]; g.append(torno("mt", [(rt + 0.002, zt - 0.045), (rt + 0.002, zt + 0.004)], cap[i % 3], n=16))
        for o in g: bpy.context.scene.collection.objects.unlink(o)
        mod.append(g)
    for z in zs:
        caja("tabla_e", (x1 - x0, 0.24, 0.030), ((x0 + x1) / 2, y, z - 0.016), md, 0.005); x = x0 + 0.07
        while x < x1 - 0.06:
            if rng.random() > 0.07:
                for o in mod[rng.integers(10)]: q = o.copy(); bpy.context.scene.collection.objects.link(q); q.location = (x, y - 0.03 + rng.normal(0, 0.012), z); q.rotation_euler = (0, 0, rng.uniform(0, 6.28))
            x += rng.uniform(0.092, 0.112)


def sifon(loc, vid, me, esc=1.0):
    g = vacio("sifon", loc); g.scale = (esc,) * 3; torno("cuerpo", PERF["sifon"], vid, padre=g, n=32); torno("cab", [(0.024, 0.255), (0.027, 0.262), (0.027, 0.300), (0.016, 0.315)], me, padre=g, n=24)
    curva("pico", [(0, 0, 0.292), (0.050, 0, 0.296), (0.068, 0, 0.262)], [0.009, 0.008, 0.006], me, g, 2); curva("gatillo", [(-0.005, 0, 0.312), (-0.045, 0, 0.322), (-0.075, 0, 0.292)], [0.006] * 3, me, g, 2)


def lampara(x, y, z, hora, ne, foco):
    """Pantalla de chapa esmaltada con la bombita a la vista."""
    torno("pantalla", [(0.030, 0.150), (0.045, 0.140), (0.060, 0.105), (0.200, 0.018), (0.205, 0.0), (0.198, 0.002), (0.055, 0.096), (0.030, 0.130)], ne, n=40, tapas=False).location = (x, y, z)
    tubo((x, y, z + 0.14), (x, y, ZT), 0.006, ne, None, 6); b = esfera("bombita", 0.042, (x, y, z + 0.030), foco, (1, 1, 1.15), nu=20, nv=14); b.visible_shadow = False
    l = luz("luz_colg", "POINT", (x, y, z - 0.03), dict(dorada=14, ocaso=30, noche=44)[hora], (1.0, 0.66, 0.34), 0.05); l.visible_camera = False


def mesita(x, y, giro, tela, md, rng, vid, vino, plato):
    """Mesa de cuatro con mantel, sillas, copas, platos y panera."""
    from mesa import caja, silla
    g = vacio("mesita", (x, y, 0)); g.rotation_euler = (0, 0, giro); caja("tapa", (0.80, 0.80, 0.03), (0, 0, 0.745), md, 0.004, g); n = 28; vs, fs = [], []
    for j in range(8):          # mantel: tapa plana y caída con pliegues
        for i in range(4 * n):
            t = i / n; k = int(t); u = (t - k) * 2 - 1; p = [(u, -1), (1, u), (-u, 1), (-1, -u)][k]; c = max(0, j - 1) / 6; e = 0.41 + 0.045 * c * (0.5 + 0.5 * math.sin(i * 2 * math.pi / 9.33)) + 0.020 * c
            vs.append((p[0] * e * (0.02 if j == 0 else 1), p[1] * e * (0.02 if j == 0 else 1), 0.7635 - 0.26 * c))
    N4 = 4 * n
    for j in range(7): fs += [(j * N4 + i, (j + 1) * N4 + i, (j + 1) * N4 + (i + 1) % N4, j * N4 + (i + 1) % N4) for i in range(N4)]
    malla("mantel", vs, fs, tela, padre=g)
    for a, b in ((-0.30, -0.30), (0.30, 0.30), (-0.30, 0.30), (0.30, -0.30)): tubo((a, b, 0), (a, b, 0.74), 0.022, md, None, 8, g)
    for a, b in ((0, -0.24), (0, 0.24)):
        torno("plato", [(0.004, 0.004), (0.075, 0.004), (0.115, 0.018), (0.118, 0.016), (0.078, 0.0)], plato, padre=g, n=36, tapas=False).location = (a, b, 0.766)
        c = vacio("copa", (a + 0.17, b * 0.72, 0.766), g); torno("pie", [(0.030, 0), (0.030, 0.003), (0.005, 0.008), (0.0045, 0.075), (0.028, 0.100), (0.036, 0.135), (0.031, 0.175), (0.029, 0.175), (0.034, 0.135), (0.003, 0.100)], vid, padre=c, n=28, tapas=False); torno("vino", [(0.003, 0.101), (0.026, 0.103), (0.033, 0.130), (0.003, 0.130)], vino, padre=c, n=24, tapas=False)
    b = torno("botella", PERF["vino"], mat("vv", (0.015, 0.05, 0.02), 0.06, trans=0.4, capa=0.5), padre=g, n=28); b.location = (-0.16, 0.02, 0.766)
    for s, r in ((-1, math.pi / 2), (1, -math.pi / 2)): q = silla("claude"); q.parent = g; q.location = (s * 0.70, rng.normal(0, 0.03), 0); q.rotation_euler = (0, 0, r + rng.normal(0, 0.10))
    return g


def jamon(x, y, z, k, piel, soga):
    f = lambda px, py, pz, a, i: (px * (1 + 0.05 * math.sin(a * 2 + i)), py * 0.72 * (1 + 0.05 * math.cos(a * 3)), pz)
    torno("jamon", [(0.012, 0.0), (0.075, -0.0), (0.110, 0.045), (0.128, 0.120), (0.118, 0.215), (0.080, 0.320), (0.042, 0.400), (0.032, 0.470), (0.040, 0.495), (0.012, 0.510)], piel, n=36, fn=f).location = (x, y, z)
    bpy.context.scene.collection.objects[-1].rotation_euler = (0, 0, k); tubo((x, y, z + 0.49), (x, y, 2.93), 0.005, soga, None, 6)


# ---------------------------------------------------------------- EL BODEGÓN
def bodegon(hora, detalle=1.0):
    from mesa import caja, botella, vaso
    rng = np.random.default_rng(41); luces(hora)
    caoba = madera("caoba", (0.040, 0.014, 0.007), (0.105, 0.038, 0.016), (0.185, 0.075, 0.032), (6, 6, 0.6), 0.38, 0.35, 7); tira = madera("caoba_h", (0.040, 0.014, 0.007), (0.105, 0.038, 0.016), (0.185, 0.075, 0.032), (0.6, 6, 6), 0.38, 0.35, 7)
    rev = revoque(); ne = mat("chapa", (0.018, 0.055, 0.035), 0.28, capa=0.5); bro = mat("bronce", (0.55, 0.36, 0.12), 0.28, metal=0.9); foco = mat("foco", (1, 0.8, 0.5), emis=((1.0, 0.66, 0.30), dict(dorada=7, ocaso=11, noche=13)[hora]))
    q = lambda n, v, m: malla(n, v, [(0, 1, 2, 3)], m, False)
    q("piso", [(-XP, -6, 0), (XP, -6, 0), (XP, YP, 0), (-XP, YP, 0)], damero())
    q("techo", [(-XP, -6, ZT), (-XP, YP, ZT), (XP, YP, ZT), (XP, -6, ZT)], mat("techo", (0.50, 0.40, 0.27), 0.95, bump=(12, 0.4)))
    for y in (-1.6, 0.9, 3.2): caja("viga", (2 * XP, 0.16, 0.22), (0, y, ZT - 0.11), tira, 0.01)
    # ---- paredes: la izquierda tiene el ventanal (y de -2.1 a 2.3, z de 0.95 a 2.65)
    q("p_fondo", [(-XP, YP, 0), (XP, YP, 0), (XP, YP, ZT), (-XP, YP, ZT)], rev); q("p_der", [(XP, YP, 0), (XP, -6, 0), (XP, -6, ZT), (XP, YP, ZT)], rev)
    va, vb, vz, vt = -2.1, 2.3, 0.95, 2.65
    for a, b, c, d in ((-6, va, 0, ZT), (vb, YP, 0, ZT), (va, vb, 0, vz), (va, vb, vt, ZT)): q("p_izq", [(-XP, a, c), (-XP, b, c), (-XP, b, d), (-XP, a, d)], rev)
    # ---- zócalo de tablas con moldura
    for x in np.arange(-XP + 0.09, XP, 0.18): caja("tab", (0.174, 0.030, 1.12), (x, YP - 0.015, 0.56), caoba, 0.008)
    for s in (-1, 1):
        for y in np.arange(-2.9, YP, 0.18): caja("tab", (0.030, 0.174, 0.93 if s < 0 and va - 0.1 < y < vb + 0.1 else 1.12), (s * (XP - 0.015), y, 0.465 if s < 0 and va - 0.1 < y < vb + 0.1 else 0.56), caoba, 0.008)
    caja("moldura", (2 * XP, 0.060, 0.055), (0, YP - 0.03, 1.145), tira, 0.012); caja("moldura", (0.060, 7.2, 0.055), (XP - 0.03, 0.15, 1.145), tira, 0.012)
    # ---- ventanal: marco, travesaños, vidrio fileteado y la calle
    for y in np.linspace(va, vb, 5): caja("parante", (0.09, 0.075, vt - vz + 0.10), (-XP, y, (vz + vt) / 2), caoba, 0.008)
    for z in (vz, 2.15, vt): caja("travesano", (0.09, vb - va + 0.10, 0.075), (-XP, (va + vb) / 2, z), tira, 0.008)
    caja("alfeizar", (0.24, vb - va + 0.2, 0.045), (-XP + 0.08, (va + vb) / 2, vz - 0.03), tira, 0.010)
    calle(hora, rng)
    # ---- cortinita de bodegón a media ventana
    co = mat("cortina", (0.78, 0.72, 0.60), 0.9, tela=0.4, alfa=0.93); ys = np.linspace(va + 0.05, vb - 0.05, 260); xs = -XP + 0.085 + 0.022 * np.sin(ys * 46) + 0.008 * np.sin(ys * 17); n = len(ys)
    malla("cortina", [(x, y, z) for z in (1.02, 1.42) for x, y in zip(xs, ys)], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], co); tubo((-XP + 0.085, va, 1.43), (-XP + 0.085, vb, 1.43), 0.010, bro)
    # ---- mostrador y estantería del fondo
    X0, X1, YM = -1.75, 1.95, 2.72
    for x in np.linspace(X0 + 0.31, X1 - 0.31, 6): caja("panel", (0.60, 0.05, 0.98), (x, YM, 0.51), caoba, 0.010); caja("panel_in", (0.44, 0.03, 0.70), (x, YM - 0.022, 0.52), tira, 0.022)
    caja("lado", (0.05, 0.60, 1.0), (X0, YM + 0.28, 0.51), caoba, 0.01); caja("lado", (0.05, 0.60, 1.0), (X1, YM + 0.28, 0.51), caoba, 0.01)
    caja("estano", (X1 - X0 + 0.16, 0.70, 0.050), ((X0 + X1) / 2, YM + 0.24, 1.035), mat("estano", (0.50, 0.50, 0.48), 0.26, metal=0.9, bump=(5, 0.25)), 0.016); tubo((X0, YM - 0.10, 0.20), (X1, YM - 0.10, 0.20), 0.018, bro)
    estante(X0 + 0.05, X1 - 0.05, YP - 0.15, (1.30, 1.72, 2.14, 2.56), tira, rng)
    for x in (X0, (X0 + X1) / 2, X1): caja("montante", (0.055, 0.27, 1.85), (x, YP - 0.15, 2.05), caoba, 0.008)
    caja("cornisa", (X1 - X0 + 0.22, 0.34, 0.10), ((X0 + X1) / 2, YP - 0.17, 2.99), tira, 0.022); caja("espalda", (X1 - X0, 0.02, 1.80), ((X0 + X1) / 2, YP - 0.02, 2.05), mat("espejo", (0.34, 0.30, 0.24), 0.16, metal=0.85), 0.002)
    vs = mat("sif_v", (0.10, 0.34, 0.42), 0.05, trans=0.75, capa=0.6); vs2 = mat("sif_v2", (0.16, 0.36, 0.12), 0.05, trans=0.75, capa=0.6); cr = mat("cromo", (0.75, 0.75, 0.75), 0.15, metal=1.0)
    for i, x in enumerate((-1.52, -1.38, -1.23)): sifon((x, YM + 0.16 + 0.05 * (i % 2), 1.06), vs if i != 1 else vs2, cr)
    cam = vacio("campana", (1.45, YM + 0.18, 1.06)); torno("base", [(0.15, 0), (0.15, 0.015), (0.03, 0.02), (0.03, 0.07), (0.16, 0.08), (0.16, 0.09)], cr, padre=cam, n=36); torno("vidrio", [(0.150, 0.09), (0.150, 0.20), (0.11, 0.27), (0.02, 0.30), (0.02, 0.33)], mat("vid_c", (1, 1, 1), 0.03, trans=1.0, alfa=0.22), padre=cam, n=36, tapas=False)
    torno("queso", [(0.004, 0.092), (0.10, 0.092), (0.112, 0.12), (0.10, 0.155), (0.004, 0.158)], mat("queso", (0.80, 0.52, 0.16), 0.55, sss=0.2), padre=cam, n=36)
    # ---- heladera antigua de madera con herrajes, a la derecha
    hx = 3.12; caja("heladera", (1.45, 0.62, 2.02), (hx, YP - 0.33, 1.03), tira, 0.015); cl = madera("roble", (0.17, 0.080, 0.030), (0.30, 0.155, 0.060), (0.42, 0.24, 0.10), (6, 6, 0.6), 0.36, 0.35, 8)
    for i in range(2):
        for j, (z, h) in enumerate(((0.55, 0.80), (1.45, 0.86))):
            x = hx - 0.35 + 0.70 * i; caja("puerta", (0.64, 0.045, h), (x, YP - 0.655, z), cl, 0.016); caja("hueco", (0.47, 0.03, h - 0.18), (x, YP - 0.670, z), caoba, 0.020); caja("manija", (0.022, 0.045, 0.17), (x + (0.265 if i == 0 else -0.265), YP - 0.70, z), bro, 0.008)
            for s in (-1, 1): caja("bisagra", (0.10, 0.012, 0.045), (x + (-0.27 if i == 0 else 0.27), YP - 0.682, z + s * h * 0.36), bro, 0.004)
    # ---- pizarra, cuadros y banderín
    cc, cm = (236, 232, 220), (246, 200, 96)
    p = cartel("/tmp/bod_pizarra.png", (900, 1150), (30, 36, 33), (150, 110, 60), [("MENÚ DEL DÍA", 110, 88, cm, "Anton.ttf"), ("Milanesa napolitana", 265, 58, cc, "Mont800.ttf"), ("Ravioles con tuco", 375, 58, cc, "Mont800.ttf"), ("Mondongo", 485, 58, cc, "Mont800.ttf"), ("Matambre a la pizza", 595, 58, cc, "Mont800.ttf"), ("Flan con dulce", 705, 58, cc, "Mont800.ttf"), ("VERMÚ CON PICADA", 860, 66, cm, "Anton.ttf"), ("no se fía", 1010, 60, (226, 120, 100), "Mont800.ttf")])
    cuadro("pizarra", p, (0.86, 1.10), (-2.62, YP - 0.02, 1.95), 0, caoba, 0.85)
    fo = [dibujo(f"/tmp/bod_foto{i}.png", i) for i in range(4)]
    for i, (y, z, w) in enumerate(((2.75, 1.85, 0.62), (1.85, 2.10, 0.52), (1.80, 1.55, 0.50), (0.90, 1.88, 0.66), (-0.10, 2.08, 0.50), (-0.15, 1.55, 0.52))): cuadro(f"foto{i}", fo[i % 4], (w, w * 0.77), (XP - 0.02, y, z), -math.pi / 2, caoba if i % 2 else tira, 0.35)
    cuadro("foto_f", fo[2], (0.50, 0.385), (-3.85, YP - 0.02, 1.95), 0, tira, 0.35)
    b = cartel("/tmp/bod_cartel.png", (1000, 300), (112, 22, 20), (226, 178, 84), [("HOY SE JUEGA", 100, 92, (244, 226, 180), "Anton.ttf"), ("y el que pierde, paga", 215, 54, (244, 226, 180), "Mont800.ttf")])
    cuadro("cartel", b, (1.10, 0.33), (hx, YP - 0.02, 2.48), 0, tira, 0.5)
    # ---- jamones, salames y ajos colgados de una barra arriba del mostrador
    pi = mat("jamon", (0.34, 0.120, 0.050), 0.45, sss=0.15, bump=(28, 0.6)); sa = mat("salame", (0.30, 0.085, 0.060), 0.7, bump=(60, 0.9)); so = mat("soga", (0.50, 0.38, 0.20), 0.9)
    tubo((X0 - 0.1, YM + 0.10, 2.94), (X1 + 0.1, YM + 0.10, 2.94), 0.016, bro)
    for i, x in enumerate((-1.45, -1.12, 1.28, 1.62)): jamon(x, YM + 0.10, 2.22 - 0.05 * (i % 2), i * 1.3, pi, so)
    for x in (-0.80, -0.68, -0.57, 0.78, 0.90, 1.00): h = rng.uniform(0.30, 0.42); tubo((x, YM + 0.10, 2.80 - h), (x, YM + 0.10, 2.80), 0.026, sa, 0.024, 12); tubo((x, YM + 0.10, 2.80), (x, YM + 0.10, 2.94), 0.004, so, None, 6)
    # ---- mesas del salón
    vid = mat("vidrio_m", (1, 1, 1), 0.03, trans=1.0, alfa=0.30); vino = mat("vino_m", (0.13, 0.006, 0.012), 0.08); pl = mat("loza", (0.84, 0.82, 0.77), 0.18, capa=0.5); ro, ve = mantel("mantel_r", (0.52, 0.035, 0.035)), mantel("mantel_v", (0.045, 0.20, 0.085))
    for x, y, g, t in ((-3.55, 1.25, 0.10, ro), (3.45, 1.15, -0.08, ve), (-3.45, -1.15, 0.05, ve), (3.55, -1.30, 0.06, ro)): mesita(x, y, g, t, caoba, rng, vid, vino, pl)
    # ---- lámparas; la de la mesa queda arriba, fuera de cuadro
    for x, y, z in ((-3.45, 1.25, 1.98), (3.45, 1.15, 1.98), (-1.05, 2.45, 2.02), (0.10, 2.45, 2.02), (1.25, 2.45, 2.02)): lampara(x, y, z, hora, ne, foco)
    luz("estante_l", "AREA", (0.1, YM + 0.35, 2.85), dict(dorada=16, ocaso=22, noche=26)[hora], (1.0, 0.68, 0.36), 1.0, a=(0.1, YP, 1.6))
    if hora != "noche":          # el sol entra por el ventanal y dibuja la reja en el piso
        luz("sol", "SUN", (0, 0, 5), dict(dorada=5.5, ocaso=2.6)[hora], dict(dorada=(1.0, 0.76, 0.46), ocaso=(1.0, 0.42, 0.18))[hora], math.radians(1.2), a=(2.2, 0.95, 5 - dict(dorada=1.25, ocaso=0.75)[hora]))


def calle(hora, rng):
    """Lo que se ve por la ventana: vereda, adoquines, un frente con persianas, un árbol y el farol de la esquina."""
    from mesa import caja
    f = dict(dorada=0.55, ocaso=0.30, noche=0.07)[hora]; c = dict(dorada=(1.0, 0.84, 0.62), ocaso=(1.0, 0.52, 0.34), noche=(0.42, 0.52, 0.95))[hora]; k = lambda a, e=1.0: ((a[0] * c[0], a[1] * c[1], a[2] * c[2]), f * e)
    fr = [mat(f"frente{i}", a, 0.9, emis=k(a, 0.9)) for i, a in enumerate(((0.62, 0.42, 0.26), (0.50, 0.24, 0.16), (0.66, 0.60, 0.46)))]; os_ = mat("persiana", (0.06, 0.12, 0.09), 0.6, emis=k((0.06, 0.12, 0.09))); pv = mat("adoquin", (0.16, 0.15, 0.15), 0.8, bump=(7, 1.0), emis=k((0.14, 0.13, 0.13), 0.7))
    malla("calle", [(-16, -14, -0.12), (-XP - 0.1, -14, -0.12), (-XP - 0.1, 16, -0.12), (-16, 16, -0.12)], [(0, 1, 2, 3)], pv, False); y = -13.0; i = 0
    prende = mat("vent_p", (0, 0, 0), emis=((1.0, 0.62, 0.26), dict(dorada=0.25, ocaso=1.3, noche=2.0)[hora]))
    while y < 15:
        w = rng.uniform(3.6, 5.0); caja("frente", (0.5, w - 0.04, 6.0), (-13.0, y + w / 2, 3.0), fr[i % 3], 0.02); caja("cornisa_f", (0.75, w, 0.16), (-12.9, y + w / 2, 3.55), fr[(i + 2) % 3], 0.02)
        for u in (0.27, 0.73): caja("vano", (0.10, 0.95, 1.9), (-12.72, y + w * u, 1.75), prende if (i + int(u * 2)) % 3 == 1 else os_, 0.02)
        y += w; i += 1
    malla("cielo_c", [(-20, -30, -2), (-20, 34, -2), (-20, 34, 18), (-20, -30, 18)], [(0, 1, 2, 3)], mat("cielo_c", (0, 0, 0), emis=(dict(dorada=(0.86, 0.74, 0.55), ocaso=(0.86, 0.36, 0.22), noche=(0.020, 0.030, 0.080))[hora], 1.0)), False)
    hi = mat("hierro_f", (0.02, 0.03, 0.025), 0.5); tubo((-8.2, 0.75, -0.1), (-8.2, 0.75, 3.0), 0.05, hi, 0.035, 10)
    esfera("farol", 0.17, (-8.2, 0.75, 3.05), mat("farol", (0.9, 0.85, 0.7), 0.3, emis=((1.0, 0.72, 0.38), dict(dorada=0.5, ocaso=3.0, noche=6.0)[hora])))
    tubo((-9.2, -1.2, -0.1), (-9.1, -1.1, 2.3), 0.13, mat("tronco_c", (0.10, 0.07, 0.05), 0.9, emis=k((0.10, 0.07, 0.05))), 0.10, 10)
    L_.hojas_copa("arbol_c", [(-9.1, -1.1, 3.0), (-9.0, -0.3, 2.7), (-9.2, -1.9, 2.8)], [1.0, 0.8, 0.8], L_.mat_hoja("hoja_c", (0.04, 0.085, 0.02), (0.12, 0.19, 0.045), 0.5), 2600, 0.16, rng)
