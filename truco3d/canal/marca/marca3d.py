"""Escena 3D de marca "Proyecto Truco" (Blender, pip install bpy). Uso: python3 truco3d/canal/marca/marca3d.py <modo> <salida.png> <ancho> <alto> <muestras>
modos: logo (texto + carta + discos), versus (discos + carta, sin texto), pt (monograma), banner"""
import sys, math, bpy
from mathutils import Vector
MODO, OUT, W, H, S = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
import os
AQUI = os.path.dirname(os.path.abspath(__file__))
CARTAS = os.path.join(AQUI, "..", "..", "cartas") + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; col = sc.collection
FONT = bpy.data.fonts.load(os.path.join(AQUI, "fuentes", "Anton.ttf"))
FONT2 = bpy.data.fonts.load(os.path.join(AQUI, "fuentes", "ArchivoBlack.ttf"))

def srgb(c):
    return tuple(((x / 255) ** 2.2) for x in c) + (1,)

def mat(n, c, rough=0.4, metal=0.0, emis=None, es=0.0, coat=0.0):
    m = bpy.data.materials.new(n); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = srgb(c)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        for k in ("Coat Weight", "Clearcoat"):
            if k in b.inputs: b.inputs[k].default_value = coat
    if emis is not None:
        for k in ("Emission Color", "Emission"):
            if k in b.inputs: b.inputs[k].default_value = srgb(emis)
        b.inputs["Emission Strength"].default_value = es
    return m

def link(o, m=None):
    col.objects.link(o)
    if m: o.data.materials.append(m)
    return o

def texto(t, size, loc, m_frente, m_lado, font=FONT, ext=0.12, bev=0.025, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new("t", "FONT"); cu.body = t; cu.font = font; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = ext; cu.bevel_depth = bev; cu.bevel_resolution = 3
    o = bpy.data.objects.new("t", cu); col.objects.link(o)
    o.data.materials.append(m_frente); o.data.materials.append(m_lado)
    # material 0 = caras, 1 = bisel/lado (Blender usa slot del bisel = 1 si existe)
    cu.materials  # noqa
    o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target="MESH")
    o = bpy.context.active_object
    for p in o.data.polygons:
        p.material_index = 0 if p.normal.z > 0.9 else 1
    o.select_set(False)
    return o

def contorno(t, size, loc, m, font=FONT, grosor=0.06, rot=(math.radians(90), 0, 0)):
    cu = bpy.data.curves.new("c", "FONT"); cu.body = t; cu.font = font; cu.size = size
    cu.align_x = "CENTER"; cu.align_y = "CENTER"; cu.extrude = 0.05; cu.offset = grosor
    o = bpy.data.objects.new("c", cu); col.objects.link(o); o.data.materials.append(m)
    o.location = loc; o.rotation_euler = rot
    return o

def carta(n, loc, rot, alto=2.4):
    img = bpy.data.images.load(CARTAS + n + ".png")
    m = bpy.data.materials.new("c" + n); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = img
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    for k in ("Coat Weight", "Clearcoat"):
        if k in b.inputs: b.inputs[k].default_value = 0.2
    b.inputs["Roughness"].default_value = 0.6
    w = alto * img.size[0] / img.size[1]
    bpy.ops.mesh.primitive_plane_add(size=1)
    o = bpy.context.active_object
    o.scale = (w, alto, 1); bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    sol = o.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.02
    bev = o.modifiers.new("b", "BEVEL"); bev.width = 0.03; bev.segments = 3; bev.affect = "VERTICES"
    o.location = loc; o.rotation_euler = rot
    return o

NAR = (232, 110, 60); VER = (30, 170, 120)
NEGRO = mat("negro", (18, 14, 12), 0.5)
BLANCO = mat("blanco", (245, 245, 245), 0.25)
GRIS = mat("gris", (200, 200, 205), 0.3, 0.6)
IRIS = mat("iris", (140, 155, 180), 0.3)

