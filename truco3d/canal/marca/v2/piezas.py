"""Piezas 3D de la marca de Proyecto Truco, versión 2 (Blender 5.1, pip install bpy). Mira a -Y; radio de la cara = 1."""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
AQUI = os.path.dirname(os.path.abspath(__file__))
CARTAS = os.path.join(AQUI, "..", "..", "..", "cartas")
FUENTES = os.path.join(AQUI, "..", "fuentes")
NARANJA, VERDE = "F26A21", "12A66A"
R = math.radians


def nueva(w, h, muestras, fondo="0A1B22", fuerza=.35):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.device = "CPU"; s.cycles.samples = muestras
    s.cycles.use_denoising = True; s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.use_adaptive_sampling = True; s.cycles.adaptive_threshold = .02
    s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 5; s.cycles.caustics_reflective = False
    s.render.resolution_x, s.render.resolution_y = w, h
    s.view_settings.view_transform = "Khronos PBR Neutral"
    wd = bpy.data.worlds.new("w"); s.world = wd; wd.use_nodes = True
    bg = wd.node_tree.nodes.get("Background") or wd.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value = lin(fondo); bg.inputs[1].default_value = fuerza
    return s


def lin(h):
    f = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
    return tuple(f(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1,)


_m = {}
def mat(color, rug=.4, metal=0., coat=0., emi=0., sss=0., relieve=None):
    """relieve = (escala, fuerza): ruido fino para que no parezca plástico de juguete."""
    m = bpy.data.materials.new(color); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color); b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .12
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.2, .08, .04)
    if emi:
        b.inputs["Emission Color"].default_value = lin(color); b.inputs["Emission Strength"].default_value = emi
    if relieve:
        n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = relieve[0]; n.inputs["Detail"].default_value = 6
        bu = nt.nodes.new("ShaderNodeBump"); bu.inputs["Strength"].default_value = relieve[1]; bu.inputs["Distance"].default_value = .02
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        nt.links.new(n.outputs[0], bu.inputs["Height"]); nt.links.new(bu.outputs[0], b.inputs["Normal"])
    return m


