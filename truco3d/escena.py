"""Mesa de truco 3D por código. Renderiza una lista de trabajos en una sola sesión.

Uso: python3 escena_truco.py trabajos.json carpeta_cartas [ancho alto muestras]
trabajo = {"out": "x.png", "cam": "WIDE|MESA|CU_claude|CU_gpt", "jugadas": ["4c", "12c", ...],
           "repartido": true, "boca": {"claude": 0|1, "gpt": 0|1}, "ceja": {"claude": 0|1, ...},
           "vuelo": {"carta": "4c", "t": 0..1}, "reparto_t": 0..1}
"""
import sys, json, math, random
import bpy
from mathutils import Vector

TRAB = json.load(open(sys.argv[1]))
CARTAS = sys.argv[2]
W = int(sys.argv[3]) if len(sys.argv) > 3 else 540
H = int(sys.argv[4]) if len(sys.argv) > 4 else 960
MUESTRAS = int(sys.argv[5]) if len(sys.argv) > 5 else 16
import os
G = json.load(open(os.environ["GUION"]))
MANOS = G["manos"]
random.seed(3)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
col = sc.collection
FUENTE = bpy.data.fonts.load("/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf")

def entrada(n, ident):
    for s in n.inputs:
        if s.identifier == ident or s.name == ident:
            return s
    raise KeyError(ident)

def mat(nombre, color, rug=0.5, metal=0.0, emis=None, trans=0.0, alpha=1.0):
    m = bpy.data.materials.new(nombre)
    b = m.node_tree.nodes["Principled BSDF"]
    entrada(b, "Base Color").default_value = (*color, 1)
    entrada(b, "Roughness").default_value = rug
    entrada(b, "Metallic").default_value = metal
    if trans:
        entrada(b, "Transmission Weight").default_value = trans
    if emis:
        entrada(b, "Emission Color").default_value = (*emis[0], 1)
        entrada(b, "Emission Strength").default_value = emis[1]
    return m

def mat_textura(nombre, png):
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(png)
    nt.links.new(tex.outputs["Color"], entrada(b, "Base Color"))
    nt.links.new(tex.outputs["Alpha"], entrada(b, "Alpha"))
    entrada(b, "Roughness").default_value = 0.45
    return m

def mat_madera(nombre, c1, c2, escala=6.0, anillos=True):
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    entrada(b, "Roughness").default_value = 0.35
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    onda = nt.nodes.new("ShaderNodeTexWave")
    onda.wave_type = "RINGS" if anillos else "BANDS"
    entrada(onda, "Scale").default_value = escala
    entrada(onda, "Distortion").default_value = 8
    entrada(onda, "Detail").default_value = 4
    nt.links.new(geo.outputs["Position"], entrada(onda, "Vector"))
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].color = (*c1, 1)
    rampa.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(onda.outputs["Fac"], rampa.inputs[0])
    nt.links.new(rampa.outputs[0], entrada(b, "Base Color"))
    return m