def disco(loc, color, cara, r=1.0, mira=(0, 0)):
    """Disco-personaje 3D mirando a -Y. cara: angry | smug | surprise | smile."""
    g = bpy.data.objects.new("g", None); col.objects.link(g); g.location = loc
    def add(o):
        o.parent = g; return o
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.18, vertices=96, rotation=(math.radians(90), 0, 0))
    o = add(bpy.context.active_object); o.data.materials.append(GRIS)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.04; bv.segments = 4
    bpy.ops.mesh.primitive_cylinder_add(radius=r * 0.92, depth=0.2, vertices=96, rotation=(math.radians(90), 0, 0), location=(0, -0.01, 0))
    o = add(bpy.context.active_object); o.data.materials.append(mat("d", color, 0.35, 0, coat=0.5))
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.03; bv.segments = 3
    fy = -0.11
    for s in (-1, 1):
        ex, ez, er = s * r * 0.3, r * 0.2, r * 0.17
        bpy.ops.mesh.primitive_uv_sphere_add(radius=er, location=(ex, fy, ez), segments=48, ring_count=24)
        o = add(bpy.context.active_object); o.scale = (1, 0.35, 1); o.data.materials.append(BLANCO)
        bpy.ops.object.shade_smooth()
        px, pz = ex + mira[0] * er * 0.35, ez + mira[1] * er * 0.35
        bpy.ops.mesh.primitive_uv_sphere_add(radius=er * 0.55, location=(px, fy - er * 0.3, pz), segments=32, ring_count=16)
        o = add(bpy.context.active_object); o.scale = (1, 0.3, 1); o.data.materials.append(IRIS); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=er * 0.3, location=(px, fy - er * 0.45, pz), segments=32, ring_count=16)
        o = add(bpy.context.active_object); o.scale = (1, 0.3, 1); o.data.materials.append(NEGRO); bpy.ops.object.shade_smooth()
        ang = -{"angry": 24, "smug": (-14 if s > 0 else 10), "surprise": -8, "smile": 0}[cara] * s
        bz = ez + er * (1.75 if cara == "surprise" else 1.45)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(ex, fy - 0.03, bz), rotation=(0, math.radians(ang), 0))
        o = add(bpy.context.active_object); o.scale = (er * 2.3, 0.06, er * 0.36); o.data.materials.append(NEGRO)
        bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.02; bv.segments = 3
    mz = -r * 0.22
    if cara == "surprise":
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r * 0.15, location=(0, fy, mz))
        o = add(bpy.context.active_object); o.scale = (1, 0.3, 1.2); o.data.materials.append(mat("boca", (70, 20, 15), 0.5))
    elif cara in ("smile", "smug"):
        import bmesh
        cx0 = r * (0.06 if cara == "smug" else 0)
        bpy.ops.mesh.primitive_torus_add(major_radius=r * 0.24, minor_radius=r * 0.04, location=(0, 0, 0), rotation=(math.radians(90), 0, 0))
        o = bpy.context.active_object
        bpy.ops.object.transform_apply(rotation=True)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > -r * 0.06], context="VERTS")
        bm.to_mesh(o.data); bm.free()
        o.location = (cx0, fy - 0.02, mz + r * 0.12)
        if cara == "smug":
            o.rotation_euler[1] = math.radians(14)
        add(o); o.data.materials.append(NEGRO)
    else:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, fy - 0.03, mz))
        o = add(bpy.context.active_object); o.scale = (r * 0.42, 0.05, r * 0.07); o.data.materials.append(NEGRO)
        bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.02; bv.segments = 3
    return g

def luz(tipo, loc, energia, color=(255, 255, 255), size=1.0, mira=(0, 0, 0)):
    ld = bpy.data.lights.new("l", tipo); ld.energy = energia; ld.color = tuple(x / 255 for x in color)
    if tipo == "AREA": ld.size = size
    o = bpy.data.objects.new("l", ld); col.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def camara(loc, mira, lens):
    cd = bpy.data.cameras.new("cam"); cam = bpy.data.objects.new("cam", cd); col.objects.link(cam); sc.camera = cam
    cam.location = loc; cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lens
    return cam

def fondo(c_top=(40, 26, 18), fuerza=1.0):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = srgb(c_top); bg.inputs[1].default_value = fuerza

def pared(color=(60, 40, 30)):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 6, 0), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.materials.append(mat("pared", color, 0.9))

def glow_pared(x=4.0, e=6000):
    luz("SPOT", (-x, 0, 5), e, NAR, mira=(-x * 0.9, 6, 0)).data.spot_size = math.radians(70)
    luz("SPOT", (x, 0, 5), e, VER, mira=(x * 0.9, 6, 0)).data.spot_size = math.radians(70)
    luz("SPOT", (0, 0, 6), e * 0.8, (255, 200, 120), mira=(0, 6, 1)).data.spot_size = math.radians(45)

def chispas(n, caja, color, seed=1, size=0.022):
    import random; random.seed(seed)
    m = mat("chispa", color, 0.5, emis=color, es=12)
    for i in range(n):
        x = random.uniform(caja[0], caja[1]); y = random.uniform(caja[2], caja[3]); z = random.uniform(caja[4], caja[5])
        bpy.ops.mesh.primitive_ico_sphere_add(radius=size * random.uniform(0.5, 1.4), location=(x, y, z), subdivisions=1)
        bpy.context.active_object.data.materials.append(m)

