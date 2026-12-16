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


# ---------------------------------------------------------------- patio (estilo partido de truco después del asado)
SET = G.get("set", "bar")
PATIO = SET == "patio"
SANTI = G.get("estilo_video") == "santi"
DECO2 = PATIO and G.get("decorado", 2) >= 2      # 15/12: patio argentino v2 (patio_deco.py); "decorado": 1 = el viejo
DECO = None
if PATIO:
    M_BALD = bpy.data.materials.new("baldosa")
    nt = M_BALD.node_tree; b = nt.nodes["Principled BSDF"]
    br = nt.nodes.new("ShaderNodeTexBrick")
    entrada(br, "Color1").default_value = (0.42, 0.16, 0.09, 1)
    entrada(br, "Color2").default_value = (0.36, 0.13, 0.07, 1)
    entrada(br, "Mortar").default_value = (0.55, 0.5, 0.45, 1)
    entrada(br, "Scale").default_value = 1.6
    entrada(br, "Mortar Size").default_value = 0.012
    br.offset = 0.0
    pos = nt.nodes.new("ShaderNodeNewGeometry")
    nt.links.new(pos.outputs["Position"], entrada(br, "Vector"))
    entrada(br, "Brick Width").default_value = 0.4
    entrada(br, "Row Height").default_value = 0.4
    entrada(br, "Scale").default_value = 1.0
    entrada(b, "Roughness").default_value = 0.7
    nt.links.new(br.outputs["Color"], entrada(b, "Base Color"))
    bpy.ops.mesh.primitive_plane_add(size=30)
    bpy.context.active_object.data.materials.append(M_BALD)
    # pared de ladrillo visto al fondo y medianera blanca a la izquierda
    def mat_ladrillo(nombre, rot):
        m = bpy.data.materials.new(nombre)
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        br = nt.nodes.new("ShaderNodeTexBrick")
        entrada(br, "Color1").default_value = (0.55, 0.2, 0.1, 1)
        entrada(br, "Color2").default_value = (0.42, 0.14, 0.07, 1)
        entrada(br, "Mortar").default_value = (0.7, 0.66, 0.6, 1)
        entrada(br, "Mortar Size").default_value = 0.012
        entrada(br, "Brick Width").default_value = 0.25
        entrada(br, "Row Height").default_value = 0.075
        entrada(br, "Scale").default_value = 1.0
        entrada(b, "Roughness").default_value = 0.85
        pos = nt.nodes.new("ShaderNodeNewGeometry")
        mp = nt.nodes.new("ShaderNodeMapping")
        entrada(mp, "Rotation").default_value = rot
        nt.links.new(pos.outputs["Position"], entrada(mp, "Vector"))
        nt.links.new(mp.outputs["Vector"], entrada(br, "Vector"))
        nt.links.new(br.outputs["Color"], entrada(b, "Base Color"))
        return m
    M_LAD = mat_ladrillo("ladrillo", (math.radians(-90), 0, 0))
    M_LAD_L = mat_ladrillo("ladrillo_lado", (math.radians(-90), 0, math.radians(-90)))
    caja((0, 4.2, 1.4), (14, 0.25, 2.8), M_LAD)
    M_MED = mat("medianera", (0.82, 0.8, 0.74), 0.9)
    if SANTI:
        # 16/12 estilo Santi: tapiales bajos a los costados para que en primera persona se vea el cielo
        caja((-4.6, 0, 0.7), (0.25, 14, 1.4), M_MED)
        caja((4.6, 0, 0.7), (0.25, 14, 1.4), M_LAD_L)
    else:
        caja((-4.6, 0, 1.6), (0.25, 14, 3.2), M_MED)
        caja((4.6, 0, 1.4), (0.25, 14, 2.8), M_LAD_L)
    if not DECO2:
        # parrilla de material con la chimenea, a la derecha del fondo
        caja((0.0, 3.7, 0.45), (2.0, 0.8, 0.9), M_LAD)
        caja((0.0, 3.9, 1.65), (2.0, 0.45, 1.5), M_LAD)
        caja((0.0, 3.95, 2.9), (0.6, 0.35, 1.2), M_LAD)
        M_FIERRO = mat("fierro", (0.03, 0.03, 0.03), 0.45, metal=0.8)
        M_BRASA = mat("brasa", (0.3, 0.05, 0.0), 0.8, emis=((1.0, 0.25, 0.04), 2.5))
        caja((0.0, 3.55, 0.92), (1.8, 0.6, 0.04), M_BRASA)
        for i in range(14):
            cil((-0.85 + i * 0.13, 3.55, 1.0), 0.008, 0.6, M_FIERRO, rot=(math.radians(90), 0, 0), v=8)
        M_CHORI = mat("chori", (0.35, 0.1, 0.05), 0.45)
        for i in range(4):
            cil((-0.5 + i * 0.12, 3.5, 1.03), 0.025, 0.22, M_CHORI, rot=(math.radians(90), 0, 0), v=12)
    else:
        import patio_deco
        DECO, BEBIDA = patio_deco.armar(G, os.environ["GUION"], mat, caja, cil, M_LAD)
    # limonero en maceta y una soga con ropa, para que se sienta casa
    M_TIERRA = mat("maceta", (0.45, 0.17, 0.08), 0.8)
    M_TRONCO = mat("tronco", (0.18, 0.11, 0.06), 0.9)
    M_HOJA = mat("hojas", (0.06, 0.28, 0.05), 0.7)
    M_LIMON = mat("limon", (0.85, 0.75, 0.08), 0.5)
    cil((2.9, 3.2, 0.3), 0.35, 0.6, M_TIERRA, r2=0.28)
    cil((2.9, 3.2, 1.0), 0.06, 1.0, M_TRONCO)
    for dx, dy, dz, r in ((0, 0, 1.75, 0.6), (-0.35, 0.1, 1.55, 0.45), (0.38, -0.1, 1.6, 0.45), (0.1, 0.2, 2.1, 0.4)):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(2.9 + dx, 3.2 + dy, dz))
        bpy.context.active_object.data.materials.append(M_HOJA)
    for dx, dz in ((-0.4, 1.4), (0.35, 1.5), (0.1, 1.95), (-0.15, 1.3), (0.5, 1.8)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(2.9 + dx, 2.85, dz))
        bpy.context.active_object.data.materials.append(M_LIMON)
    if not DECO2:
        M_SOGA = mat("soga", (0.8, 0.78, 0.7), 0.8)
        cil((-2.6, 3.6, 2.35), 0.006, 3.4, M_SOGA, rot=(0, math.radians(90), 0), v=6)
        for i, c in enumerate(((0.15, 0.3, 0.75), (0.9, 0.9, 0.88), (0.75, 0.1, 0.1), (0.2, 0.55, 0.3))):
            caja((-3.8 + i * 0.7, 3.6, 2.0), (0.42, 0.02, 0.62), mat(f"ropa{i}", c, 0.9))
    # mesa de plástico roja (la de cervecería) con cerveza, vasos y sifón
    M_ROJO = mat("plastico_rojo", (0.72, 0.03, 0.02), 0.35)
    caja((0, 0, 0.745), (1.9, 1.32, 0.05), M_ROJO)
    caja((0, -0.65, 0.71), (1.9, 0.03, 0.06), M_ROJO)
    caja((0, 0.65, 0.71), (1.9, 0.03, 0.06), M_ROJO)
    for dx in (-0.88, 0.88):
        for dy in (-0.58, 0.58):
            caja((dx, dy, 0.36), (0.06, 0.06, 0.72), M_ROJO)
    if not DECO2:
        M_VIDRIO_A = mat("vidrio_ambar", (0.35, 0.15, 0.03), 0.1, trans=0.6)
        M_CERVEZA = mat("cerveza", (0.85, 0.45, 0.05), 0.05, trans=0.5, emis=((0.9, 0.5, 0.1), 0.1))
        M_ESPUMA = mat("espuma", (0.95, 0.93, 0.85), 0.8)
        M_VASO = mat("vaso", (0.9, 0.9, 0.9), 0.05, trans=0.9)
        cil((0.13, 0.54, 0.77 + 0.2), 0.055, 0.4, M_VIDRIO_A, v=24)
        cil((0.13, 0.54, 0.77 + 0.45), 0.055, 0.1, M_VIDRIO_A, v=24, r2=0.02)
        for x, y in ((-0.8, 0.5), (0.8, -0.5)):
            cil((x, y, 0.77 + 0.07), 0.045, 0.14, M_CERVEZA, v=24, r2=0.052)
            cil((x, y, 0.77 + 0.15), 0.052, 0.02, M_ESPUMA, v=24)
        M_SIFON = mat("sifon", (0.1, 0.3, 0.75), 0.08, trans=0.7)
        M_CROMO = mat("cromo", (0.8, 0.8, 0.82), 0.15, metal=1.0)
        cil((-0.13, 0.54, 0.77 + 0.16), 0.06, 0.32, M_SIFON, v=24)
        cil((-0.13, 0.54, 0.77 + 0.36), 0.035, 0.08, M_CROMO, v=16)
        caja((-0.08, 0.54, 0.77 + 0.38), (0.1, 0.02, 0.02), M_CROMO)