def caja(loc, dim, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    o.data.materials.append(m)
    return o

def cil(loc, r, h, m, rot=(0, 0, 0), v=48, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=v, radius=r, depth=h, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=v, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.data.materials.append(m)
    bpy.ops.object.shade_smooth()
    return o

def texto(cuerpo, loc, rot, size, m):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.font, cu.size, cu.align_x, cu.align_y = cuerpo, FUENTE, size, "CENTER", "CENTER"
    cu.extrude = 0.006
    o = bpy.data.objects.new("t", cu)
    col.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    o.data.materials.append(m)
    return o

# ---------------------------------------------------------------- sala
M_PISO = mat_madera("piso", (0.05, 0.025, 0.012), (0.11, 0.06, 0.03), 2.0, anillos=False)
M_PARED = mat("pared", (0.06, 0.035, 0.025), 0.8)
bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.active_object.data.materials.append(M_PISO)
caja((0, 4.0, 3), (14, 0.2, 6), M_PARED)
caja((-4.5, 0, 3), (0.2, 14, 6), M_PARED)
caja((4.5, 0, 3), (0.2, 14, 6), M_PARED)
# repisa con botellas al fondo, apenas iluminada
M_VIDRIO_V = mat("vidrio_verde", (0.05, 0.25, 0.08), 0.1, trans=0.6)
M_VIDRIO_A = mat("vidrio_ambar", (0.35, 0.15, 0.03), 0.1, trans=0.6)
caja((0, 3.8, 1.9), (5, 0.4, 0.06), mat_madera("repisa", (0.12, 0.06, 0.03), (0.2, 0.1, 0.05)))
for i in range(11):
    x = -2.3 + i * 0.46 + random.uniform(-0.05, 0.05)
    h = random.uniform(0.35, 0.55)
    cil((x, 3.75, 1.93 + h / 2), 0.07, h, M_VIDRIO_V if i % 3 else M_VIDRIO_A, v=16)
# mesas del fondo con gente (siluetas) y una tele
M_GENTE = mat("gente", (0.05, 0.04, 0.035), 0.8)
M_TELE = mat("tele", (0.1, 0.2, 0.4), 0.3, emis=((0.25, 0.45, 1.0), 0.9))
for gx, gy in ((-2.6, 2.4), (-1.9, 2.9), (2.4, 2.5), (3.0, 2.0), (1.6, 3.1)):
    cil((gx, gy, 0.55), 0.17, 1.1, M_GENTE, v=16)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.13, location=(gx, gy, 1.25))
    bpy.context.active_object.data.materials.append(M_GENTE)
cil((-2.25, 2.65, 0.72), 0.45, 0.04, M_GENTE, v=32)
cil((2.7, 2.3, 0.72), 0.45, 0.04, M_GENTE, v=32)
caja((2.6, 3.85, 2.6), (1.3, 0.06, 0.75), M_TELE)
caja((2.6, 3.88, 2.6), (1.4, 0.04, 0.85), M_PANTALLA if "M_PANTALLA" in dir() else M_PARED)
# cartel de neón cálido en la pared
M_NEON = mat("neon", (1, 0.4, 0.2), 0.5, emis=((1.0, 0.35, 0.15), 6))
t = texto("TRUCO", (0, 3.88, 3.3), (math.radians(90), 0, 0), 0.6, M_NEON)

# ---------------------------------------------------------------- mesa
M_MESA = mat_madera("mesa", (0.32, 0.12, 0.04), (0.55, 0.25, 0.08), 9.0)
M_PATA = mat("pata", (0.08, 0.04, 0.02), 0.4)
cil((0, 0, 0.74), 1.15, 0.06, M_MESA, v=96)
cil((0, 0, 0.37), 0.08, 0.7, M_PATA, v=24)
cil((0, 0, 0.03), 0.45, 0.06, M_PATA, v=32)
# cervezas y botella
M_CERVEZA = mat("cerveza", (0.85, 0.45, 0.05), 0.05, trans=0.5, emis=((0.9, 0.5, 0.1), 0.15))
M_ESPUMA = mat("espuma", (0.95, 0.93, 0.85), 0.8)
for x in (-0.55, 0.55):
    cil((x, 0.62, 0.77 + 0.13), 0.075, 0.26, M_CERVEZA, v=24)
    cil((x, 0.62, 0.77 + 0.27), 0.077, 0.03, M_ESPUMA, v=24)
cil((0.12, 0.78, 0.77 + 0.22), 0.07, 0.44, M_VIDRIO_A, v=24)
cil((0.12, 0.78, 0.77 + 0.5), 0.07, 0.12, M_VIDRIO_A, v=24, r2=0.025)
# lámpara colgante
M_PANTALLA = mat("pantalla", (0.05, 0.05, 0.05), 0.4, metal=0.6)
M_FOCO = mat("foco", (1, 0.8, 0.5), 0.3, emis=((1.0, 0.72, 0.4), 30))
cil((0, 0, 2.35), 0.42, 0.32, M_PANTALLA, v=48, r2=0.08)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.09, location=(0, 0, 2.17))
bpy.context.active_object.data.materials.append(M_FOCO)
# (sin cable: tapaba el cartel)

# ---------------------------------------------------------------- sillas y jugadores (discos con cara)
M_SILLA = mat_madera("silla", (0.15, 0.07, 0.03), (0.26, 0.13, 0.05), 5.0, anillos=False)
JUG = {"claude": {"x": -1.32, "color": (0.85, 0.24, 0.07), "aro": (0.98, 0.85, 0.75), "nombre": "CLAUDE"},
       "gpt": {"x": 1.32, "color": (0.02, 0.42, 0.28), "aro": (0.85, 1.0, 0.9), "nombre": "GPT"}}