CREMA = mat("crema", (250, 238, 210), 0.3, 0.0, emis=(255, 240, 210), es=0.15, coat=1.0)
ORO = mat("oro", (255, 180, 30), 0.18, 1.0)
OSCURO = mat("oscuro", (25, 16, 12), 0.4, 0.2)
AMAR = mat("amar", (255, 165, 0), 0.4, 0.0)

def logo3d(cx=0.0, cz=0.0, esc=1.0):
    t = texto("TRUCO", 2.6 * esc, (cx, -0.6, cz - 0.15 * esc), CREMA, ORO, ext=0.22 * esc, bev=0.03 * esc)
    contorno("TRUCO", 2.6 * esc, (cx, -0.48, cz - 0.15 * esc), OSCURO, grosor=0.07 * esc)
    # pastilla PROYECTO arriba
    texto("PROYECTO", 0.78 * esc, (cx, -0.75, cz + 1.45 * esc), mat("negro2", (12, 8, 6), 0.95), mat("negro3", (12, 8, 6), 0.95), font=FONT2, ext=0.05 * esc, bev=0.006 * esc)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(cx, -0.62, cz + 1.45 * esc))
    o = bpy.context.active_object; o.scale = (4.6 * esc, 0.12, 0.95 * esc); o.data.materials.append(AMAR)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = 0.45 * esc; bv.segments = 8
    return t

if MODO == "logo":
    fondo((30, 20, 14), 0.6); pared()
    carta("1e", (0, 1.4, 0.6), (math.radians(90), math.radians(-14), 0), alto=4.6)
    disco((-1.6, 0.6, -1.95), NAR, "angry", r=1.0, mira=(0.5, 0))
    disco((1.6, 0.6, -1.95), VER, "smug", r=1.0, mira=(-0.5, 0))
    logo3d(0, 0.35, 1.0)
    chispas(60, (-4, 4, -1.5, 1.0, -3, 3.5), (255, 200, 80), 3)
    luz("AREA", (0, -6, 4), 1500, (255, 240, 220), 4, (0, 0, 0))
    luz("AREA", (-6, -2, 1), 900, NAR, 3, (0, 0, 0)); luz("AREA", (6, -2, 1), 900, VER, 3, (0, 0, 0))
    luz("SPOT", (0, 3, 6), 1200, (255, 220, 150), mira=(0, 1, 0))
    glow_pared(); camara((0, -12, 0.1), (0, 0, -0.2), 55)
elif MODO == "versus":
    fondo((30, 20, 14), 0.6); pared()
    carta("1e", (0, 1.0, 1.3), (math.radians(90), math.radians(10), 0), alto=3.6)
    disco((-1.45, -0.2, -0.6), NAR, "angry", r=1.5, mira=(0.6, 0))
    disco((1.45, -0.2, -0.6), VER, "smug", r=1.5, mira=(-0.6, 0))
    chispas(50, (-3, 3, -1.5, 1.0, -2.5, 3), (255, 200, 80), 5)
    luz("AREA", (0, -6, 4), 1400, (255, 240, 220), 4, (0, 0, 0))
    luz("AREA", (-6, -1, 1), 1200, NAR, 3, (0, 0, 0)); luz("AREA", (6, -1, 1), 1200, VER, 3, (0, 0, 0))
    luz("SPOT", (0, 3, 6), 1200, (255, 220, 150), mira=(0, 1, 0))
    glow_pared(); camara((0, -10.5, 0.3), (0, 0, 0.1), 55)
elif MODO == "pt":
    fondo((30, 20, 14), 0.6); pared()
    carta("1e", (0, 1.0, 0), (math.radians(90), math.radians(-12), 0), alto=5.4)
    texto("P", 3.6, (-0.95, -0.4, -0.1), mat("pn", NAR, 0.25, 0.3, coat=0.8), OSCURO, ext=0.3, bev=0.04)
    texto("T", 3.6, (0.95, -0.4, -0.1), mat("tv", VER, 0.25, 0.3, coat=0.8), OSCURO, ext=0.3, bev=0.04)
    contorno("P", 3.6, (-0.95, -0.25, -0.1), OSCURO, grosor=0.09); contorno("T", 3.6, (0.95, -0.25, -0.1), OSCURO, grosor=0.09)
    chispas(50, (-3.5, 3.5, -1.5, 1.0, -3, 3), (255, 200, 80), 7)
    luz("AREA", (0, -6, 4), 1500, (255, 240, 220), 4, (0, 0, 0))
    luz("AREA", (-6, -2, 1), 900, NAR, 3, (0, 0, 0)); luz("AREA", (6, -2, 1), 900, VER, 3, (0, 0, 0))
    luz("SPOT", (0, 3, 6), 1200, (255, 220, 150), mira=(0, 1, 0))
    glow_pared(); camara((0, -10.5, 0.2), (0, 0, 0), 55)