else:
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

if DECO and SANTI:
    import marcas3d
    marcas3d.sombrilla(mat)
# ---------------------------------------------------------------- sillas y jugadores (discos con cara)
M_SILLA = mat("silla_plastico", (0.88, 0.88, 0.86), 0.4) if PATIO else mat_madera("silla", (0.15, 0.07, 0.03), (0.26, 0.13, 0.05), 5.0, anillos=False)
JUG = {"claude": {"x": -1.32, "color": (0.85, 0.24, 0.07), "aro": (0.98, 0.85, 0.75), "nombre": "CLAUDE"},
       "gpt": {"x": 1.32, "color": (0.02, 0.42, 0.28), "aro": (0.85, 1.0, 0.9), "nombre": "GPT"}}
CARAS = {}
for k, j in JUG.items():
    x = j["x"]
    s = 1 if x > 0 else -1
    if DECO and SANTI:     # 16/12: sillas rojas de Coca-Cola, como las de Santi
        import marcas3d
        marcas3d.silla_coca(mat, caja, x, s)
    elif DECO:      # patio v2: silla de lona a rayas (tipo reposera de camping)
        DECO.silla_lona(x, s, [(0.1, 0.4, 0.75), (0.95, 0.95, 0.92), (0.95, 0.75, 0.1)] if k == "claude"
                        else [(0.75, 0.12, 0.1), (0.95, 0.95, 0.92), (0.15, 0.5, 0.3)])
    else:
        caja((x, 0.0, 0.48), (0.55, 0.55, 0.06), M_SILLA)
        for dx in (-0.23, 0.23):
            for dy in (-0.23, 0.23):
                caja((x + dx, dy, 0.24), (0.05, 0.05, 0.48), M_SILLA)
        caja((x + s * 0.27, 0.0, 0.85), (0.05, 0.55, 0.7), M_SILLA)
    # disco: mira hacia el centro de la mesa, girado hacia la cámara
    yaw = math.radians(90 * s - 38 * s)
    grupo = bpy.data.objects.new("jug_" + k, None)
    col.objects.link(grupo)
    grupo.location = (x, 0.05, 1.34)
    # cuerpo: torso redondeado, cuello, brazos y manos (guantes) apoyadas en la mesa al lado de sus cartas
    M_CUERPO = mat("cuerpo_" + k, tuple(c * 0.55 for c in j["color"]), 0.5)
    M_GUANTE = mat("guante_" + k, (0.95, 0.95, 0.93), 0.4)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.34, location=(x, 0.05, 0.72))
    o = bpy.context.active_object; o.data.materials.append(M_CUERPO)
    bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=(x, 0.05, 0.89))
    o = bpy.context.active_object; o.scale = (1, 1, 0.55); o.data.materials.append(M_CUERPO); bpy.ops.object.shade_smooth()
    cil((x, 0.05, 0.98), 0.06, 0.12, M_CUERPO)
    for hy in (-0.27, 0.2):
        hombro = Vector((x - s * 0.04, 0.05 + (0.19 if hy > 0 else -0.19), 0.88))
        mano = Vector((s * 0.93, hy, 0.81))
        d = mano - hombro
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.045, depth=d.length, location=(hombro + mano) / 2)
        o = bpy.context.active_object; o.data.materials.append(M_CUERPO)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.045, location=hombro)
        bpy.context.active_object.data.materials.append(M_CUERPO)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=mano)
        o = bpy.context.active_object; o.scale = (1.2, 1, 0.7); o.data.materials.append(M_GUANTE); bpy.ops.object.shade_smooth()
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
    if SANTI:
        # 16/12 accesorios como los personajes de Santi (siempre los mismos, para reconocerlos):
        # Claude "El Calculador" = anteojos redondos y sombrero de paja; GPT "El Chamuyero" = gorra roja y bigote
        acc = []
        if k == "claude":
            M_MARCO = mat("marco_" + k, (0.03, 0.03, 0.03), 0.3, metal=0.3)
            for ex in (-0.13, 0.13):
                bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.013, location=(ex, 0.08, 0.075),
                                                 major_segments=40, minor_segments=8)
                o = bpy.context.active_object; o.data.materials.append(M_MARCO); acc.append(o)
            bpy.ops.mesh.primitive_cube_add(location=(0, 0.1, 0.075))
            o = bpy.context.active_object; o.scale = (0.03, 0.008, 0.008); o.data.materials.append(M_MARCO); acc.append(o)
            M_PAJA = mat("paja_" + k, (0.86, 0.72, 0.42), 0.8)
            M_CINTA = mat("cinta_" + k, (0.12, 0.12, 0.14), 0.5)
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.36, depth=0.02, location=(0, 0.45, 0),
                                                rotation=(math.radians(90), 0, 0))
            o = bpy.context.active_object; o.data.materials.append(M_PAJA); acc.append(o)
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.2, depth=0.18, location=(0, 0.55, 0),
                                                rotation=(math.radians(90), 0, 0))
            o = bpy.context.active_object; o.data.materials.append(M_PAJA); acc.append(o)
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.205, depth=0.045, location=(0, 0.485, 0),
                                                rotation=(math.radians(90), 0, 0))
            o = bpy.context.active_object; o.data.materials.append(M_CINTA); acc.append(o)
        else:
            M_GORRA = mat("gorra_" + k, (0.78, 0.05, 0.05), 0.55)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0, 0.4, 0), segments=32, ring_count=16)
            o = bpy.context.active_object; o.scale = (1.15, 0.62, 1.0); o.data.materials.append(M_GORRA); acc.append(o)
            bpy.ops.object.shade_smooth()
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.015, location=(0, 0.42, 0.2),
                                                rotation=(math.radians(90 - 8), 0, 0))
            o = bpy.context.active_object; o.scale = (1.1, 0.75, 1); o.data.materials.append(M_GORRA); acc.append(o)
            M_BIGOTE = mat("bigote_" + k, (0.05, 0.04, 0.03), 0.7)
            for bx in (-1, 1):
                bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(bx * 0.065, -0.045, 0.05))
                o = bpy.context.active_object; o.scale = (1.3, 0.45, 0.35)
                o.rotation_euler = (0, 0, math.radians(-14 * bx)); o.data.materials.append(M_BIGOTE); acc.append(o)
                bpy.ops.object.shade_smooth()
        partes.extend(acc)
        for p in acc:
            p.parent = grupo
    # cada parte se arma en el plano XY del disco (cara hacia +Z local) -> el grupo la para
    grupo.rotation_euler = (math.radians(90), 0, math.radians(-37 * s))
    grupo.scale = (0.8, 0.8, 0.8)
    CARAS[k] = {"cerrada": cerrada, "abierta": abierta, "cejas": cejas, "grupo": grupo, "ojos": ojos,
                "sonrisa": sonrisa, "bocao": bocao, "gotas": gotas, "z0": grupo.location.z,
                "yaw0": grupo.rotation_euler.z}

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
MAZO_Y = -0.3 if PATIO else -0.55
REPARTE = "gpt" if G.get("mano") == "claude" else "claude"
# el que reparte deja el mazo a su derecha: Claude mira a +x (su derecha es -y), GPT mira a -x (su derecha es +y)
MAZO_POS = (-0.55, -0.48) if REPARTE == "claude" else (0.55, 0.48)
MAZO_YAW = math.radians(96 if REPARTE == "claude" else 84)
CARTA = {}
for k in ("claude", "gpt"):
    for n in MANOS[k]:
        CARTA[n] = (k, carta_obj(n))