CARAS = {}
for k, j in JUG.items():
    x = j["x"]
    s = 1 if x > 0 else -1
    caja((x, 0.0, 0.48), (0.55, 0.55, 0.06), M_SILLA)
    for dx in (-0.23, 0.23):
        for dy in (-0.23, 0.23):
            caja((x + dx, dy, 0.24), (0.05, 0.05, 0.48), M_SILLA)
    caja((x + s * 0.27, 0.0, 0.85), (0.05, 0.55, 0.7), M_SILLA)
    # disco: mira hacia el centro de la mesa, girado hacia la cámara
    yaw = math.radians(90 * s - 38 * s)
    grupo = bpy.data.objects.new("jug_" + k, None)
    col.objects.link(grupo)
    grupo.location = (x, 0.05, 1.18)
    grupo.rotation_euler = (math.radians(90), 0, yaw + math.radians(180) * (s < 0) * 0)
    M_D = mat("disco_" + k, j["color"], 0.35, emis=(j["color"], 0.35))
    M_A = mat("aro_" + k, j["aro"], 0.3, emis=(j["aro"], 0.4))
    M_BLANCO = mat("ojo_" + k, (0.97, 0.97, 0.97), 0.3)
    M_NEGRO = mat("pupila_" + k, (0.01, 0.01, 0.01), 0.3)
    M_BOCA = mat("boca_" + k, (0.12, 0.02, 0.02), 0.5)
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.44, depth=0.06)
    o = bpy.context.active_object; o.data.materials.append(M_D); partes.append(o)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.44, minor_radius=0.025, major_segments=64)
    o = bpy.context.active_object; o.data.materials.append(M_A); partes.append(o)
    ojos, cejas = [], []
    for ex in (-0.13, 0.13):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.075, location=(ex, 0.08, 0.04))
        o = bpy.context.active_object; o.scale = (1, 1.25, 0.35); o.data.materials.append(M_BLANCO); partes.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035, location=(ex + 0.015, 0.075, 0.065))
        o = bpy.context.active_object; o.scale = (1, 1, 0.4); o.data.materials.append(M_NEGRO); partes.append(o)
        o["base"] = (ex + 0.015, 0.075, 0.065); ojos.append(o)
        bpy.ops.mesh.primitive_cube_add(location=(ex, 0.2, 0.045))
        o = bpy.context.active_object; o.scale = (0.08, 0.016, 0.01); o.data.materials.append(M_NEGRO); partes.append(o)
        o["ceja_x"] = ex
        cejas.append(o)
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.12, 0.04))
    cerrada = bpy.context.active_object; cerrada.scale = (0.12, 0.014, 0.01); cerrada.data.materials.append(M_BOCA); partes.append(cerrada)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0, -0.13, 0.04))
    abierta = bpy.context.active_object; abierta.scale = (1.15, 0.75, 0.25); abierta.data.materials.append(M_BOCA); partes.append(abierta)
    # sonrisa (medio aro), boca en O y gotas de sudor
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.016, location=(0, -0.08, 0.04), major_segments=32, minor_segments=8)
    sonrisa = bpy.context.active_object; sonrisa.data.materials.append(M_BOCA); partes.append(sonrisa)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in sonrisa.data.vertices:
        v.select = v.co.y > -0.02
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_torus_add(major_radius=0.06, minor_radius=0.022, location=(0, -0.14, 0.045), major_segments=32, minor_segments=8)
    bocao = bpy.context.active_object; bocao.scale = (0.9, 1.2, 1); bocao.data.materials.append(M_BOCA); partes.append(bocao)
    M_SUDOR = mat("sudor_" + k, (0.15, 0.45, 1.0), 0.05, emis=((0.2, 0.5, 1.0), 1.2))
    gotas = []
    for gx, gy, gs in ((0.3, 0.2, 1.0), (0.36, 0.05, 0.75), (-0.32, 0.16, 0.85)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05 * gs, location=(gx, gy, 0.06))
        o = bpy.context.active_object; o.scale = (0.75, 1.15, 0.5); o.data.materials.append(M_SUDOR); partes.append(o); gotas.append(o)
    t = texto(j["nombre"], (0, -0.3, 0.035), (0, 0, 0), 0.085 if k == "claude" else 0.11, M_A)
    partes.append(t)
    for p in partes:
        p.parent = grupo
        if p.type == "MESH":
            pass
    # cada parte se arma en el plano XY del disco (cara hacia +Z local) -> el grupo la para
    grupo.rotation_euler = (math.radians(90), 0, math.radians(-37 * s))
    CARAS[k] = {"cerrada": cerrada, "abierta": abierta, "cejas": cejas, "grupo": grupo, "ojos": ojos,
                "sonrisa": sonrisa, "bocao": bocao, "gotas": gotas, "z0": grupo.location.z}