def rayado(m, c1, c2, escala, dir="Z", giro=(0, 0, 0), dureza=.03):
    """Franjas de dos colores sobre un material (empuñadura, paja, madera)."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = giro
    w = nt.nodes.new("ShaderNodeTexWave"); w.wave_type = "RINGS" if dir == "RINGS" else "BANDS"; setattr(w, "rings_direction" if dir == "RINGS" else "bands_direction", "Z" if dir == "RINGS" else dir); w.inputs["Scale"].default_value = escala
    r = nt.nodes.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .5 - dureza; r.color_ramp.elements[1].position = .5 + dureza
    r.color_ramp.elements[0].color = lin(c1); r.color_ramp.elements[1].color = lin(c2)
    nt.links.new(tc.outputs["Object"], mp.inputs[0]); nt.links.new(mp.outputs[0], w.inputs["Vector"])
    nt.links.new(w.outputs["Color"], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs["Base Color"])
    return w


def grupo(nombre="g", padre=None, loc=(0, 0, 0), rot=(0, 0, 0), esc=1):
    e = bpy.data.objects.new(nombre, None); bpy.context.scene.collection.objects.link(e)
    e.parent = padre; e.location = loc; e.rotation_euler = [R(a) for a in rot]; e.scale = (esc,) * 3
    return e


def malla(verts, caras, m, padre=None, loc=(0, 0, 0), rot=(0, 0, 0), esc=(1, 1, 1), suave=True, sub=0):
    me = bpy.data.meshes.new("m"); me.from_pydata(verts, [], caras); me.validate(); me.update()
    o = bpy.data.objects.new("o", me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    if suave:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    if sub:
        s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = sub
    o.parent = padre; o.location = loc; o.rotation_euler = [R(a) for a in rot]; o.scale = esc
    return o


def torno(perfil, m, padre=None, n=96, **k):
    """Gira (radio, altura) alrededor de Z."""
    v, f = [], []
    for r, z in perfil:
        for i in range(n):
            a = 2 * math.pi * i / n; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(perfil) - 1):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if perfil[0][0] > 1e-4: f.append(tuple(range(n))[::-1])
    if perfil[-1][0] > 1e-4: f.append(tuple((len(perfil) - 1) * n + i for i in range(n)))
    return malla(v, f, m, padre, **k)


def redondo(pts, r=.05, pasos=6):
    """Redondea las esquinas de un perfil."""
    out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        a, b, c = Vector(a), Vector(b), Vector(c)
        d = min(r, (a - b).length / 2, (c - b).length / 2)
        p, q = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        for i in range(pasos + 1):
            t = i / pasos; out.append(tuple(p * (1 - t) ** 2 + b * 2 * t * (1 - t) + q * t * t))
    return out + [pts[-1]]


def bola(m, padre=None, loc=(0, 0, 0), esc=(1, 1, 1), rot=(0, 0, 0)):
    p = [(max(math.sin(math.pi * i / 32), 0), -math.cos(math.pi * i / 32)) for i in range(33)]
    p[0] = (0.0001, -1); p[-1] = (0.0001, 1)
    return torno(p, m, padre, n=48, loc=loc, esc=esc, rot=rot)


def tubo(pts, radio, m, padre=None, radios=None, loc=(0, 0, 0), rot=(0, 0, 0), cerrado=False):
    cu = bpy.data.curves.new("c", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = radio; cu.bevel_resolution = 8
    cu.use_fill_caps = True; cu.resolution_u = 16
    s = cu.splines.new("NURBS"); s.points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        s.points[i].co = (*p, 1); s.points[i].radius = radios[i] if radios else 1
    s.order_u = min(4, len(pts)); s.use_endpoint_u = not cerrado; s.use_cyclic_u = cerrado
    o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(m)
    o.parent = padre; o.location = loc; o.rotation_euler = [R(a) for a in rot]
    if not cerrado:
        for i in (0, -1):
            k = radio * (radios[i] if radios else 1)
            e = bola(m, o, pts[i], (k, k, k))
    return o


def aro(rad, grosor, m, padre=None, loc=(0, 0, 0), rot=(90, 0, 0)):
    p = [(rad + grosor * math.cos(2 * math.pi * i / 20), grosor * math.sin(2 * math.pi * i / 20)) for i in range(21)]
    v, f, n = [], [], 72
    for r, z in p[:-1]:
        for i in range(n):
            a = 2 * math.pi * i / n; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(20):
        for i in range(n):
            f.append((j * n + i, j * n + (i + 1) % n, ((j + 1) % 20) * n + (i + 1) % n, ((j + 1) % 20) * n + i))
    return malla(v, f, m, padre, loc=loc, rot=rot)


def fundir(partes, m, padre=None, voxel=.02, suav=8):
    """Une cápsulas (p, q, r1, r2) en una sola forma blanda: así salen los guantes."""
    vs, fs = [], []
    for p, q, r1, r2 in partes:
        p, q = Vector(p), Vector(q); eje = q - p; L = max(eje.length, 1e-4)
        giro = eje.to_track_quat("Z", "Y").to_matrix() if L > 1e-3 else Matrix.Identity(3)
        perfil = [(max(r1 * math.sin(a), 1e-4), -r1 * math.cos(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]]
        perfil += [(max(r2 * math.cos(a), 1e-4), L + r2 * math.sin(a)) for a in [math.pi / 2 * i / 8 for i in range(9)]]
        n, b0 = 24, len(vs)
        for r, z in perfil:
            for i in range(n):
                a = 2 * math.pi * i / n; vs.append(tuple(p + giro @ Vector((r * math.cos(a), r * math.sin(a), z))))
        for j in range(len(perfil) - 1):
            for i in range(n):
                fs.append((b0 + j * n + i, b0 + j * n + (i + 1) % n, b0 + (j + 1) * n + (i + 1) % n, b0 + (j + 1) * n + i))
        fs.append(tuple(b0 + i for i in range(n))[::-1]); fs.append(tuple(b0 + (len(perfil) - 1) * n + i for i in range(n)))
    o = malla(vs, fs, m, padre)
    re = o.modifiers.new("r", "REMESH"); re.mode = "VOXEL"; re.voxel_size = voxel; re.use_smooth_shade = True
    s = o.modifiers.new("s", "SMOOTH"); s.factor = .5; s.iterations = suav
    return o


# ---------------------------------------------------------------- cartas
def carta(n, padre=None, loc=(0, 0, 0), rot=(0, 0, 0), alto=1.6, curva=.0):
    """Carta con esquinas redondas, espesor y una leve comba. Frente hacia -Y."""
    H = alto; W = H * 500 / 770; rad = .055 * H; g = .006 * H
    def dentro(x, z):
        cx, cz = W / 2 - rad, H / 2 - rad
        dx, dz = max(abs(x) - cx, 0), max(abs(z) - cz, 0)
        d = math.hypot(dx, dz)
        if d > rad:
            x = math.copysign(cx + dx * rad / d, x) if dx else x; z = math.copysign(cz + dz * rad / d, z) if dz else z
        return x, z
    nx, nz = 60, 90; me = bpy.data.meshes.new("carta"); v, f = [], []
    for lado in (-1, 1):
        for j in range(nz + 1):
            for i in range(nx + 1):
                x, z = dentro(-W / 2 + W * i / nx, -H / 2 + H * j / nz)
                v.append((x, lado * g / 2 + curva * ((x / (W / 2)) ** 2), z))
    N = (nx + 1) * (nz + 1); idx = lambda l, i, j: l * N + j * (nx + 1) + i
    for l in (0, 1):
        for j in range(nz):
            for i in range(nx):
                q = (idx(l, i, j), idx(l, i + 1, j), idx(l, i + 1, j + 1), idx(l, i, j + 1)); f.append(q if l == 0 else q[::-1])
    borde = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(nz)] + [(i, nz) for i in range(nx, 0, -1)] + [(0, j) for j in range(nz, 0, -1)]
    for a, b in zip(borde, borde[1:] + borde[:1]): f.append((idx(0, *a), idx(1, *a), idx(1, *b), idx(0, *b)))
    me.from_pydata(v, [], f)
    uv = me.uv_layers.new()
    for p in me.polygons:
        for li in p.loop_indices:
            x, y, z = me.vertices[me.loops[li].vertex_index].co; u = x / W + .5
            uv.data[li].uv = (u if p.index < nx * nz else 1 - u, z / H + .5)
    for k, nombre in enumerate((n, "dorso")):
        m = mat("FFFDF6", .42, coat=.25); nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(CARTAS, nombre + ".png"), check_existing=True)
        t.interpolation = "Cubic"; mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"
        mx.inputs[6].default_value = lin("FFFDF6"); nt.links.new(t.outputs["Alpha"], mx.inputs[0]); nt.links.new(t.outputs["Color"], mx.inputs[7])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"]); me.materials.append(m)
    me.polygons.foreach_set("material_index", [0 if i < nx * nz else (1 if i < 2 * nx * nz else 0) for i in range(len(me.polygons))])
    o = bpy.data.objects.new("carta", me); bpy.context.scene.collection.objects.link(o)
    o.parent = padre; o.location = loc; o.rotation_euler = [R(a) for a in rot]
    return o


# ---------------------------------------------------------------- personaje
def cabeza(color, padre=None, ojo_i="abierto", ojo_d="abierto", mira=(0, 0), cejas=((0, 0), (0, 0)), boca="media",
           lentes=False, gorro=None, bigote=False, claro=None):
    """Disco con borde blanco, como en los videos, pero con volumen. ojo: abierto|picaro|guino. cejas: (alto, giro) por lado."""
    g = grupo("cabeza", padre)
    piel = mat(color, .38, coat=.5, sss=.12, relieve=(60, .02)); blanco = mat("F7F2E8", .35, coat=.4)
    negro = mat("17120F", .25, coat=.8); esclera = mat("FFFFFF", .15, coat=1)
    torno(redondo([(.001, -.20), (.99, -.20), (1.07, -.12), (1.07, .10), (.99, .16), (.001, .16)], .08), blanco, g, 160, rot=(90, 0, 0))
    p = [(.94 * math.sin(math.pi / 2 * i / 24), .16 + .15 * math.cos(math.pi / 2 * i / 24) ** .7) for i in range(25)]
    p[0] = (.001, .31); torno([(.001, .1), (.94, .1)] + p[::-1], piel, g, 160, rot=(90, 0, 0))
    for lado, tipo, (alto, giro) in ((-1, ojo_i, cejas[0]), (1, ojo_d, cejas[1])):
        x = .34 * lado; z = .17
        if tipo == "guino":
            tubo([(x - .2, -.335, z - .03), (x - .1, -.36, z + .07), (x + .1, -.36, z + .07), (x + .2, -.335, z - .03)], .042, negro, g)
        else:
            bola(esclera, g, (x, -.27, z), (.215, .12, .275))
            px, pz = x + mira[0] * .1, z + mira[1] * .12
            bola(negro, g, (px, -.362, pz), (.108, .05, .125))
            bola(mat("FFFFFF", emi=1.5), g, (px - .035, -.41, pz + .05), (.028, .012, .032))
            if tipo == "picaro":   # párpado pesado
                bola(piel, g, (x, -.265, z + .20), (.235, .135, .17), rot=(0, 6 * lado, 0))
        zc = z + .40 + alto
        tubo([(x - .2, -.33, zc - .03), (x - .07, -.37, zc + .035), (x + .07, -.37, zc + .035), (x + .2, -.33, zc - .03)], .052, negro, g,
             radios=[.75, 1.1, 1.1, .75])
        t = [o for o in g.children if o.type == "CURVE"][-1]
        t.matrix_local = Matrix.Translation((x, 0, zc)) @ Matrix.Rotation(R(giro), 4, "Y") @ Matrix.Translation((-x, 0, -zc))
        if lentes:
            aro(.30, .036, negro, g, (x, -.41, z), (90, 0, 0))
    if lentes:
        tubo([(-.06, -.41, .2), (-.02, -.44, .25), (.02, -.44, .25), (.06, -.41, .2)], .032, negro, g)
        for s in (-1, 1): tubo([(.63 * s, -.41, .2), (.8 * s, -.36, .22), (.95 * s, -.15, .22)], .03, negro, g)
    bola(mat(claro or color, .3, coat=.7, sss=.2), g, (0, -.38, -.11), (.115, .12, .105))
    rojo = mat("6B1416", .4); diente = mat("FFFFFF", .2, coat=.6)
    if boca == "media":      # sonrisa de costado
        tubo([(-.28, -.31, -.40), (-.1, -.36, -.47), (.16, -.35, -.45), (.36, -.29, -.26)], .042, negro, g)
        tubo([(.31, -.29, -.21), (.37, -.29, -.24), (.41, -.28, -.31)], .03, negro, g)
    elif boca == "risa":     # boca abierta con dientes
        def semi(rx, rz, y, m, zc, corte=0):
            n = 40; v = [(rx * math.cos(math.pi + math.pi * i / n), y, zc + rz * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)]
            v = [(a, b, min(c, zc - corte)) for a, b, c in v]; N = len(v); v += [(a, b + .1, c) for a, b, c in v]
            f = [tuple(range(N))] + [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]
            o = malla(v, f, m, g, suave=False); b = o.modifiers.new("b", "BEVEL"); b.width = .02; b.segments = 3; b.limit_method = "ANGLE"
        semi(.40, .36, -.345, negro, -.30); semi(.355, .31, -.355, rojo, -.325)
        bola(mat("E8505B", .3, coat=.6), g, (.02, -.35, -.56), (.19, .03, .08))
        o = malla([(a, b, c) for b in (-.375, -.33) for a, c in ((-.335, -.33), (.335, -.33), (.30, -.42), (-.30, -.42))],
                  [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], diente, g, suave=False)
        b = o.modifiers.new("b", "BEVEL"); b.width = .018; b.segments = 4
    elif boca == "seria":
        tubo([(-.24, -.33, -.42), (-.08, -.355, -.40), (.08, -.355, -.40), (.26, -.33, -.45)], .042, negro, g)
    if bigote:
        bl = mat("F4EFE6", .7, relieve=(25, .5))
        for s in (-1, 1): tubo([(.02 * s, -.38, -.25), (.16 * s, -.42, -.24), (.32 * s, -.38, -.30), (.44 * s, -.33, -.22)], .085, bl, g, radios=[1, 1.15, .75, .15])
    if gorro == "rancho":
        h = grupo("rancho", g, (0, .02, .80), (-7, -5, 0))
        paja = mat("F1D9A0", .75, relieve=(90, .25)); w = rayado(paja, "E2BF78", "F7E6BC", 9, "RINGS", dureza=.5)
        cop = mat("F1D9A0", .75, relieve=(90, .25)); rayado(cop, "E2BF78", "F7E6BC", 7, "Z", dureza=.5)
        torno(redondo([(.6, -.02), (1.18, -.02), (1.21, .01), (1.18, .045), (.6, .045)], .02), paja, h, 128)
        torno(redondo([(.70, 0), (.67, .52), (.001, .55)], .07), cop, h, 128)
        torno([(.712, .045), (.70, .22)], mat("1C2A4A", .55), h, 128); torno([(.72, .05), (.71, .065)], mat("1C2A4A", .55), h)
        h.scale = (.93, .93, .93)
    if gorro == "boina":
        h = grupo("boina", g, (.06, .02, .92), (-8, 10, 0)); pa = mat("23283A", .85, relieve=(120, .5))
        torno(redondo([(.001, .32), (.55, .30), (.98, .12), (1.0, .0), (.62, -.10), (.60, -.16), (.001, -.16)], .2, 10), pa, h, 128)
        tubo([(0, 0, .28), (.02, 0, .37), (.05, 0, .42)], .035, pa, h)
    return g


def cuerpo(color, padre=None, panuelo=None):
    g = grupo("cuerpo", padre); m = mat(color, .5, coat=.2, sss=.08, relieve=(80, .06))
    torno(redondo([(.001, -2.9), (.92, -2.9), (.90, -1.9), (.62, -1.30), (.22, -1.22), (.2, -.8), (.001, -.8)], .3, 10), m, g)
    if panuelo:
        pm = mat(panuelo, .7, relieve=(60, .3))
        aro(.36, .13, pm, g, (0, -.02, -1.22), (-6, 0, 0)); bola(pm, g, (0, -.50, -1.32), (.13, .10, .12))
        for s in (-1, 1): tubo([(0, -.52, -1.34), (.14 * s, -.66, -1.48), (.26 * s, -.80, -1.80)], .10, pm, g, radios=[.6, 1.5, .4])
    return g


def brazo(color, hombro, codo, mano, padre=None):
    return tubo([hombro, codo, codo, mano], .17, mat(color, .5, coat=.2, sss=.08), padre, radios=[1.15, 1.05, 1.05, .85])


def guante():
    return mat("FBF8F1", .55, sss=.15, coat=.15)


# ---------------------------------------------------------------- espada y basto (dibujo propio)
def espada(padre=None, **k):
    """Punta hacia abajo; largo total ~4.2, guarda en z=0."""
    g = grupo("espada", padre, **k)
    ac = mat("BFD9F2", .16, metal=1); az = mat("4E8FD0", .22, metal=1); oro = mat("FFC02E", .2, metal=1)
    v, f = [], []
    for z, w, e in ((-.05, .21, .06), (-2.6, .17, .05), (-3.15, .001, .004)):
        v += [(-w, 0, z), (0, -e, z), (w, 0, z), (0, e, z)]
    for j in (0, 1):
        for i in range(4): f.append((j * 4 + i, j * 4 + (i + 1) % 4, j * 4 + 4 + (i + 1) % 4, j * 4 + 4 + i))
    malla(v, f, ac, g, suave=False)
    tubo([(0, -.055, -.1), (0, -.052, -1.2), (0, -.045, -2.2)], .028, az, g, radios=[1.3, 1.1, .3])
    tubo([(-.62, 0, .06), (-.3, 0, -.02), (.3, 0, -.02), (.62, 0, .06)], .1, oro, g, radios=[.8, 1.1, 1.1, .8])
    for s in (-1, 1):
        for dx, dz in ((.12, 0), (0, .13), (0, -.13)): bola(oro, g, (s * (.68 + dx), 0, .07 + dz), (.115, .1, .115))
    bola(oro, g, (0, 0, 0), (.24, .15, .2)); bola(mat("D3202A", .1, coat=1), g, (0, -.13, 0), (.11, .07, .11))
    gr = mat("D3202A", .4, coat=.4); rayado(gr, "D3202A", "FFC02E", 2.0, "Z", (0, R(35), 0), .04)
    torno(redondo([(.10, .12), (.13, .5), (.10, .92)], .2), gr, g); bola(oro, g, (0, 0, 1.03), (.17, .17, .17))
    return g


def basto(padre=None, **k):
    """Garrote verde con nudos; punta fina abajo; de z=-3 a z=1.1."""
    g = grupo("basto", padre, **k); rnd = random.Random(4)
    ve = mat("2B8A18", .6, coat=.12, relieve=(5, .9)); am = mat("F5D547", .5, coat=.2); os_ = mat("1C6512", .5)
    n, P = 72, []
    for j in range(61):
        t = 1 - (1 - j / 60) ** 1.5; z = -3.0 + 4.1 * t; r = .13 + .30 * t ** 1.3
        r *= math.sqrt(max(0.0, 1 - max(0, (t - .9) / .1) ** 2 * .97)) if t > .9 else 1
        P.append((r, z))
    v, f = [], []
    for j, (r, z) in enumerate(P):
        for i in range(n):
            a = 2 * math.pi * i / n
            q = r * (1 + .10 * math.sin(3 * a + z * 1.7) + .05 * math.sin(5 * a - z * 2.9) + .05 * math.sin(z * 4))
            v.append((q * math.cos(a) + .05 * math.sin(z * 1.5), q * math.sin(a), z))
    for j in range(60):
        for i in range(n): f.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    f += [tuple(range(n))[::-1], tuple(60 * n + i for i in range(n))]
    malla(v, f, ve, g)
    tubo([(-.10, -.40, .75), (-.10, -.36, .2), (-.05, -.29, -.6), (.0, -.20, -1.5), (.02, -.14, -2.3)], .06, am, g, radios=[.5, 1.2, 1.1, .8, .2])
    for x, z, lado, e in ((-.36, .30, -1, 1.25), (.33, -.30, 1, 1.1), (-.25, -1.05, -1, .95), (.21, -1.85, 1, .75)):   # ramas cortadas al ras
        h = grupo("nudo", g, (x, -.06, z), (0, 58 * lado, 0), e)
        torno(redondo([(.24, -.2), (.17, .02), (.155, .10), (.001, .10)], .05), ve, h, 40)
        torno([(.125, .095), (.12, .115), (.001, .118)], am, h, 40); torno([(.06, .117), (.05, .124), (.001, .124)], os_, h, 40)
    for x, y, z, e in ((.17, -.38, .55, 1), (.13, -.31, -.55, .85), (-.15, -.24, -1.3, .7)):
        aro(.085 * e, .03 * e, os_, g, (x, y, z)); bola(am, g, (x, y + .02, z), (.07 * e, .04, .07 * e))
    return g


def moneda(padre=None, r=1, **k):
    """Un oro: moneda con borde, gajos y sol al medio."""
    g = grupo("oro", padre, **k); o1 = mat("FFC23A", .27, metal=1, relieve=(30, .05)); o2 = mat("E08A12", .3, metal=1); o3 = mat("F0A024", .42, metal=1)
    torno(redondo([(.001, -.12), (1, -.12), (1, .12), (.90, .12), (.88, .06), (.001, .06)], .03), o1, g, 160, rot=(90, 0, 0))
    torno([(.001, .062), (.70, .062), (.70, .066), (.001, .066)], o3, g, 96, rot=(90, 0, 0)); aro(.71, .022, o1, g, (0, -.065, 0))
    for i in range(48):
        a = 2 * math.pi * i / 48; bola(o1, g, (.8 * math.cos(a), -.07, .8 * math.sin(a)), (.032, .03, .032))
    for i in range(24):
        a = 2 * math.pi * i / 24; L = .66 if i % 2 == 0 else .52
        pts = [(math.cos(a - .12) * .27, -.065, math.sin(a - .12) * .27), (math.cos(a) * L, -.065, math.sin(a) * L),
               (math.cos(a + .12) * .27, -.065, math.sin(a + .12) * .27), (math.cos(a) * .27, -.16, math.sin(a) * .27)]
        malla(pts, [(0, 1, 3), (1, 2, 3)], o2 if i % 2 else o1, g, suave=False)
    bola(o1, g, (0, -.05, 0), (.36, .12, .36))
    g.scale = (r,) * 3
    return g


# ---------------------------------------------------------------- letras, luces, cámara
def letras(t, alto, frente, lado, padre=None, loc=(0, 0, 0), rot=(0, 0, 0), prof=.25, bisel=.03, fuente="Anton.ttf", sep=1.0, borde=None):
    """Letras 3D. borde = (material, grosor): una segunda capa atrás, más gorda."""
    fo = bpy.data.fonts.load(os.path.join(FUENTES, fuente), check_existing=True); out = []
    for k, (m1, m2, off, pr, y) in enumerate([(frente, lado, 0, prof, 0)] + ([(borde[0], borde[0], borde[1], prof * .8, prof * .75)] if borde else [])):
        cu = bpy.data.curves.new("l", "FONT"); cu.body = t; cu.font = fo; cu.size = alto; cu.align_x = "CENTER"; cu.align_y = "CENTER"
        cu.extrude = pr / 2; cu.bevel_depth = bisel; cu.bevel_resolution = 4; cu.offset = off; cu.space_character = sep; cu.resolution_u = 8
        o = bpy.data.objects.new("l", cu); bpy.context.scene.collection.objects.link(o)
        dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        me.materials.clear(); me.materials.append(m1); me.materials.append(m2)
        for p in me.polygons: p.material_index = 0 if p.normal.z > .95 else 1; p.use_smooth = False
        o = bpy.data.objects.new("l", me); bpy.context.scene.collection.objects.link(o); o.parent = padre
        o.matrix_local = Matrix.Translation(Vector(loc) + Vector((0, y, 0))) @ Euler([R(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Rotation(R(90), 4, "X")
        out.append(o)
    return out


def luz(loc, a, potencia, tam=2, color="FFFFFF"):
    l = bpy.data.lights.new("l", "AREA"); l.energy = potencia; l.size = tam; l.color = lin(color)[:3]
    o = bpy.data.objects.new("l", l); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False
    return o


def camara(loc, a, lente=70, foco=None, f=2.8):
    c = bpy.data.cameras.new("c"); c.lens = lente; o = bpy.data.objects.new("c", c); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if foco: c.dof.use_dof = True; c.dof.focus_distance = foco; c.dof.aperture_fstop = f
    bpy.context.scene.camera = o
    return o


def fondo(c1, c2, y=6, z=0, radio=5, rayos=None, tam=60):
    """Pared con luz al medio (c1) que cae a c2; rayos=(cantidad, fuerza) suma un sol de rayos."""
    m = bpy.data.materials.new("fondo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); le = N("ShaderNodeVectorMath"); le.operation = "LENGTH"; L(tc.outputs["Object"], le.inputs[0])
    mr = N("ShaderNodeMapRange"); mr.inputs[2].default_value = radio; mr.interpolation_type = "SMOOTHSTEP"; L(le.outputs["Value"], mr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[6].default_value = lin(c1); mx.inputs[7].default_value = lin(c2); L(mr.outputs[0], mx.inputs[0])
    sal = mx.outputs[2]
    if rayos:
        se = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], se.inputs[0]); at = N("ShaderNodeMath"); at.operation = "ARCTAN2"; L(se.outputs[0], at.inputs[0]); L(se.outputs[1], at.inputs[1])
        mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; mu.inputs[1].default_value = rayos[0]; L(at.outputs[0], mu.inputs[0])
        si = N("ShaderNodeMath"); si.operation = "SINE"; L(mu.outputs[0], si.inputs[0])
        r = N("ShaderNodeMapRange"); r.inputs[1].default_value = -.06; r.inputs[2].default_value = .06; r.inputs[3].default_value = 1; r.inputs[4].default_value = 1 + rayos[1]; L(si.outputs[0], r.inputs[0])
        vm = N("ShaderNodeVectorMath"); vm.operation = "SCALE"; L(sal, vm.inputs[0]); L(r.outputs[0], vm.inputs[3]); sal = vm.outputs[0]
    e = N("ShaderNodeEmission"); L(sal, e.inputs[0]); o = N("ShaderNodeOutputMaterial"); L(e.outputs[0], o.inputs[0])
    t = tam; q = malla([(-t, -t, 0), (t, -t, 0), (t, t, 0), (-t, t, 0)], [(0, 1, 2, 3)], m, None, (0, y, z), (90, 0, 0), suave=False)
    q.visible_diffuse = q.visible_glossy = False; return q


def sacar(ruta):
    bpy.context.scene.render.filepath = ruta; bpy.ops.render.render(write_still=True)