mazo = []
for i in range(8):
    o = carta_obj("dorso")
    o.location = (MAZO_POS[0], MAZO_POS[1], MESA_Z + 0.004 * i)
    o.rotation_euler = (math.pi, 0, MAZO_YAW)
    mazo.append(o)

def lugar_jugada(k, i):
    # 16/12 (Valentín): en primera persona se tienen que ver las cartas tiradas de los dos -> dos filas en el centro
    s = -1 if k == "claude" else 1
    return Vector((s * (0.13 if SANTI else 0.26), 0.24 - 0.26 * i, MESA_Z + 0.004 + 0.002 * i)), math.radians(s * 4 + (i - 1) * 3)

def lugar_mano(k, idx):
    s = -1 if k == "claude" else 1
    return Vector((s * 0.78, -0.1 + 0.05 * idx, MESA_Z + 0.003 + 0.004 * idx)), math.radians(s * 20 + idx * 9)

def poner(o, pos, yaw, boca_arriba=True):
    o.location = pos
    o.rotation_euler = (0 if boca_arriba else math.pi, 0, yaw)

# ---------------------------------------------------------------- luces y mundo
if PATIO:
    w = bpy.data.worlds.new("w")
    sc.world = w
    nt = w.node_tree
    cielo = nt.nodes.new("ShaderNodeTexSky")
    try:
        cielo.sky_type = "NISHITA"; cielo.sun_elevation = math.radians(38); cielo.sun_rotation = math.radians(200)
        cielo.sun_disc = False; cielo.air_density = 1.2
    except Exception:
        pass
    nt.links.new(cielo.outputs["Color"], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = 0.22
    if SANTI:
        # 16/12: cielo celeste de día como Santi, solo para lo que ve la cámara (la luz sigue saliendo del cielo real)
        lp = nt.nodes.new("ShaderNodeLightPath")
        bg2 = nt.nodes.new("ShaderNodeBackground")
        gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = "LINEAR"
        tc = nt.nodes.new("ShaderNodeTexCoord")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(tc.outputs["Generated"], sep.inputs[0])
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].position = 0.5; ramp.color_ramp.elements[0].color = (0.3, 0.6, 0.97, 1)
        ramp.color_ramp.elements[1].position = 0.65; ramp.color_ramp.elements[1].color = (0.1, 0.35, 0.9, 1)
        nt.links.new(sep.outputs["Z"], ramp.inputs[0])
        nt.links.new(ramp.outputs["Color"], bg2.inputs[0])
        bg2.inputs[1].default_value = 1.0
        mix = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(nt.nodes["Background"].outputs[0], mix.inputs[1])
        nt.links.new(bg2.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], nt.nodes["World Output"].inputs[0])
    sol = bpy.data.lights.new("sol", "SUN")
    sol.energy, sol.color, sol.angle = 2.6, (1.0, 0.9, 0.78), math.radians(3)
    o = bpy.data.objects.new("sol", sol); col.objects.link(o)
    o.rotation_euler = (math.radians(50), math.radians(-12), math.radians(-35))
    lr = bpy.data.lights.new("relleno", "AREA")
    lr.energy, lr.color, lr.size = 90, (0.85, 0.9, 1.0), 4
    o = bpy.data.objects.new("relleno", lr); col.objects.link(o); o.location = (0, -3.5, 2.5)
    o.rotation_euler = (Vector((0, 0, 0.9)) - o.location).to_track_quat("-Z", "Y").to_euler()
    o.visible_glossy = False