# ---------------------------------------------------------------- cartas
CW, CH = 0.24, 0.37
mats = {}
def carta_obj(nombre):
    if nombre not in mats:
        mats[nombre] = mat_textura("c_" + nombre, f"{CARTAS}/{nombre}.png")
    if "dorso" not in mats:
        mats["dorso"] = mat_textura("c_dorso", f"{CARTAS}/dorso.png")
    g = bpy.data.objects.new("carta_" + nombre, None)
    col.objects.link(g)
    if "canto" not in mats:
        mats["canto"] = mat("canto", (0.93, 0.92, 0.88), 0.4)
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
    alma = bpy.context.active_object
    alma.scale = (CW * 0.47, CH * 0.47, 0.0026)
    alma.data.materials.append(mats["canto"])
    bev = alma.modifiers.new("b", "BEVEL"); bev.width = 0.012; bev.segments = 3
    alma.parent = g
    for cara, z, rx in ((nombre, 0.0029, 0), ("dorso", -0.0029, math.pi)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z), rotation=(rx, 0, 0))
        p = bpy.context.active_object
        p.scale = (CW, CH, 1)
        p.data.materials.append(mats[cara])
        p.parent = g
    return g

MESA_Z = 0.775
CARTA = {}
for k in ("claude", "gpt"):
    for n in MANOS[k]:
        CARTA[n] = (k, carta_obj(n))
mazo = []
for i in range(8):
    o = carta_obj("dorso")
    o.location = (0.0, -0.55, MESA_Z + 0.004 * i)
    o.rotation_euler = (math.pi, 0, math.radians(12))
    mazo.append(o)

def lugar_jugada(k, i):
    s = -1 if k == "claude" else 1
    return Vector((s * 0.3, 0.32 - 0.3 * i, MESA_Z + 0.004 + 0.002 * i)), math.radians(s * 8 + (i - 1) * 6)

def lugar_mano(k, idx):
    s = -1 if k == "claude" else 1
    return Vector((s * 0.78, -0.1 + 0.05 * idx, MESA_Z + 0.003 + 0.004 * idx)), math.radians(s * 20 + idx * 9)

def poner(o, pos, yaw, boca_arriba=True):
    o.location = pos
    o.rotation_euler = (0 if boca_arriba else math.pi, 0, yaw)

# ---------------------------------------------------------------- luces y mundo
w = bpy.data.worlds.new("w")
sc.world = w
w.node_tree.nodes["Background"].inputs[0].default_value = (0.004, 0.003, 0.002, 1)
ls = bpy.data.lights.new("lampara", "SPOT")
ls.energy, ls.color, ls.spot_size, ls.spot_blend, ls.shadow_soft_size = 430, (1.0, 0.72, 0.42), math.radians(95), 0.8, 0.35
o = bpy.data.objects.new("lampara", ls); col.objects.link(o); o.location = (0, 0, 2.15)
lr = bpy.data.lights.new("relleno", "AREA")
lr.energy, lr.color, lr.size = 120, (0.5, 0.6, 1.0), 4
o = bpy.data.objects.new("relleno", lr); col.objects.link(o); o.location = (0, -3.5, 2.5)
o.rotation_euler = (Vector((0, 0, 0.9)) - o.location).to_track_quat("-Z", "Y").to_euler()
o.visible_glossy = False
for k, j in JUG.items():
    la = bpy.data.lights.new("rim_" + k, "POINT")
    la.energy, la.color, la.shadow_soft_size = 60, j["color"], 0.3
    o = bpy.data.objects.new("rim_" + k, la); col.objects.link(o)
    o.location = (j["x"] * 1.25, 0.8, 1.6)

# ---------------------------------------------------------------- cámaras
cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
col.objects.link(cam)
sc.camera = cam
CAMS = {
    "WIDE": ((0, -3.15, 2.15), (0, 0.15, 1.02), 17.5),
    "MESA": ((0, -0.72, 2.02), (0, 0.12, 0.78), 29),
    "CU_claude": ((0.35, -1.75, 1.28), (-1.35, 0.1, 1.02), 40),
    "MESA_BAJA": ((-0.8, -1.0, 1.22), (-0.3, -0.25, 0.78), 30),
    "CU_gpt": ((-0.35, -1.75, 1.28), (1.35, 0.1, 1.02), 40),
}
def poner_cam(nombre):
    loc, mira, lens = CAMS[nombre]
    cam.location = loc
    cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.dof.use_dof = nombre.startswith("CU") or nombre == "MESA_BAJA"
    cd.dof.focus_distance = (Vector(mira) - Vector(loc)).length
    cd.dof.aperture_fstop = 2.0