elif MODO == "logosolo":
    logo3d(0, 0, 1.0)
    luz("AREA", (0, -6, 4), 1500, (255, 240, 220), 4, (0, 0, 0))
    luz("AREA", (-6, -2, 1), 700, NAR, 3, (0, 0, 0)); luz("AREA", (6, -2, 1), 700, VER, 3, (0, 0, 0))
    fondo((60, 45, 35), 0.8); sc.render.film_transparent = True
    camara((0, -12, 0.1), (0, 0, 0.35), 60)
elif MODO == "torneo":
    fondo((30, 20, 14), 0.5); pared()
    for n, x, z, ry, rz in (("1e", -7.0, 1.6, -25, 8), ("7e", 7.0, 1.5, 22, -6), ("3o", -7.4, -1.5, 15, -10), ("1b", 7.6, -1.4, -18, 12)):
        carta(n, (x, 1.5, z), (math.radians(90 + 10), math.radians(ry), math.radians(rz)), alto=2.6)
    for x, c, cara, m in ((-3.55, NAR, "angry", 0.6), (-2.25, VER, "smug", 0.6), (2.25, (70, 110, 230), "surprise", -0.6), (3.55, (60, 60, 68), "angry", -0.6)):
        disco((x, 0.3, -0.25), c, cara, r=0.6, mira=(m, 0))
    logo3d(0, -0.15, 0.6)
    chispas(120, (-11, 11, -1.5, 1.5, -2.6, 2.6), (255, 200, 80), 11)
    luz("AREA", (0, -8, 4), 2200, (255, 240, 220), 6, (0, 0, 0))
    luz("AREA", (-9, -2, 1), 1500, NAR, 4, (-4, 0, 0)); luz("AREA", (9, -2, 1), 1500, (70, 110, 230), 4, (4, 0, 0))
    luz("SPOT", (0, 3, 7), 1500, (255, 220, 150), mira=(0, 1, 0))
    glow_pared(6.0, 9000); camara((0, -16, 0.0), (0, 0, 0), 42)
elif MODO == "banner":
    fondo((30, 20, 14), 0.5); pared()
    for n, x, z, ry, rz in (("1e", -6.2, 0.9, -25, 8), ("7e", 6.3, 0.8, 22, -6), ("3o", -8.6, -0.6, 15, -10), ("1b", 8.8, -0.5, -18, 12)):
        carta(n, (x, 1.5, z), (math.radians(90 + 10), math.radians(ry), math.radians(rz)), alto=2.6)
    disco((-3.15, 0.0, -0.05), NAR, "angry", r=0.95, mira=(0.6, 0))
    disco((3.15, 0.0, -0.05), VER, "smug", r=0.95, mira=(-0.6, 0))
    logo3d(0, -0.15, 0.62)
    chispas(120, (-11, 11, -1.5, 1.5, -2.6, 2.6), (255, 200, 80), 9)
    luz("AREA", (0, -8, 4), 2200, (255, 240, 220), 6, (0, 0, 0))
    luz("AREA", (-9, -2, 1), 1500, NAR, 4, (-4, 0, 0)); luz("AREA", (9, -2, 1), 1500, VER, 4, (4, 0, 0))
    luz("SPOT", (0, 3, 7), 3000, (255, 220, 150), mira=(0, 1, 0))
    glow_pared(6.0, 9000); camara((0, -16, 0.0), (0, 0, 0), 42)

r = sc.render; r.engine = "CYCLES"; r.resolution_x, r.resolution_y = W, H
cy = sc.cycles; cy.device = "CPU"; cy.samples = S; cy.use_adaptive_sampling = True; cy.use_denoising = True
cy.max_bounces = 6
VT = __import__("os").environ.get("VT", "Standard")
sc.view_settings.view_transform = VT
if VT == "Standard":
    sc.view_settings.look = "Medium High Contrast"; sc.view_settings.exposure = -0.45
else:
    sc.view_settings.look = "AgX - Punchy"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA" if r.film_transparent else "RGB"; r.filepath = OUT
bpy.ops.render.render(write_still=True)
print("OK", OUT)