else:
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
    "CU_claude": ((0.35, -1.75, 1.28), (-1.35, 0.1, 1.1), 40),
    "MESA_BAJA": ((-0.8, -1.0, 1.22), (-0.3, -0.25, 0.78), 30),
    "CU_gpt": ((-0.35, -1.75, 1.28), (1.35, 0.1, 1.1), 40),
}
CAMS_H = {
    "WIDE": ((0, -3.7, 1.85), (0, 0.25, 1.0), 27),
    "MESA": ((0, -1.05, 2.05), (0, 0.02, 0.78), 26),
    "CU_claude": ((0.5, -1.85, 1.5), (-1.0, 0.0, 1.3), 32),
    "MESA_BAJA": ((-0.95, -1.05, 1.15), (-0.2, -0.15, 0.8), 34),
    "CU_gpt": ((-0.5, -1.85, 1.5), (1.0, 0.0, 1.3), 32),
    "POV_claude": ((-1.0, -0.42, 1.42), (1.32, 0.12, 1.26), 36),
    "POV_gpt": ((1.0, -0.42, 1.42), (-1.32, 0.12, 1.26), 36),
    # estilo Santi (15/12): primera persona, las cartas propias en la mano pegadas a la cámara, el rival de frente
    "POVS_claude": ((-1.12, 0.02, 1.5), (1.32, 0.03, 0.88), 22),     # 16/12: más alta y mirando más abajo:
    "POVS_gpt": ((1.12, 0.02, 1.5), (-1.32, 0.03, 0.88), 22),        # se ven las cartas tiradas de los DOS
}
if W > H:
    CAMS = CAMS_H