r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = W, H
r.image_settings.file_format = "PNG"
cy = sc.cycles
cy.device, cy.samples, cy.use_adaptive_sampling, cy.use_denoising = "CPU", MUESTRAS, True, True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 4, 2, 2, 4
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"

def ease(x):
    return x * x * (3 - 2 * x)

for tr in TRAB:
    jugadas = tr.get("jugadas", [])
    repartido = tr.get("repartido", False)
    rt = tr.get("reparto_t")
    # mazo: queda en la mesa
    for i, o in enumerate(mazo):
        o.location = (0.0, -0.55, MESA_Z + 0.004 * i)
    # cartas en mano (boca abajo frente a cada jugador) o jugadas
    cuenta = {"claude": 0, "gpt": 0}
    for k in ("claude", "gpt"):
        restantes = [n for n in MANOS[k] if n not in jugadas and n != tr.get("vuelo", {}).get("carta")]
        for idx, n in enumerate(restantes):
            o = CARTA[n][1]
            if repartido or rt is not None:
                pos, yaw = lugar_mano(k, idx)
                if rt is not None:
                    # reparto: cada carta sale del mazo en su turno
                    orden = MANOS[k].index(n) * 2 + (0 if k == "claude" else 1)
                    u = min(max((rt * 7 - orden) / 1.5, 0), 1)
                    if u <= 0:
                        o.location = (0, 0, -20)
                        continue
                    ini = Vector((0.0, -0.55, MESA_Z + 0.04))
                    e = ease(u)
                    pos = ini.lerp(pos, e) + Vector((0, 0, 0.25 * math.sin(math.pi * u)))
                    yaw = math.radians(12) + (yaw - math.radians(12)) * e + 6 * (1 - e)
                poner(o, pos, yaw, boca_arriba=False)
            else:
                o.location = (0, 0, -20)
    for k in ("claude", "gpt"):
        hechas = [n for n in jugadas if CARTA[n][0] == k]
        for i, n in enumerate(hechas):
            pos, yaw = lugar_jugada(k, i)
            poner(CARTA[n][1], pos, yaw)
    v = tr.get("vuelo")
    if v:
        n, u = v["carta"], v["t"]
        k = CARTA[n][0]
        i = len([x for x in jugadas if CARTA[x][0] == k])
        dest, yaw_d = lugar_jugada(k, i)
        ini, yaw_i = lugar_mano(k, 0)
        e = ease(u)
        pos = ini.lerp(dest, e) + Vector((0, 0, 0.35 * math.sin(math.pi * u)))
        o = CARTA[n][1]
        o.location = pos
        o.rotation_euler = (math.pi * (1 - e), 0, yaw_i + (yaw_d - yaw_i) * e + math.radians(200) * (1 - e) * (1 if k == "gpt" else -1))
    for k, c in CARAS.items():
        pz = tr.get("pose", {}).get(k, {})
        c["grupo"].location.z = c["z0"] + 0.25 * pz.get("salto", 0)
        for o in c["gotas"]:
            o.hide_render = not pz.get("sudor", 0)
        for o in c["ojos"]:
            bx, by, bz = o["base"]
            o.location = (bx, by - 0.03 * pz.get("mirada", 0), bz)
        sor = pz.get("sorpresa", 0)
        son = pz.get("sonrisa", 0)
        b = tr.get("boca", {}).get(k, 0)
        c["bocao"].hide_render = not sor
        c["abierta"].hide_render = not (b and not sor)
        c["sonrisa"].hide_render = not (son and not b and not sor)
        c["cerrada"].hide_render = bool(b or sor or son)
        ce = pz.get("ceja", 0)
        for o in c["cejas"]:
            ang = math.radians(-22 if o["ceja_x"] < 0 else 22) * (1 if ce > 0 else 0)
            o.rotation_euler = (0, 0, ang)
            o.location.y = 0.2 + (0.045 if (ce < 0 or sor) else 0)
        continue
        abierta = tr.get("boca", {}).get(k, 0)
        c["abierta"].hide_render = not abierta
        c["cerrada"].hide_render = bool(abierta)
        enojo = tr.get("ceja", {}).get(k, 0)
        for o in c["cejas"]:
            o.rotation_euler = (0, 0, math.radians(-22 if o["ceja_x"] < 0 else 22) * enojo)
    poner_cam(tr["cam"])
    r.filepath = tr["out"]
    bpy.ops.render.render(write_still=True)
print("OK", len(TRAB))