def poner_cam(nombre):
    loc, mira, lens = CAMS[nombre]
    cam.location = loc
    cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.dof.use_dof = nombre.startswith("CU") or (nombre.startswith("POV") and not nombre.startswith("POVS")) \
        or nombre == "MESA_BAJA"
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
if PATIO:
    sc.view_settings.exposure = -0.25

def ease(x):
    return x * x * (3 - 2 * x)

for tr in TRAB:
    jugadas = tr.get("jugadas", [])
    repartido = tr.get("repartido", False)
    rt = tr.get("reparto_t")
    POVS = tr["cam"][5:] if tr["cam"].startswith("POVS_") else None     # estilo Santi: de quién son los ojos
    for _k, _o in CARTA.values():
        _o.parent = None
    for k, c in CARAS.items():       # en primera persona, el rival mira a la cámara
        c["grupo"].rotation_euler.z = c["yaw0"] if not POVS or k == POVS else math.radians(-86 if k == "gpt" else 86)
    # mazo: queda en la mesa
    for i, o in enumerate(mazo):
        o.location = (MAZO_POS[0], MAZO_POS[1], MESA_Z + 0.004 * i)
    # cartas en mano (boca abajo frente a cada jugador) o jugadas
    cuenta = {"claude": 0, "gpt": 0}
    for k in ("claude", "gpt"):
        restantes = [n for n in MANOS[k] if n not in jugadas and n != tr.get("vuelo", {}).get("carta")]
        mostradas = [n for n in restantes if n in tr.get("mostradas", [])]
        for j, n in enumerate(mostradas):           # tantos en mesa: boca arriba delante del que las muestra
            s_ = -1 if k == "claude" else 1
            poner(CARTA[n][1], Vector((s_ * 0.5, 0.18 - 0.27 * j, MESA_Z + 0.004)), math.radians(s_ * 3))
        restantes = [n for n in restantes if n not in mostradas]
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
                    ini = Vector((MAZO_POS[0], MAZO_POS[1], MESA_Z + 0.04))
                    e = ease(u)
                    pos = ini.lerp(pos, e) + Vector((0, 0, 0.25 * math.sin(math.pi * u)))
                    yaw = MAZO_YAW + (yaw - MAZO_YAW) * e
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
    if POVS and repartido and SANTI:
        # 16/12 como Santi: el rival tiene sus cartas en la mano, en abanico (se ven los dorsos)
        from mathutils import Matrix
        riv = "gpt" if POVS == "claude" else "claude"
        sr = 1 if riv == "gpt" else -1
        suyas = [n for n in MANOS[riv] if n not in jugadas and n != tr.get("vuelo", {}).get("carta")
                 and n not in tr.get("mostradas", [])]
        for i, n in enumerate(suyas):
            a = i - (len(suyas) - 1) / 2
            # parada (eje largo vertical), con el frente hacia el rival y el dorso hacia la cámara, en abanico
            rot = (Matrix.Rotation(math.radians(90 * sr), 3, "Z") @ Matrix.Rotation(math.radians(72), 3, "X") @
                   Matrix.Rotation(math.radians(-a * 14), 3, "Z"))
            o = CARTA[n][1]
            o.location = (sr * 0.84 + sr * 0.004 * i, 0.24 + a * 0.05, 0.95 - abs(a) * 0.012)
            o.rotation_euler = rot.to_euler()
    if POVS and repartido:
        # las cartas que le quedan al dueño de los ojos, en abanico en la mano, pegadas a la cámara
        mias = [n for n in MANOS[POVS] if n not in jugadas and n != tr.get("vuelo", {}).get("carta")
                and n not in tr.get("mostradas", [])]
        for i, n in enumerate(mias):
            o = CARTA[n][1]
            a = i - (len(mias) - 1) / 2
            o.parent = cam
            lado = 1 if POVS == "claude" else -1      # la mano del lado contrario a las botellas
            o.location = (lado * 0.36 + a * 0.1, -0.33 + abs(a) * 0.02, -1.12 - 0.006 * i)
            o.rotation_euler = (math.radians(-12), math.radians(a * -6), math.radians(-a * 11 - lado * 4))
    poner_cam(tr["cam"])
    r.filepath = tr["out"]
    bpy.ops.render.render(write_still=True)
print("OK", len(TRAB))
