"""Mesa de truco 3D DE A 6 (20/12, "yanquis contra el resto del mundo"): copia de escena4.py con seis jugadores
(mesa más larga: uno en cada cabecera y dos por lado largo), tres personajes nuevos, nariz en todas las caras y los
gestos de las señas (cejas, guiño, boca torcida, labio mordido, trompita, nariz fruncida).

Mesa de truco 3D por código. Renderiza una lista de trabajos en una sola sesión.

Uso: python3 escena_truco.py trabajos.json carpeta_cartas [ancho alto muestras]
trabajo = {"out": "x.png", "cam": "WIDE|MESA|CU_claude|CU_gpt", "jugadas": ["4c", "12c", ...],
           "repartido": true, "boca": {"claude": 0|1, "gpt": 0|1}, "ceja": {"claude": 0|1, ...},
           "vuelo": {"carta": "4c", "t": 0..1}, "reparto_t": 0..1}
"""
import sys, json, math, random, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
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
_F = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
if not os.path.exists(_F):      # 20/12: en esta máquina no está instalada; la del repo es la misma letra
    _F = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "canal", "marca", "fuentes", "ArchivoBlack.ttf")
FUENTE = bpy.data.fonts.load(_F)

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
MESA_L, MESA_A = 2.3, 1.45      # 20/12: mesa de a 6 (antes 1,9 x 1,32)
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
        patio_deco.Deco.pared_izquierda = lambda self: None   # 17/12: sin macetas colgadas en el aire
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
    caja((0, 0, 0.745), (MESA_L, MESA_A, 0.05), M_ROJO)
    caja((0, -MESA_A / 2 + 0.01, 0.71), (MESA_L, 0.03, 0.06), M_ROJO)
    caja((0, MESA_A / 2 - 0.01, 0.71), (MESA_L, 0.03, 0.06), M_ROJO)
    for dx in (-MESA_L / 2 + 0.07, MESA_L / 2 - 0.07):
        for dy in (-MESA_A / 2 + 0.08, MESA_A / 2 - 0.08):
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

# ================================================================ 17/12 prueba 2 contra 2 (estilo Santi)
# La bebida queda en una esquina (en el centro del lado largo estaría delante de Grok)
# 17/12 (2): antes el plato de bizcochitos quedaba encima del mazo. Ahora el juego de mate entero va junto,
# en la esquina de Grok y Gemini, lejos del centro y de donde se reparte.
def _mover_mate():
    for _o in list(bpy.data.objects):
        x, y, z = _o.location
        if not (0.42 < y < 0.7 and -0.6 < x < 0.5 and 0.76 < z < 1.4) or _o.parent is not None:
            continue
        if x < -0.25:   dx, dy = 1.10, 0.0      # plato con bizcochitos
        elif x < 0.0:   dx, dy = 0.84, -0.02    # mate
        elif x < 0.25:  dx, dy = 0.70, -0.04    # termo
        else:           dx, dy = 0.44, -0.07    # paquete de yerba
        _o.location.x += dx; _o.location.y += dy
if G.get("mate_esquina", True):
    _mover_mate()
else:
    for _o in list(bpy.data.objects):
        if 0.4 < _o.location.y < 0.7 and -0.35 < _o.location.x < 0.35 and 0.77 < _o.location.z < 1.4:
            _o.location.x += 0.6
# 18/12 (4): fernet, gaseosa, vasos, cigarrillos con cenicero, y mate y termo nuevos (props/mesa_props.py)
OBST = []      # (x, y, radio, z_arriba) de vasos y botellas, para la validación de las cartas
# 20/12 (de a 6): un vaso por jugador a su izquierda; las botellas en el medio del lado de Gemini y Mistral
_POS6 = {"claude": (180, 1.15, 0.0), "deepseek": (-90, 0.725, -0.56), "gpt": (-90, 0.725, 0.56),
         "qwen": (0, 1.15, 0.0), "gemini": (90, 0.725, -0.56), "mistral": (90, 0.725, 0.56)}
def _vaso6(k):
    th, edge, off = _POS6[k]; t = math.radians(th)
    r, lat = edge - 0.15, off - (0.36 if edge > 1 else 0.36)
    return (round(r * math.cos(t) - lat * math.sin(t), 3), round(r * math.sin(t) + lat * math.cos(t), 3))
VASOS6 = [_vaso6(k) for k in _POS6]
BOTELLAS6 = ((-0.06, 0.585), (0.1, 0.6))
if G.get("mesa") in (4, 5, 6):
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "props"))
    import mesa_props
    OBST = mesa_props.armar(mat, mat_textura, version=G["mesa"], vasos=VASOS6, botellas=BOTELLAS6,
                            sin_puchos=True) or []
from mathutils import Matrix
JUG = {   # 20/12: de a 6. off = corrimiento sobre el lado de la mesa (los del lado largo van de a dos)
    "claude":   dict(th=180, R=1.5, edge=1.15, off=0.0, color=(0.85, 0.24, 0.07), aro=(0.98, 0.85, 0.75), nombre="CLAUDE", tam=0.085),
    "deepseek": dict(th=-90, R=1.1, edge=0.725, off=-0.56, color=(0.0, 0.5, 0.62), aro=(0.8, 0.97, 1.0), nombre="DEEPSEEK", tam=0.062),
    "gpt":      dict(th=-90, R=1.1, edge=0.725, off=0.56, color=(0.02, 0.42, 0.28), aro=(0.85, 1.0, 0.9), nombre="GPT", tam=0.11),
    "qwen":     dict(th=0, R=1.5, edge=1.15, off=0.0, color=(0.45, 0.18, 0.75), aro=(0.92, 0.85, 1.0), nombre="QWEN", tam=0.1),
    "gemini":   dict(th=90, R=1.1, edge=0.725, off=-0.56, color=(0.16, 0.3, 0.85), aro=(0.82, 0.88, 1.0), nombre="GEMINI", tam=0.08),
    "mistral":  dict(th=90, R=1.1, edge=0.725, off=0.56, color=(0.9, 0.66, 0.06), aro=(1.0, 0.95, 0.8), nombre="MISTRAL", tam=0.07),
}
ORDEN = ["claude", "deepseek", "gpt", "qwen", "gemini", "mistral"]
def U(k):
    t = math.radians(JUG[k]["th"]); return Vector((math.cos(t), math.sin(t), 0))
def V(k):
    t = math.radians(JUG[k]["th"]); return Vector((-math.sin(t), math.cos(t), 0))
def P(k, r=None, z=0.0, lat=0.0):
    return (r if r is not None else JUG[k]["R"]) * U(k) + (JUG[k]["off"] + lat) * V(k) + Vector((0, 0, z))

M_SILLA = mat("silla_plastico", (0.88, 0.88, 0.86), 0.4)
CARAS = {}
# 24/12 (Valentín, 3:36 del a6c: "se le extiende el brazo y parece que es larguísimo"): brazos de verdad. Cada brazo son
# dos tramos de largo FIJO (hombro-codo y codo-muñeca); si la mano no llega, se va el hombro para adelante y el torso
# se inclina sobre la mesa, con la cabeza. Nada se estira nunca: lo controla validar_brazos().
TRAMO = 0.27                   # cada tramo del brazo (0,54 m de hombro a mano como mucho)
INCL_MAX, CORRE_MAX, GIRO_MAX, LEVANTA = 36.0, 0.05, 26.0, 0.11       # torso: grados para adelante, metros para adelante, giro del hombro y cuánto se levanta de la silla
BRAZOS = {}                    # k -> {"libre": {...}, "abanico": {...}}
TORSO = {}                     # k -> [(objeto, matriz en reposo)]
for k, j in JUG.items():
    th = math.radians(j["th"]); R = j["R"]
    c0 = P(k)
    caja((c0.x, c0.y, 0.48), (0.55, 0.55, 0.06), M_SILLA, rot=(0, 0, th))
    for du in (-0.23, 0.23):
        for dv in (-0.23, 0.23):
            p = P(k, R + du, 0.24, dv)
            caja(tuple(p), (0.05, 0.05, 0.48), M_SILLA, rot=(0, 0, th))
    p = P(k, R + 0.27, 0.85); caja(tuple(p), (0.05, 0.55, 0.7), M_SILLA, rot=(0, 0, th))
    M_CUERPO = mat("cuerpo_" + k, tuple(c * 0.55 for c in j["color"]), 0.5)
    M_GUANTE = mat("guante_" + k, (0.95, 0.95, 0.93), 0.4)
    _antes = set(sc.objects)
    cil(tuple(P(k, R, 0.72)), 0.2, 0.34, M_CUERPO, v=32)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.2, location=tuple(P(k, R, 0.89)))
    o = bpy.context.active_object; o.scale = (1, 1, 0.55); o.data.materials.append(M_CUERPO); bpy.ops.object.shade_smooth()
    cil(tuple(P(k, R, 0.98)), 0.06, 0.12, M_CUERPO)
    BRAZOS[k] = {}
    for hy in (-0.27, 0.2):
        hombro = P(k, R - 0.04, 0.88, 0.19 if hy > 0 else -0.19)
        mano = P(k, j["edge"] - 0.02, 0.81, hy)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.052, location=hombro)
        bpy.context.active_object.data.materials.append(M_CUERPO); bpy.ops.object.shade_smooth()
    bpy.context.view_layer.update()
    TORSO[k] = [(o_, o_.matrix_world.copy()) for o_ in sc.objects if o_ not in _antes]
    for hy in (-0.27, 0.2):      # la mano libre (la que agarra las cartas del tanto) y la del abanico
        hombro = P(k, R - 0.04, 0.88, 0.19 if hy > 0 else -0.19)
        mano = P(k, j["edge"] - 0.02, 0.81, hy)
        tramos = []
        for rad in (0.046, 0.042):
            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=rad, depth=TRAMO)
            o = bpy.context.active_object; o.data.materials.append(M_CUERPO); bpy.ops.object.shade_smooth()
            tramos.append(o)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.047)
        codo = bpy.context.active_object; codo.data.materials.append(M_CUERPO); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.065, location=mano)
        o = bpy.context.active_object; o.scale = (1.2, 1, 0.7); o.data.materials.append(M_GUANTE); bpy.ops.object.shade_smooth()
        BRAZOS[k]["libre" if hy < 0 else "abanico"] = dict(a=tramos[0], b=tramos[1], codo=codo, guante=o, hombro=hombro.copy(),
                                                          mano=mano.copy(), lado=1 if hy > 0 else -1)
    grupo = bpy.data.objects.new("jug_" + k, None)
    col.objects.link(grupo)
    grupo.location = tuple(P(k, R, 1.34))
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
    partes.append(texto(j["nombre"], (0, -0.3, 0.035), (0, 0, 0), j["tam"], M_A))
    # accesorios: uno por personaje, para reconocerlos (como los de Santi, pero propios)
    if k == "claude":       # el Calculador: anteojos redondos y sombrero de paja
        M_MARCO = mat("marco_" + k, (0.03, 0.03, 0.03), 0.3, metal=0.3)
        for ex in (-0.13, 0.13):
            bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.013, location=(ex, 0.08, 0.075), major_segments=40, minor_segments=8)
            o = bpy.context.active_object; o.data.materials.append(M_MARCO); partes.append(o)
        bpy.ops.mesh.primitive_cube_add(location=(0, 0.1, 0.075))
        o = bpy.context.active_object; o.scale = (0.03, 0.008, 0.008); o.data.materials.append(M_MARCO); partes.append(o)
        M_PAJA = mat("paja_" + k, (0.86, 0.72, 0.42), 0.8); M_CINTA = mat("cinta_" + k, (0.12, 0.12, 0.14), 0.5)
        for r_, h_, y_, m_ in ((0.36, 0.02, 0.45, M_PAJA), (0.2, 0.18, 0.55, M_PAJA), (0.205, 0.045, 0.485, M_CINTA)):
            bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r_, depth=h_, location=(0, y_, 0), rotation=(math.radians(90), 0, 0))
            o = bpy.context.active_object; o.data.materials.append(m_); partes.append(o)
    elif k == "gpt":        # el Chamuyero: gorra roja y bigote
        M_GORRA = mat("gorra_" + k, (0.78, 0.05, 0.05), 0.55)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=(0, 0.4, 0), segments=32, ring_count=16)
        o = bpy.context.active_object; o.scale = (1.15, 0.62, 1.0); o.data.materials.append(M_GORRA); partes.append(o); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.2, depth=0.015, location=(0, 0.42, 0.2), rotation=(math.radians(82), 0, 0))
        o = bpy.context.active_object; o.scale = (1.1, 0.75, 1); o.data.materials.append(M_GORRA); partes.append(o)
        M_BIGOTE = mat("bigote_" + k, (0.05, 0.04, 0.03), 0.7)
        for bx in (-1, 1):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=0.07, location=(bx * 0.065, -0.045, 0.05))
            o = bpy.context.active_object; o.scale = (1.3, 0.45, 0.35); o.rotation_euler = (0, 0, math.radians(-14 * bx))
            o.data.materials.append(M_BIGOTE); partes.append(o); bpy.ops.object.shade_smooth()
    elif k == "gemini":     # la Memoriosa: boina azul con palito y un lápiz en la oreja (anota todo)
        M_BOINA = mat("boina_" + k, (0.05, 0.07, 0.25), 0.8)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=(0.06, 0.43, 0), segments=32, ring_count=16)
        o = bpy.context.active_object; o.scale = (1.05, 0.33, 1.0); o.rotation_euler = (0, 0, math.radians(-12))
        o.data.materials.append(M_BOINA); partes.append(o); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.015, depth=0.07, location=(0.08, 0.54, 0), rotation=(math.radians(90), 0, 0))
        o = bpy.context.active_object; o.data.materials.append(M_BOINA); partes.append(o)
        M_LAPIZ = mat("lapiz_" + k, (0.95, 0.75, 0.1), 0.5); M_PUNTA = mat("punta_" + k, (0.85, 0.65, 0.45), 0.6)
        bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.022, depth=0.34, location=(-0.36, 0.2, 0.04), rotation=(0, math.radians(90), math.radians(-25)))
        o = bpy.context.active_object; o.data.materials.append(M_LAPIZ); partes.append(o)
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.022, radius2=0.0, depth=0.06, location=(-0.215, 0.268, 0.04), rotation=(0, math.radians(90), math.radians(-25)))
        o = bpy.context.active_object; o.data.materials.append(M_PUNTA); partes.append(o)
        # 17/12 (2): pelo largo castaño detrás de la cara, flequillo bajo la boina y dos mechones a los costados
        M_PELO = mat("pelo_" + k, (0.2, 0.075, 0.03), 0.55)
        for loc, esc in (((0, -0.08, -0.06), (0.57, 0.64, 0.06)),
                         ((-0.47, -0.22, -0.01), (0.055, 0.42, 0.04)), ((0.47, -0.22, -0.01), (0.055, 0.42, 0.04))):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=32, ring_count=16)
            o = bpy.context.active_object; o.scale = esc; o.data.materials.append(M_PELO); partes.append(o); bpy.ops.object.shade_smooth()
    elif k == "deepseek":   # el Gasolero: visera verde de contador (cuenta cada peso)
        M_VIS = mat("visera_" + k, (0.05, 0.55, 0.18), 0.2, trans=0.35, emis=((0.1, 0.6, 0.2), 0.25))
        M_BANDA = mat("banda_" + k, (0.03, 0.2, 0.08), 0.6)
        bpy.ops.mesh.primitive_cube_add(location=(0, 0.33, 0.045))
        o = bpy.context.active_object; o.scale = (0.33, 0.03, 0.012); o.data.materials.append(M_BANDA); partes.append(o)
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.24, depth=0.012, location=(0, 0.38, 0.16),
                                            rotation=(math.radians(68), 0, 0))
        o = bpy.context.active_object; o.scale = (1.25, 0.72, 1); o.data.materials.append(M_VIS); partes.append(o)
    elif k == "qwen":       # la Calladita: rodete negro y flequillo
        M_PELO = mat("pelo_" + k, (0.03, 0.025, 0.03), 0.5)
        for loc, esc in (((0, 0.47, -0.04), (0.17, 0.15, 0.15)), ((0, 0.33, 0.035), (0.36, 0.09, 0.045)),
                         ((0, -0.05, -0.06), (0.56, 0.6, 0.06))):
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=32, ring_count=16)
            o = bpy.context.active_object; o.scale = esc; o.data.materials.append(M_PELO); partes.append(o); bpy.ops.object.shade_smooth()
        M_PALITO = mat("palito_" + k, (0.85, 0.2, 0.25), 0.4)
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=0.36, location=(0, 0.5, -0.02),
                                            rotation=(0, math.radians(90), math.radians(20)))
        o = bpy.context.active_object; o.data.materials.append(M_PALITO); partes.append(o)
    elif k == "mistral":    # el Ventarrón: bufanda larga al viento y jopo
        M_BUF = mat("bufanda_" + k, (0.72, 0.07, 0.08), 0.8)
        M_RAYA = mat("raya_" + k, (0.95, 0.93, 0.9), 0.8)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.06, location=(0, -0.47, -0.02),
                                         rotation=(math.radians(90), 0, 0), major_segments=40, minor_segments=12)
        o = bpy.context.active_object; o.scale = (1.25, 1, 1); o.data.materials.append(M_BUF); partes.append(o); bpy.ops.object.shade_smooth()
        for i_, (bx, by, rz) in enumerate(((0.2, -0.55, -35), (0.36, -0.6, -60))):
            bpy.ops.mesh.primitive_cube_add(location=(bx, by, 0.02), rotation=(0, 0, math.radians(rz)))
            o = bpy.context.active_object; o.scale = (0.055, 0.13, 0.018); o.data.materials.append(M_BUF); partes.append(o)
            bpy.ops.mesh.primitive_cube_add(location=(bx, by, 0.04), rotation=(0, 0, math.radians(rz)))
            o = bpy.context.active_object; o.scale = (0.056, 0.012, 0.019); o.data.materials.append(M_RAYA); partes.append(o)
        # pelo volado por el viento: mechones que apuntan todos para el mismo lado
        M_JOPO = mat("jopo_" + k, (0.25, 0.13, 0.05), 0.55)
        for th_, ln, a_ in ((150, 0.24, 8), (125, 0.3, 14), (100, 0.34, 18), (75, 0.32, 22), (52, 0.26, 26)):
            bx, by = 0.4 * math.cos(math.radians(th_)), 0.4 * math.sin(math.radians(th_))
            dx, dy = math.cos(math.radians(a_)), math.sin(math.radians(a_))
            bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.07, radius2=0.0, depth=ln,
                                            location=(bx + dx * ln / 2, by + dy * ln / 2, -0.015),
                                            rotation=(0, math.radians(90), math.radians(a_)))
            o = bpy.context.active_object; o.scale = (1, 1, 1); o.data.materials.append(M_JOPO); partes.append(o)
            bpy.ops.object.shade_smooth()
    else:                   # el Picante: anteojos de sol y un ají en la oreja
        M_LENTE = mat("lente_" + k, (0.02, 0.02, 0.03), 0.08, metal=0.5)
        M_ORO = mat("oro_" + k, (0.9, 0.7, 0.2), 0.25, metal=1.0)
        for ex in (-0.13, 0.13):
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.1, depth=0.012, location=(ex, 0.07, 0.085))
            o = bpy.context.active_object; o.scale = (1.15, 0.8, 1); o.data.materials.append(M_LENTE); partes.append(o)
        bpy.ops.mesh.primitive_cube_add(location=(0, 0.1, 0.085))
        o = bpy.context.active_object; o.scale = (0.04, 0.008, 0.008); o.data.materials.append(M_ORO); partes.append(o)
        M_AJI = mat("aji_" + k, (0.85, 0.05, 0.02), 0.3); M_TALLO = mat("tallo_" + k, (0.1, 0.45, 0.1), 0.5)
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.05, radius2=0.008, depth=0.24, location=(0.4, 0.3, 0.04), rotation=(0, 0, math.radians(-30)))
        o = bpy.context.active_object; o.data.materials.append(M_AJI); partes.append(o); bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.012, depth=0.06, location=(0.34, 0.41, 0.04), rotation=(0, 0, math.radians(-30)))
        o = bpy.context.active_object; o.data.materials.append(M_TALLO); partes.append(o)
    # 20/12 (de a 6): nariz (para fruncirla) y las piezas de los gestos de las señas
    M_NARIZ = mat("nariz_" + k, tuple(c * 0.62 for c in j["color"]), 0.4, emis=(tuple(c * 0.62 for c in j["color"]), 0.2))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05, location=(0, 0.0, 0.05), segments=24, ring_count=12)
    nariz = bpy.context.active_object; nariz.scale = (0.75, 0.9, 0.55); nariz.data.materials.append(M_NARIZ)
    partes.append(nariz); bpy.ops.object.shade_smooth()
    arrugas = []
    for ay_ in (0.028, 0.044, 0.06):     # arruguitas arriba de la nariz (se ven también con anteojos)
        bpy.ops.mesh.primitive_cube_add(location=(0, ay_, 0.085))
        o = bpy.context.active_object; o.scale = (0.026, 0.0045, 0.006); o.data.materials.append(M_NEGRO); partes.append(o)
        arrugas.append(o)
    bpy.ops.mesh.primitive_cube_add(location=(-0.13, 0.08, 0.06))
    guino = bpy.context.active_object; guino.scale = (0.075, 0.012, 0.01); guino.rotation_euler = (0, 0, math.radians(-8))
    guino.data.materials.append(M_NEGRO); partes.append(guino)
    M_DIENTE = mat("diente_" + k, (0.98, 0.98, 0.96), 0.3)
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.112, 0.055))
    dientes = bpy.context.active_object; dientes.scale = (0.055, 0.013, 0.008); dientes.data.materials.append(M_DIENTE)
    partes.append(dientes)
    # 23/12 (Valentín, "mejorá algunas escenas"): más expresiones: párpados (pestañeo), risa, enojo y boca a medio abrir
    parpados, ojos_risa = [], []
    for ex in (-0.13, 0.13):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.077, location=(ex, 0.08, 0.04), segments=24, ring_count=12)
        o = bpy.context.active_object; o.scale = (1.02, 1.27, 0.36); o.data.materials.append(M_D); partes.append(o); parpados.append(o)
        bpy.ops.object.shade_smooth()
        bpy.ops.mesh.primitive_cube_add(location=(ex, 0.055, 0.069))
        o = bpy.context.active_object; o.scale = (0.066, 0.007, 0.006); o.data.materials.append(M_NEGRO); partes.append(o); parpados.append(o)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.062, minor_radius=0.013, location=(ex, 0.045, 0.06), major_segments=32, minor_segments=8)
        o = bpy.context.active_object; o.data.materials.append(M_NEGRO); partes.append(o); ojos_risa.append(o)
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
        for v in o.data.vertices:
            v.select = v.co.y < 0.012
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.1, location=(0, -0.125, 0.04))
    semi = bpy.context.active_object; semi.scale = (0.95, 0.34, 0.25); semi.data.materials.append(M_BOCA); partes.append(semi)
    # boca de risa: media luna abierta con los dientes de arriba y la lengua
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.15, depth=0.02, location=(0, -0.07, 0.045))
    risa = bpy.context.active_object; risa.scale = (1, 0.95, 1); risa.data.materials.append(M_BOCA); partes.append(risa)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.mesh.bisect(plane_co=risa.matrix_world.translation, plane_no=(0, 1, 0), clear_outer=True, use_fill=True)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.mesh.primitive_cube_add(location=(0, -0.088, 0.053))
    risa_d = bpy.context.active_object; risa_d.scale = (0.112, 0.016, 0.006); risa_d.data.materials.append(M_DIENTE); partes.append(risa_d)
    M_LENGUA = mat("lengua_" + k, (0.75, 0.16, 0.16), 0.5)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(0, -0.185, 0.05), segments=24, ring_count=12)
    risa_l = bpy.context.active_object; risa_l.scale = (1.15, 0.42, 0.15); risa_l.data.materials.append(M_LENGUA); partes.append(risa_l)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.016, location=(0, -0.2, 0.04), major_segments=32, minor_segments=8)
    triste = bpy.context.active_object; triste.data.materials.append(M_BOCA); partes.append(triste)
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="DESELECT"); bpy.ops.object.mode_set(mode="OBJECT")
    for v in triste.data.vertices:
        v.select = v.co.y < 0.035
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.delete(type="VERT"); bpy.ops.object.mode_set(mode="OBJECT")
    for p in partes:
        p.parent = grupo
    grupo.scale = (0.8, 0.8, 0.8)
    grupo.rotation_euler = (math.radians(90), 0, 0)
    blancos = [o for o in partes if o.data and o.data.materials and o.data.materials[0] == M_BLANCO]
    CARAS[k] = {"cerrada": cerrada, "abierta": abierta, "cejas": cejas, "grupo": grupo, "ojos": ojos,
                "sonrisa": sonrisa, "bocao": bocao, "gotas": gotas, "z0": grupo.location.z,
                "nariz": nariz, "arrugas": arrugas, "guino": guino, "dientes": dientes, "blancos": blancos, "parpados": parpados, "ojos_risa": ojos_risa,
                "semi": semi, "risa": (risa, risa_d, risa_l), "triste": triste}

def mirar(k, destino):
    g = CARAS[k]["grupo"]
    f = Vector(destino) - Vector((g.location.x, g.location.y, 0)); f.z = 0
    g.rotation_euler = (math.radians(90), 0, math.atan2(f.x, -f.y))

# ---------------------------------------------------------------- cartas
# 18/12 (5): cartas más chicas (Valentín: "más chicas, proporciones reales"); "escala_cartas" en el guion
ESC = float(G.get("escala_cartas", 1.0))
CW, CH = 0.24 * ESC, 0.37 * ESC
mats = {}
def mat_cara(nombre, png, brillo):
    """18/12 (6): la cara de la carta con un poco de luz propia, así el dibujo se lee igual en la sombra."""
    m = mat_textura(nombre, png)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tex = [n for n in nt.nodes if n.type == "TEX_IMAGE"][0]
    nt.links.new(tex.outputs["Color"], entrada(b, "Emission Color"))
    entrada(b, "Emission Strength").default_value = brillo
    entrada(b, "Roughness").default_value = 0.55
    return m

FINAS = ESC < 1      # 18/12 (6): cartas finas de verdad (antes eran losas de 5 mm que flotaban en la mano)
def carta_obj(nombre):
    if nombre not in mats:
        mats[nombre] = (mat_cara("c_" + nombre, f"{CARTAS}/{nombre}.png", 0.18) if FINAS
                        else mat_textura("c_" + nombre, f"{CARTAS}/{nombre}.png"))
    if "dorso" not in mats:
        mats["dorso"] = mat_textura("c_dorso", f"{CARTAS}/dorso.png")
    g = bpy.data.objects.new("carta_" + nombre, None)
    col.objects.link(g)
    if "canto" not in mats:
        mats["canto"] = mat("canto", (0.93, 0.92, 0.88), 0.4)
    bpy.ops.mesh.primitive_cube_add(location=(0, 0, 0))
    alma = bpy.context.active_object
    if FINAS:
        alma.scale = (CW * 0.45, CH * 0.45, 0.0007)
    else:
        alma.scale = (CW * 0.47, CH * 0.47, 0.0026)
        bev = alma.modifiers.new("b", "BEVEL"); bev.width = 0.012; bev.segments = 3
    alma.data.materials.append(mats["canto"])
    alma.parent = g
    zc = 0.0009 if FINAS else 0.0029
    for cara, z, rx in ((nombre, zc, 0), ("dorso", -zc, math.pi)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z), rotation=(rx, 0, 0))
        p = bpy.context.active_object
        p.scale = (CW, CH, 1)
        p.data.materials.append(mats[cara])
        p.parent = g
    return g

MESA_Z = 0.775
TAPA = 0.77      # la tapa de la mesa de verdad (caja en z 0.745, alto 0.05)
CARTA = {}
for k in ORDEN:
    for n in MANOS[k]:
        CARTA[n] = (k, carta_obj(n))
MAZO_POS, MAZO_YAW = (-0.42, 0.4), math.radians(8)       # reparte Grok: el mazo a su derecha
mazo = []
for i in range(8):
    o = carta_obj("dorso")
    o.location = (MAZO_POS[0], MAZO_POS[1], MESA_Z + 0.004 * i)
    o.rotation_euler = (math.pi, 0, MAZO_YAW)
    mazo.append(o)

def lugar_jugada(k, i):
    # 22/12 (Valentín): las cartas jugadas quedan en ronda, como la mesa (antes quedaban en forma de H): cada una en
    # la dirección de su dueño sobre una elipse alrededor del centro, la nueva un poco más afuera.
    s = P(k)
    a = math.atan2(s.y, s.x)
    # 24/12: la ronda es más grande y las tres de cada uno quedan una al lado de la otra: ninguna tapa a otra y están
    # más cerca de su dueño (el brazo no tiene que cruzar la mesa).
    ax, ay = 0.64 + 0.02 * i, 0.28 + 0.02 * i
    t = Vector((-math.sin(a), math.cos(a), 0))
    z = TAPA + 0.003 + 0.0012 * i if ESC < 1 else MESA_Z + 0.004 + 0.003 * i
    pos = Vector((ax * math.cos(a), ay * math.sin(a), z)) + t * (0.135 * (i - 1))
    return pos, a - math.pi / 2 + math.radians((i - 1) * 5)

def lugar_mesa(k, idx):
    if ESC < 1:
        return P(k, JUG[k]["edge"] - 0.15, TAPA + 0.003 + 0.0012 * idx, -0.06 + 0.035 * idx), math.radians(JUG[k]["th"] - 180 + 20 + idx * 9)
    return P(k, JUG[k]["edge"] - 0.17, MESA_Z + 0.003 + 0.004 * idx, -0.1 + 0.05 * idx), math.radians(JUG[k]["th"] - 180 + 20 + idx * 9)

def lugar_abanico(k, i, n):
    a = i - (n - 1) / 2
    if ESC < 1:     # 18/12 (6): abanico agarrado: las cartas nacen del guante derecho y se abren desde ahí
        piv = P(k, JUG[k]["edge"] - 0.05, TAPA + 0.06, 0.2)
        B = Matrix.Rotation(math.radians(JUG[k]["th"] + 90), 3, "Z") @ Matrix.Rotation(math.radians(72), 3, "X")
        Rf = B @ Matrix.Rotation(math.radians(-a * 13), 3, "Z")
        pos = piv + Rf @ Vector((0, CH * 0.40, 0)) + B @ Vector((0, 0, 0.0022 * i))
        return pos, Rf.to_euler()
    else:
        pos = P(k, JUG[k]["R"] - 0.5, 0.87 - abs(a) * 0.012, 0.2 + a * 0.05)
    rot = (Matrix.Rotation(math.radians(JUG[k]["th"] + 90), 3, "Z") @ Matrix.Rotation(math.radians(72), 3, "X") @
           Matrix.Rotation(math.radians(-a * 14), 3, "Z"))
    return pos, rot.to_euler()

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
    # 23/12: en Blender 5 el cielo ya no se llama NISHITA y el bloque de arriba no corría: el cielo traía su propio sol, que
    # entraba por encima de la pared y les cortaba la frente a ChatGPT y DeepSeek con una mancha blanca. Sin ese disco.
    if hasattr(cielo, "sun_disc") and G.get("caras_parejas", True):
        cielo.sun_disc = False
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

# 23/12: la hora avanza con el partido (G["hora"]: 0 tarde, 1 atardecer, 2 noche con la guirnalda prendida)
HORA = int(G.get("hora", 0))
if PATIO and SANTI:
    def luz(tipo, nombre, loc, energia, color, tam=1.0, a=None):
        l = bpy.data.lights.new(nombre, tipo)
        l.energy, l.color = energia, color
        if tipo == "AREA":
            l.size = tam
        else:
            l.shadow_soft_size = tam
        o = bpy.data.objects.new(nombre, l); col.objects.link(o); o.location = loc
        if a is not None:
            o.rotation_euler = (Vector(a) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        o.visible_glossy = False
        return o
    # relleno para ChatGPT y DeepSeek, que miran para el lado contrario al sol
    luz("AREA", "relleno_norte", (0.0, 2.3, 2.3), (55, 60, 34)[HORA], ((1.0, 0.95, 0.88), (1.0, 0.75, 0.55), (1.0, 0.72, 0.45))[HORA], 3.0, (0, -1.1, 1.3))
    if HORA:
        sol.energy = (0, 2.4, 0.22)[HORA]
        sol.color = ((1, 1, 1), (1.0, 0.55, 0.28), (0.5, 0.62, 1.0))[HORA]
        nt.nodes["Background"].inputs[1].default_value = (0, 0.13, 0.03)[HORA]
        lr.energy, lr.color = (0, 60, 22)[HORA], ((1, 1, 1), (1.0, 0.72, 0.62), (0.55, 0.65, 1.0))[HORA]
        ramp.color_ramp.elements[0].color = ((0, 0, 0, 1), (1.0, 0.42, 0.16, 1), (0.03, 0.045, 0.12, 1))[HORA]
        ramp.color_ramp.elements[1].color = ((0, 0, 0, 1), (0.3, 0.2, 0.45, 1), (0.006, 0.01, 0.035, 1))[HORA]
        if HORA == 1:
            ramp.color_ramp.elements[1].position = 0.72
        for _m in bpy.data.materials:
            if _m.name.startswith("lamparita"):
                entrada(_m.node_tree.nodes["Principled BSDF"], "Emission Strength").default_value = (0, 16, 30)[HORA]
    if HORA == 2:
        luz("AREA", "guirnalda_mesa", (0.0, 0.1, 2.75), 95, (1.0, 0.76, 0.48), 1.6, (0, 0, 0.7))
        for _x, _y in ((-2.4, 1.6), (2.4, 1.6), (-2.2, -2.0), (2.2, -2.0)):
            luz("POINT", "guirnalda_%.1f_%.1f" % (_x, _y), (_x, _y, 2.3), 38, (1.0, 0.7, 0.4), 0.25)
        luz("AREA", "parrilla_luz", (0.0, 3.0, 1.3), 18, (1.0, 0.35, 0.1), 1.4, (0, 0, 1.0))
# ---------------------------------------------------------------- cámaras
cd = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cd)
col.objects.link(cam)
sc.camera = cam
CAMS = {
    "CENITAL": ((0, -0.001, 4.9), (0, 0, 0.78), 29),
    "WIDE": ((-2.4, -2.9, 2.85), (0.05, 0.15, 0.85), 27),
    "WIDE2": ((2.55, -3.05, 2.25), (-0.05, 0.1, 0.92), 27),
    # 17/12 (3): toma alta en diagonal, como la de Santi (se ve la mesa entera y las sillas)
    "ALTA": ((-1.95, -2.35, 5.05), (0.0, 0.1, 0.72), 30),
    "ALTA2": ((2.05, -2.25, 5.05), (0.0, 0.1, 0.72), 30),
    # 19/12: vertical de verdad (1080x1920) para los Shorts: la misma diagonal, más alta, con la mesa arriba del
    # medio y lugar abajo para los subtítulos y las cartas de cada uno
    # (25/12, de a 6: mirando a lo largo de la mesa, entran los seis)
    "VERT": ((-3.0, -0.9, 4.9), (-0.25, -0.05, 0.72), 25),
    "VERT2": ((3.0, -0.9, 4.9), (0.25, -0.05, 0.72), 25),
}
for k in ORDEN:
    CAMS["CU_" + k] = (tuple(P(k, JUG[k]["R"] - 1.45, 1.08, 0.3)), tuple(P(k, JUG[k]["R"], 1.3)), 30)
    # 20/12 (de a 6): primer plano cerrado de la cara, para las señas
    CAMS["SENA_" + k] = (tuple(P(k, JUG[k]["R"] - 1.12, 1.36, 0.0)), tuple(P(k, JUG[k]["R"], 1.33)), 30)
    # 23/12: mano a mano del pica pica, por arriba del hombro del que tiene enfrente
    _f = ORDEN[(ORDEN.index(k) + 3) % 6]
    _l, _b, _ln = {"claude": (-0.55, 0.62, 40), "qwen": (0.55, 0.62, 40), "deepseek": (-0.9, 0.7, 34), "gemini": (-0.9, 0.7, 34),
                   "gpt": (0.9, 0.7, 34), "mistral": (0.9, 0.7, 34)}[k]
    if k in ("claude", "qwen"):
        _c = P(_f, JUG[_f]["R"] + _b, 1.72, _l)
    else:   # los del lado largo se miran en diagonal: la cámara va atrás del rival siguiendo esa diagonal, corrida para afuera
        _d = P(_f) - P(k); _d.normalize()
        _q = Vector((-_d.y, _d.x, 0)); _q = _q if _q.x * P(_f).x > 0 else -_q
        _c = P(_f) + _d * 0.62 + _q * 0.74 + Vector((0, 0, 1.68))
    CAMS["OTS_" + k] = (tuple(_c), tuple(P(k, JUG[k]["R"] - 0.1, 1.2, 0.0)), _ln)
    # primera persona del que escucha: mira al compañero que le habla (de a 6 no está enfrente)
    for h in ORDEN:
        if h != k:
            CAMS["POV_" + k + "_" + h] = (tuple(P(k, JUG[k]["R"] - 0.2, 1.52)), tuple(P(h, JUG[h]["R"], 0.95)), 21)
CAMS["FEST_A"] = ((2.75, -2.55, 2.35), (-0.15, 0.1, 1.1), 27)
CAMS["FEST_B"] = ((-2.75, -2.55, 2.35), (0.15, 0.1, 1.1), 27)
if H > W:        # 25/12: festejo en vertical, y las señas un poco más abiertas
    for k in ORDEN:
        CAMS["SENA_" + k] = (*CAMS["SENA_" + k][:2], 23)
    CAMS["FEST_A"] = ((2.2, -3.0, 2.6), (-0.1, -0.1, 0.75), 25)
    CAMS["FEST_B"] = ((-2.2, -3.0, 2.6), (0.1, -0.1, 0.75), 25)
def poner_cam(nombre):
    # 17/12 (3): un trabajo puede traer la cámara a mano, [loc, mira, lente] (para el giro del reparto)
    loc, mira, lens = CAMS[nombre] if isinstance(nombre, str) else nombre
    cam.location = loc
    cam.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd.lens = lens
    cd.dof.use_dof = isinstance(nombre, str) and nombre.startswith(("CU", "SENA", "OTS"))
    cd.dof.focus_distance = (Vector(mira) - Vector(loc)).length
    cd.dof.aperture_fstop = 2.8

r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = W, H
r.image_settings.file_format = "PNG"
cy = sc.cycles
cy.device, cy.samples, cy.use_adaptive_sampling, cy.use_denoising = "CPU", MUESTRAS, True, True
cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces = 4, 2, 2, 4
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Punchy"
sc.view_settings.exposure = -0.25

def ease(x):
    return x * x * (3 - 2 * x)

def desvio_reparto(ini, fin):
    """22/12 (de a 6): si el vuelo recto de una carta del reparto pasa por un vaso o una botella (más bajo que su
    tope), devuelve el punto de control de una curva que lo rodea; si no, None (vuelo recto, como siempre)."""
    marg = 0.5 * math.hypot(CW, CH) + 0.02
    peor = None
    for i in range(1, 40):
        u = i / 40
        e = ease(u)
        q = ini.lerp(fin, e)
        z = q.z + 0.2 * math.sin(math.pi * u)
        for (ox, oy, rr, zt) in OBST:
            d = math.hypot(q.x - ox, q.y - oy)
            if d < rr + marg and z - 0.5 * CH < zt and (peor is None or d - rr < peor[0]):
                peor = (d - rr, ox, oy, rr)
    if peor is None:
        return None
    _, ox, oy, rr = peor
    print(f"desvío del reparto: ({ini.x:.2f},{ini.y:.2f})->({fin.x:.2f},{fin.y:.2f}) rodea ({ox:.2f},{oy:.2f})", flush=True)
    dx, dy = fin.x - ini.x, fin.y - ini.y
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    # de qué lado del camino queda el obstáculo: la curva se va para el otro
    lado = -1.0 if (ox - ini.x) * nx + (oy - ini.y) * ny > 0 else 1.0
    for empuje in (0.12, 0.18, 0.25, 0.32, 0.4, 0.5):
        C = (ini + fin) * 0.5 + Vector((lado * nx * empuje * 2, lado * ny * empuje * 2, 0))
        ok = True
        for i in range(1, 40):
            u = i / 40; e = ease(u)
            q = (1 - e) ** 2 * ini + 2 * (1 - e) * e * C + e * e * fin
            z = q.z + 0.2 * math.sin(math.pi * u)
            if any(math.hypot(q.x - a, q.y - b) < r + marg and z - 0.5 * CH < t for a, b, r, t in OBST):
                ok = False; break
        if ok:
            return C
    return C

# 18/12 (5): validación geométrica antes de cada render (pedido de Valentín: ninguna carta atraviesa la mesa,
# el mazo no se encima con las cartas repartidas, nada atraviesa vasos ni botellas). Si falla, no se renderiza.
MESA_X, MESA_Y = MESA_L / 2, MESA_A / 2
def _esquinas(o, malla=4):
    """Puntos (en el mundo) de la cara de una carta: una grilla de malla x malla."""
    bpy.context.view_layer.update()
    caras = [c for c in o.children if c.type == "MESH" and abs(c.scale.x - CW) < 1e-6]
    if not caras:
        return []
    mw = caras[0].matrix_world
    return [mw @ Vector((-0.5 + i / (malla - 1), -0.5 + j / (malla - 1), 0)) for i in range(malla) for j in range(malla)]

def _rect2d(o):
    pts = _esquinas(o, 2)
    return [(p.x, p.y) for p in (pts[0], pts[1], pts[3], pts[2])]

def _se_tocan(a, b):
    """Separación de ejes entre dos rectángulos en el plano (listas de 4 vértices en orden)."""
    for poli in (a, b):
        for i in range(4):
            x1, y1 = poli[i]; x2, y2 = poli[(i + 1) % 4]
            nx, ny = y2 - y1, x1 - x2
            pa = [nx * x + ny * y for x, y in a]; pb = [nx * x + ny * y for x, y in b]
            if max(pa) < min(pb) - 1e-4 or max(pb) < min(pa) - 1e-4:
                return False
    return True

def errores_cartas(mover=()):
    errores = []
    visibles = [(n, k, o) for n, (k, o) in CARTA.items() if o.location.z > -10]
    for n, k, o in visibles + [("mazo%d" % i, None, o) for i, o in enumerate(mazo) if o.location.z > -10]:
        for p in _esquinas(o, 5):
            if o.parent is cam:
                continue
            if abs(p.x) < MESA_X and abs(p.y) < MESA_Y and p.z < TAPA - 0.0005:
                errores.append(f"{n} atraviesa la mesa (z {p.z:.3f})"); break
            for (ox, oy, rr, zt) in OBST:
                if math.hypot(p.x - ox, p.y - oy) < rr and p.z < zt:
                    errores.append(f"{n} atraviesa un vaso o botella en ({ox:.2f}, {oy:.2f})"); break
    # apoyadas en la mesa (boca arriba o boca abajo, casi horizontales): no se enciman las de dueños distintos ni con el mazo
    apoyadas = [(n, k, o) for n, k, o in visibles if o.parent is not cam and abs(math.sin(o.rotation_euler.x)) < 0.05
                and abs(o.location.z - TAPA) < 0.03 and n not in mover]
    rm = _rect2d(mazo[0]) if mazo[0].location.z > -10 else None
    for i, (n1, k1, o1) in enumerate(apoyadas):
        r1 = _rect2d(o1)
        if rm and _se_tocan(r1, rm):
            errores.append(f"{n1} se encima con el mazo")
        for n2, k2, o2 in apoyadas[i + 1:]:
            if k1 != k2 and _se_tocan(r1, _rect2d(o2)):
                errores.append(f"{n1} ({k1}) se encima con {n2} ({k2})")
    if rm:
        for (ox, oy, rr, zt) in OBST:
            if any(math.hypot(x - ox, y - oy) < rr for x, y in rm):
                errores.append("el mazo pisa un vaso o botella")
    return sorted(set(errores))

def validar_cartas(nombre, mover=()):
    errores = errores_cartas(mover)
    if errores:
        raise SystemExit(f"VALIDACIÓN DE CARTAS FALLÓ en {nombre}: " + "; ".join(errores))
    print("cartas OK", nombre, flush=True)

# ---------------------------------------------------------------- 18/12 (6): cartas que se tiran y "en mesa", en 3D
# La carta sale del abanico y se apoya en la mesa con su sombra de verdad (antes era un dibujo plano encima).
# Se renderiza solo el recuadro de la pantalla donde algo cambia (la carta, su sombra y el abanico), cuadro por
# cuadro; el montaje lo pega sobre la toma alta.
from mathutils import Euler, Quaternion
from bpy_extras.object_utils import world_to_camera_view
sc.render.use_persistent_data = True
_sol = bpy.data.objects.get("sol")
SOL_D = ((_sol.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized() if _sol
         else Vector((0.3, 0.3, -1)).normalized())

def _png_brillo():
    from PIL import Image as _Im, ImageDraw as _Dr, ImageFilter as _Fi
    ruta = "/tmp/brillo_carta.png"
    if not os.path.exists(ruta):
        esc = 3000      # px por metro
        gw, gh = int((CW + 0.06) * esc), int((CH + 0.06) * esc)
        m = _Im.new("L", (gw, gh), 0)
        d = _Dr.Draw(m)
        x0, y0 = int(0.03 * esc), int(0.03 * esc)
        d.rounded_rectangle((x0 - 6, y0 - 6, gw - x0 + 6, gh - y0 + 6), radius=int(0.012 * esc), outline=255, width=14)
        m = m.filter(_Fi.GaussianBlur(16)).point(lambda v: min(255, int(v * 2.2)))
        im = _Im.new("RGBA", (gw, gh), (255, 255, 255, 0)); im.putalpha(m)
        im.save(ruta)
    return ruta

BRILLOS = []
if FINAS:
    _mb = bpy.data.materials.new("brillo_tanto")
    _nt = _mb.node_tree
    for _n in list(_nt.nodes):
        if _n.type != "OUTPUT_MATERIAL":
            _nt.nodes.remove(_n)
    _tx = _nt.nodes.new("ShaderNodeTexImage"); _tx.image = bpy.data.images.load(_png_brillo())
    _em = _nt.nodes.new("ShaderNodeEmission"); _em.inputs[0].default_value = (1.0, 0.78, 0.32, 1)
    _em.inputs[1].default_value = 0.0
    _tr = _nt.nodes.new("ShaderNodeBsdfTransparent")
    _mx = _nt.nodes.new("ShaderNodeMixShader")
    _nt.links.new(_tx.outputs["Alpha"], _mx.inputs[0])
    _nt.links.new(_tr.outputs[0], _mx.inputs[1]); _nt.links.new(_em.outputs[0], _mx.inputs[2])
    _nt.links.new(_mx.outputs[0], [n for n in _nt.nodes if n.type == "OUTPUT_MATERIAL"][0].inputs[0])
    BRILLO_EM = _em
    for _j in range(2):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -20))
        _p = bpy.context.active_object; _p.scale = (CW + 0.06, CH + 0.06, 1); _p.data.materials.append(_mb)
        _p.visible_shadow = False
        BRILLOS.append(_p)

def _rot(e):
    return e if isinstance(e, Euler) else Euler(e)

def mezcla(a, b, u, alto=0.0, giro=0.0, salida=False):
    (pa, ra), (pb, rb) = a, b
    e = 1 - (1 - u) ** 2 if salida else ease(u)
    q = _rot(ra).to_quaternion().slerp(_rot(rb).to_quaternion(), ease(u))
    if giro:
        q = Quaternion((0, 0, 1), math.radians(giro) * math.sin(math.pi * u)) @ q
    return Vector(pa).lerp(Vector(pb), e) + Vector((0, 0, alto * math.sin(math.pi * u))), q.to_euler()

MUESTRA_POS = {}    # k -> (r, lat del centro del par), elegido por elegir_muestra para la cámara de la toma
def muestra_base(k):
    return max(JUG[k]["edge"] - 0.30, 0.42), -0.1

def lugar_muestra(k, j):
    # 18/12 (6): más adentro y corridas al lado opuesto a la mano, así la mano que queda no tapa ninguna
    r, lc = MUESTRA_POS.get(k, muestra_base(k))
    return P(k, r, TAPA + 0.003, lc + 0.085 * (2 * j - 1)), math.radians(JUG[k]["th"] - 90)

def _rect_grande(o, m):
    pts = _rect2d(o)
    cx = sum(x for x, _ in pts) / 4; cy = sum(y for _, y in pts) / 4
    out = []
    for x, y in pts:
        dx, dy = x - cx, y - cy; d = math.hypot(dx, dy) or 1
        out.append((x + dx / d * m, y + dy / d * m))
    return out

def _dentro(px, py, poli):
    s = None
    for i in range(4):
        x1, y1 = poli[i]; x2, y2 = poli[(i + 1) % 4]
        c = (x2 - x1) * (py - y1) - (y2 - y1) * (px - x1)
        if s is None:
            s = c > 0
        elif (c > 0) != s:
            return False
    return True

def _dist_rect(px, py, poli):
    if _dentro(px, py, poli):
        return 0.0
    best = 9.0
    for i in range(4):
        x1, y1 = poli[i]; x2, y2 = poli[(i + 1) % 4]
        vx, vy = x2 - x1, y2 - y1; L = vx * vx + vy * vy or 1
        t = max(0, min(1, ((px - x1) * vx + (py - y1) * vy) / L))
        best = min(best, math.hypot(px - x1 - t * vx, py - y1 - t * vy))
    return best

TAPAN = set()

def problemas_muestra(cartas, mueven):
    """Con las cartas del tanto ya apoyadas: (choques en la mesa, puntos tapados vistos desde la cámara).
    18/12 (6b): en la sexta prueba un vaso quedaba delante de una carta del tanto y la mano de Claude tapaba otra."""
    choques = []
    objs = {n: CARTA[n][1] for n in cartas}
    nombres = set()
    for o in objs.values():
        nombres.add(o.name); nombres.update(c.name for c in o.children)
    nombres.update(g.name for g in BRILLOS)
    for n, o in objs.items():
        if n not in mueven:
            continue                    # la que se jugó queda donde estaba: solo se controla que se vea
        rg = _rect_grande(o, 0.02)
        for (ox, oy, rr, zt) in OBST:
            if _dist_rect(ox, oy, rg) < rr + 0.06:
                choques.append(f"{n} junto a un vaso o botella")
        for n2, (k2, o2) in CARTA.items():
            if (n2 in objs and n2 in mueven) or n2 == n or o2.location.z < -10 or o2.parent is cam:
                continue
            if abs(o2.location.z - TAPA) < 0.03 and abs(math.sin(o2.rotation_euler.x)) < 0.05 and _se_tocan(rg, _rect2d(o2)):
                choques.append(f"{n} se encima con {n2}")
        if mazo[0].location.z > -10 and _se_tocan(rg, _rect2d(mazo[0])):
            choques.append(f"{n} se encima con el mazo")
    dg = bpy.context.evaluated_depsgraph_get()
    org = cam.matrix_world.translation
    tapados = 0; fuera = 0
    for n, o in objs.items():
        antes_t = tapados
        bpy.context.view_layer.update()
        caras = [c for c in o.children if c.type == "MESH" and abs(c.scale.x - CW) < 1e-6]
        mw = caras[0].matrix_world
        for i in range(7):
            for j in range(7):
                # la cara de la carta y un poco del brillo que la recuadra
                p = mw @ Vector((-0.62 + 1.24 * i / 6, -0.58 + 1.16 * j / 6, 0))
                p = Vector((p.x, p.y, max(p.z, TAPA + 0.004)))
                v = world_to_camera_view(sc, cam, p)
                if not (0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0):
                    fuera += 1; continue
                d = p - org; L = d.length
                hit, loc, nor, idx, ob, mt = sc.ray_cast(dg, org, d.normalized(), distance=L - 0.006)
                if hit and ob.name not in nombres and getattr(ob, "original", ob).name not in nombres:
                    tapados += 1; TAPAN.add(ob.name)
        if n not in mueven:             # la que ya estaba jugada: se perdona una esquinita del brillo
            tapados = antes_t + max(0, tapados - antes_t - 9)
    if fuera:
        TAPAN.add(f"fuera de cuadro x{fuera}")
    return choques, tapados + fuera

def elegir_muestra(tr):
    """Busca dónde apoyar las dos cartas del tanto: sin vasos, botellas, mazo ni otras cartas al lado, y que
    desde la cámara de la toma nada las tape (ni un vaso ni la mano que queda)."""
    k = tr["muestra"]["quien"]; cartas = tr["muestra"]["cartas"]
    r0, l0 = muestra_base(k)
    mejor = None
    for dr in (0.0, -0.05, -0.10, 0.05, -0.15, 0.10, -0.20, -0.08, -0.12, 0.03, 0.08, -0.03):
        for lc in (-0.10, -0.05, 0.0, -0.15, 0.05, 0.10, -0.20, 0.18, -0.26, 0.26, -0.23, 0.22, -0.18, 0.14, -0.30, 0.30):
            r = r0 + dr
            if r < 0.30 or r > JUG[k]["edge"] - 0.17:
                continue
            MUESTRA_POS[k] = (r, lc)
            pl, mv, al, gi = plan_secuencia(tr)
            aplicar(pl, mv, 1.0, 0.0, 0.0, 1.0, cartas)
            TAPAN.clear()
            ch, tp = problemas_muestra(cartas, mv)
            if mv:                      # la mano tiene que llegar sin estirar el brazo
                c_ = sum((CARTA[n_][1].location for n_ in mv), Vector((0, 0, 0))) / len(mv)
                try:
                    alcanza(k, c_ + Vector((0, 0, 0.035)))
                except SystemExit:
                    ch.append("no llega")
            print("  muestra prueba", round(r, 2), lc, len(ch), tp, sorted(TAPAN), ch, flush=True)
            puntaje = 1000 * len(ch) + tp + abs(dr) * 10 + abs(lc - l0) * 10
            if mejor is None or puntaje < mejor[0]:
                mejor = (puntaje, r, lc, ch, tp)
            if (not ch and tp == 0) or not mv:
                break
        if not mv or mejor and not mejor[3] and mejor[4] == 0:
            break
    _, r, lc, ch, tp = mejor
    if not mv:
        ch = []          # las dos ya estaban en la mesa: no hay lugar que elegir (lo que se vea se controla con tp)
    if ch or tp:
        raise SystemExit(f"MUESTRA: no hay lugar limpio para {cartas} de {k}: {ch[:3]} tapados {tp} (tapan: {sorted(TAPAN)[:8]})")
    MUESTRA_POS[k] = (r, lc)
    print(f"muestra de {k}: r {r:.2f} lat {lc:+.2f} (sin choques ni nada que tape)", flush=True)

def plan_secuencia(tr):
    """Poses de ida y vuelta de lo que se mueve: {carta: (pose0, pose1)}, cuánto se levanta y cuánto gira."""
    jug = tr["jugadas"]
    if tr["tipo"] == "tiro":
        vc = tr["carta"]; k = CARTA[vc][0]
        viejo = [n for n in MANOS[k] if n not in jug]
        nuevo = [n for n in viejo if n != vc]
        i = len([x for x in jug if CARTA[x][0] == k])
        dest, yaw = lugar_jugada(k, i)
        plan = {n: (lugar_abanico(k, viejo.index(n), len(viejo)), lugar_abanico(k, nuevo.index(n), len(nuevo)))
                for n in nuevo}
        plan[vc] = (lugar_abanico(k, viejo.index(vc), len(viejo)), (dest, Euler((0, 0, yaw + math.radians(4)))))
        return plan, {vc}, 0.07, 18
    k = tr["muestra"]["quien"]; cartas = tr["muestra"]["cartas"]
    viejo = [n for n in MANOS[k] if n not in jug]
    nuevo = [n for n in viejo if n not in cartas]
    hechas = [n for n in jug if CARTA[n][0] == k]
    plan = {n: (lugar_abanico(k, viejo.index(n), len(viejo)), lugar_abanico(k, nuevo.index(n), len(nuevo)))
            for n in nuevo}
    # las dos ya jugadas y al alcance del brazo: las agarra y las separa adelante suyo; si no llega, las señala
    agarra = all(n in hechas for n in cartas)
    if agarra:
        c_ = sum((lugar_jugada(k, hechas.index(n))[0] for n in cartas), Vector((0, 0, 0))) / len(cartas)
        try:
            agarra = alcanza(k, c_ + Vector((0, 0, 0.035))) <= 0.75
        except SystemExit:
            agarra = False
    for j, n in enumerate(cartas):
        if agarra:
            p, y = lugar_jugada(k, hechas.index(n)); p2, y2 = lugar_muestra(k, j)
            plan[n] = ((p, Euler((0, 0, y))), (p2, Euler((0, 0, y2))))
            continue
        if n in hechas:         # 24/12: la que ya está en la mesa no se mueve: se ilumina donde está
            p, y = lugar_jugada(k, hechas.index(n)); ini = (p, Euler((0, 0, y)))
            plan[n] = (ini, ini)
            continue
        ini = lugar_abanico(k, viejo.index(n), len(viejo))
        en_mano = [c_ for c_ in cartas if c_ not in hechas]
        p, y = lugar_muestra(k, j if len(en_mano) == 2 else 0.5)
        plan[n] = (ini, (p, Euler((0, 0, y))))
    return plan, (set(cartas) if agarra else {n for n in cartas if n not in hechas}), (0.035 if agarra else 0.06), 0

def _mat_torso(k, t):
    """t de 0 (sentado derecho) a 1 (volcado sobre la mesa): se inclina desde la cadera, se corre y adelanta el hombro libre."""
    piv = P(k, None, 0.6)
    ad = -U(k)                                                 # para adelante: hacia la mesa
    eje = Vector((0, 0, 1)).cross(ad).normalized()
    incl = Matrix.Rotation(math.radians(INCL_MAX) * t, 4, eje)
    giro = Matrix.Rotation(-math.radians(GIRO_MAX) * t, 4, Vector((0, 0, 1)))
    # el hombro libre (a su lateral -0,19) tiene que ir para adelante; si el giro lo lleva para atrás, se da vuelta
    h = -0.19 * V(k)
    if (giro @ h).dot(ad) < (Matrix.Rotation(math.radians(GIRO_MAX) * t, 4, Vector((0, 0, 1))) @ h).dot(ad):
        giro = giro.inverted()
    return Matrix.Translation(piv + ad * CORRE_MAX * t + Vector((0, 0, LEVANTA * t))) @ incl @ giro @ Matrix.Translation(-piv)

def _toca(h, c, m, vasos=True):
    """¿El brazo hombro-codo-mano roza la mesa o (vasos=True) un vaso o una botella?"""
    for p0, p1, n_ in ((h, c, 20), (c, m, 30)):
        for i in range(n_ + 1):
            p = p0.lerp(p1, i / n_)
            if abs(p.x) < MESA_X and abs(p.y) < MESA_Y and p.z < TAPA + 0.034:
                return True
            if vasos and any(math.hypot(p.x - ox, p.y - oy) < rr + 0.035 and p.z - 0.03 < zt for ox, oy, rr, zt in OBST):
                return True
    return False

def _codo(b, h, m):
    """Dos tramos de largo fijo del hombro h a la mano m, con el codo para afuera (y arriba de la mesa si pasa el borde)."""
    d = m - h; L = d.length
    if L > 2 * TRAMO * 0.998:
        raise SystemExit(f"BRAZO: la mano queda a {L:.3f} m del hombro y el brazo mide {2 * TRAMO:.3f}")
    u_ = d.normalized()
    k = b["k"]
    af = b["lado"] * V(k) + Vector((0, 0, -0.9))
    af = (af - u_ * af.dot(u_)).normalized()
    c = (h + m) / 2 + af * math.sqrt(max(TRAMO ** 2 - (L / 2) ** 2, 0))
    med, rad = (h + m) / 2, math.sqrt(max(TRAMO ** 2 - (L / 2) ** 2, 0))
    b["g_uso"] = 0
    if b.get("g") is not None:          # giro del codo ya suavizado para toda la secuencia
        sube = 1 if (Matrix.Rotation(0.1, 3, u_) @ af).z > af.z else -1
        return h, med + (Matrix.Rotation(math.radians(sube * b["g"]), 3, u_) @ af) * rad, m
    if _toca(h, c, m):       # el codo gira para arriba lo justo para que el brazo no toque la mesa ni un vaso
        sube = 1 if (Matrix.Rotation(0.1, 3, u_) @ af).z > af.z else -1
        for lim in (True, False):           # primero sin tocar nada; si no hay, por lo menos fuera de la mesa
            g_ = next((g for g in range(3, 130, 3)
                       if not _toca(h, med + (Matrix.Rotation(math.radians(sube * g), 3, u_) @ af) * rad, m, lim)), None)
            if g_ is not None:
                b["g_uso"] = g_
                c = med + (Matrix.Rotation(math.radians(sube * g_), 3, u_) @ af) * rad; break
    return h, c, m

def _brazo(b, h, m):
    _, c, _ = _codo(b, h, m)
    b["codo"].location = c; b["guante"].location = m
    for o, p, q in ((b["a"], h, c), (b["b"], c, m)):
        o.location = (p + q) / 2; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.scale = (1, 1, 1)

def alcanza(k, pos):
    """Cuánto hay que volcar el torso (0 a 1) para que la mano libre llegue a pos sin estirar el brazo."""
    b = BRAZOS[k]["libre"]; m = Vector(pos); b["k"] = k
    for i in range(0, 101):
        t = i / 100
        h = _mat_torso(k, t) @ b["hombro"]
        if (h - m).length <= 2 * TRAMO * 0.97 and not _toca(*_codo(b, h, m), vasos=False):
            return t
    raise SystemExit(f"BRAZO de {k}: no llega a {tuple(round(x, 2) for x in m)} ni volcado sobre la mesa")

def poner_brazo(k, pos=None, t=0.0):
    """La mano libre de k en pos (o en su lugar de siempre) con el torso volcado t: se mueven hombros, cuello y cabeza."""
    T = _mat_torso(k, t)
    for o, m0 in TORSO[k]:
        o.matrix_world = T @ m0
    g = CARAS[k]["grupo"]
    if "reposo" not in CARAS[k]:
        CARAS[k]["reposo"] = g.location.copy()
    r0 = CARAS[k]["reposo"] if t else Vector((CARAS[k]["reposo"].x, CARAS[k]["reposo"].y, g.location.z))
    g.location = T @ r0 if t else r0
    for nm in ("libre", "abanico"):
        b = BRAZOS[k][nm]; b["k"] = k
        _brazo(b, T @ b["hombro"], Vector(pos) if (nm == "libre" and pos is not None) else b["mano"])

def validar_brazos(donde):
    """Largo de cada tramo, medido en la escena, y ninguna mano ni antebrazo adentro de un vaso o de la mesa."""
    bpy.context.view_layer.update()
    for k, bs in BRAZOS.items():
        for nm, b in bs.items():
            for o in (b["a"], b["b"]):
                assert abs(o.dimensions.z * 1 - TRAMO) < 0.004 or abs(o.scale.z - 1) < 1e-4, (donde, k, nm, "brazo estirado")
            h = b["a"].matrix_world @ Vector((0, 0, -TRAMO / 2)); c = b["codo"].matrix_world.translation
            m = b["guante"].matrix_world.translation
            assert (h - c).length < TRAMO + 0.002 and (c - m).length < TRAMO + 0.002, (donde, k, nm, "brazo desarmado")
            hs = min((o_.matrix_world.translation - h).length for o_, _ in TORSO[k])
            assert hs < 0.01, (donde, k, nm, "el hombro no está pegado al cuerpo", round(hs, 3))
            if nm == "libre":
                for i in range(21):
                    p = c.lerp(m, i / 20)
                    if abs(p.x) < MESA_X and abs(p.y) < MESA_Y and p.z < TAPA + 0.02:
                        raise SystemExit(f"BRAZO: {donde}: el brazo de {k} se mete en la mesa: hombro {[round(x, 2) for x in h]} codo {[round(x, 2) for x in c]} mano {[round(x, 2) for x in m]}")
                    for ox, oy, rr, zt in OBST:
                        if math.hypot(p.x - ox, p.y - oy) < rr + 0.03 and p.z - 0.03 < zt:
                            return f"{k} pasa por un vaso o botella ({ox:.2f},{oy:.2f})"
    return None

for _k in ORDEN:
    poner_brazo(_k)
print("brazos:", validar_brazos("reposo") or "OK", flush=True)

U_VA, U_DEJA = 0.28, 0.68        # en qué momento la mano llega a las cartas y cuándo las suelta
def mano_muestra(plan, mover, u):
    """22/12 (Valentín): al mostrar los tantos, el personaje agarra las cartas y las pone en la mesa.
    u 0-0.22: la mano va hasta las cartas; 0.22-0.75: las lleva; 0.75-1: vuelve. Devuelve (u de las cartas, mano)."""
    uc = min(max((u - U_VA) / (U_DEJA - U_VA), 0.0), 1.0)
    if not mover:       # 24/12: las dos ya están en la mesa: las señala con la mano hasta donde llega el brazo, sin tocarlas
        k_ = CARTA[next(iter(plan))][0]
        ps = [CARTA[n][1].location for n in mano_muestra.cartas]
        c0 = sum(ps, Vector((0, 0, 0))) / len(ps)
        h_ = BRAZOS[k_]["libre"]["hombro"]
        for i in range(100):
            q_ = h_.lerp(c0, 1 - i / 100); q_.z = TAPA + 0.075
            if (q_ - c0).length < 0.16 and i < 60:
                continue                # que la mano no tape las cartas que muestra
            try:
                if alcanza(k_, q_) > 0.6:
                    continue
            except SystemExit:
                continue
            break
        return uc, lambda v: q_.copy()
    def centro(v):
        ps = [mezcla(plan[n][0], plan[n][1], v, 0.0, 0.0, salida=True)[0] for n in mover]
        c = sum(ps, Vector((0, 0, 0))) / len(ps)
        return Vector((c.x, c.y, c.z + 0.035))
    return uc, centro

mano_muestra.tope = None

def aplicar(plan, mover, u, alto, giro, brillo=0.0, cartas_brillo=()):
    for n, (a, b) in plan.items():
        p, r_ = mezcla(a, b, u, alto if n in mover else 0.0, giro if n in mover else 0.0, salida=n in mover)
        o = CARTA[n][1]; o.location = p; o.rotation_euler = r_
    for j, g in enumerate(BRILLOS):
        if j < len(cartas_brillo) and brillo > 0:
            o = CARTA[cartas_brillo[j]][1]
            g.location = (o.location.x, o.location.y, TAPA + 0.0008)
            g.rotation_euler = (0, 0, o.rotation_euler.z)
        else:
            g.location = (0, 0, -20)
    if BRILLOS:
        BRILLO_EM.inputs[1].default_value = 14.0 * brillo
    bpy.context.view_layer.update()

def _pixeles(pts):
    out = []
    for p in pts:
        v = world_to_camera_view(sc, cam, p)
        if v.z > 0:
            out.append((v.x * W, (1 - v.y) * H))
    return out

def _puntos_mueven(objs):
    pts = []
    for o in objs:
        for p in _esquinas(o, 3):
            pts.append(p)
            if p.z > TAPA and SOL_D.z < 0:
                pts.append(p + SOL_D * ((TAPA - p.z) / SOL_D.z))
    return pts

def _cuerpo_entero(k):
    """Todo lo que se mueve cuando k se vuelca sobre la mesa: torso, los dos brazos y la cabeza con lo que lleva puesto."""
    bs = [o for b in BRAZOS[k].values() for o in (b["a"], b["b"], b["codo"], b["guante"])]
    return [o for o, _ in TORSO[k]] + bs + [o for o in CARAS[k]["grupo"].children_recursive if o.type in ("MESH", "FONT") and not o.hide_render]

def secuencia(tr):
    if tr["tipo"] == "muestra":
        elegir_muestra(tr)
    plan, mover, alto0, giro = plan_secuencia(tr)
    quien = tr["muestra"]["quien"] if tr["tipo"] == "muestra" else None
    def estado(u, alto_, brillo=0.0, cb_=()):
        """Aplica el cuadro u; en la muestra, con la mano que agarra y lleva las cartas."""
        if quien is None:
            aplicar(plan, mover, u, alto_, giro, brillo, cb_)
            return
        uc, centro = mano_muestra(plan, mover, u)
        aplicar(plan, mover, uc, alto_, giro, brillo, cb_)
        reposo = BRAZOS[quien]["libre"]["mano"]
        if u < U_VA:
            e = ease(u / U_VA); m_ = reposo.lerp(centro(0.0), e) + Vector((0, 0, 0.05 * math.sin(math.pi * e))); cuerpo = e
        elif u < U_DEJA:
            c = centro(uc); cuerpo = 1.0
            m_ = Vector((c.x, c.y, CARTA[next(iter(mover))][1].location.z + 0.035)) if mover else c
        else:
            e = ease((u - U_DEJA) / (1 - U_DEJA)); cuerpo = 1 - e
            m_ = centro(1.0).lerp(reposo, e) + Vector((0, 0, 0.06 * math.sin(math.pi * e)))
        # 24/12: el cuerpo acompaña a la mano: arranca con ella, llega volcado y vuelve a sentarse
        if not mano_muestra.tope:
            mano_muestra.tope = max(alcanza(quien, centro(v / 12)) for v in range(13))
        bl = BRAZOS[quien]["libre"]; bl["g"] = None
        vuelco = max(alcanza(quien, m_), min(1.0, mano_muestra.tope * 1.02) * cuerpo)
        if mano_muestra.giros:
            bl["g"] = mano_muestra.giros[min(len(mano_muestra.giros) - 1, int(round(u * (len(mano_muestra.giros) - 1))))]
        poner_brazo(quien, m_, vuelco)
        bpy.context.view_layer.update()
    mano_muestra.tope = None
    mano_muestra.cartas = tr["muestra"]["cartas"] if quien else ()
    mano_muestra.giros = None
    N = tr["frames"]
    muestra = tr["tipo"] == "muestra"
    cb = tr["muestra"]["cartas"] if muestra else ()
    def br(u):
        return min(max((u - 0.8) / 0.2, 0), 1) if muestra else 0.0
    alto = None
    for alt in (alto0, alto0 * 2, alto0 * 3, alto0 * 4):
        mal = []; rec = []
        if quien:           # el giro del codo se calcula para toda la secuencia y se suaviza: nada pega saltos
            bl = BRAZOS[quien]["libre"]; bl["g"] = None; gs = []; mano_muestra.giros = None
            for f in range(N + 1):
                estado(f / N, alt); gs.append(bl["g_uso"])
            W_ = 7
            pico = [max(gs[max(0, i_ - W_):i_ + W_ + 1]) for i_ in range(N + 1)]
            mano_muestra.giros = [sum(pico[max(0, i_ - W_):i_ + W_ + 1]) / len(pico[max(0, i_ - W_):i_ + W_ + 1]) for i_ in range(N + 1)]
        for f in range(N + 1):
            estado(f / N, alt)
            if quien:
                b_ = BRAZOS[quien]["libre"]
                rec.append([x.copy() for x in (b_["codo"].location, b_["guante"].location, CARAS[quien]["grupo"].location)])
            mal += errores_cartas(mover)
            if quien:
                pasa = validar_brazos(tr["out"])
                if pasa and alt < alto0 * 4:
                    mal.append(pasa)
        if not mal:
            alto = alt; break
        print("secuencia con arco", alt, "no pasa:", sorted(set(mal))[:3], flush=True)
    if alto is None:
        raise SystemExit(f"VALIDACIÓN DE CARTAS FALLÓ en {tr['out']}: " + "; ".join(sorted(set(mal))))
    if quien:       # nada pega saltos de un cuadro al otro (codo, mano y cabeza)
        salto = [max((p[i_] - q[i_]).length for p, q in zip(rec, rec[1:])) for i_ in range(3)]
        print("saltos codo/mano/cabeza por cuadro:", [round(x, 3) for x in salto], "torso", round(mano_muestra.tope, 2), flush=True)
        if salto[0] > 0.0615 or salto[1] > 0.075 or salto[2] > 0.045:
            raise SystemExit(f"BRAZO: {tr['out']}: movimiento a los saltos {salto}")
    if os.environ.get("SOLO_VALIDAR"):
        print("VALIDADO", tr["out"], "arco", alto, "torso", mano_muestra.tope, flush=True)
        return
    objs = [CARTA[n][1] for n in plan]
    pts = []
    for f in range(N + 1):
        estado(f / N, alto, br(f / N), cb)
        pts += _puntos_mueven(objs)
        if quien:       # el brazo que se mueve (y donde está quieto) entra en el recorte
            for o_ in _cuerpo_entero(quien):
                for e_ in o_.bound_box:
                    p_ = o_.matrix_world @ Vector(e_); pts.append(p_)
                    if p_.z > TAPA and SOL_D.z < 0:
                        q_ = p_ + SOL_D * ((TAPA - p_.z) / SOL_D.z)
                        if abs(q_.x) < MESA_X and abs(q_.y) < MESA_Y:
                            pts.append(q_)
        for g in BRILLOS:
            if g.location.z > -10:
                pts += [g.matrix_world @ Vector((x, y, 0)) for x in (-0.5, 0.5) for y in (-0.5, 0.5)]
    px = _pixeles(pts)
    m = 70
    x0 = max(0, int(min(p[0] for p in px)) - m); x1 = min(W, int(max(p[0] for p in px)) + m)
    y0 = max(0, int(min(p[1] for p in px)) - m); y1 = min(H, int(max(p[1] for p in px)) + m)
    base = tr["out"][:-5]
    if muestra and tr.get("mesa") and not os.path.exists(tr["mesa"]):
        estado(1.0, alto, 1.0, cb)
        validar_cartas(tr["mesa"])
        r.use_border = False
        r.filepath = tr["mesa"]
        bpy.ops.render.render(write_still=True)
    r.use_border = True; r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = x0 / W, x1 / W
    r.border_min_y, r.border_max_y = (H - y1) / H, (H - y0) / H
    for f in range(N):
        u = (f + 1) / N
        estado(u, alto, br(u), cb)
        r.filepath = f"{base}_{f:02d}.png"
        bpy.ops.render.render(write_still=True)
    r.use_border = False
    if quien:
        BRAZOS[quien]["libre"]["g"] = None
        poner_brazo(quien)
    extra = {}
    if muestra:
        l_ = [CARTA[n_][1].location for n_ in cb]
        extra = dict(centro=[(l_[0][i_] + l_[1][i_]) / 2 for i_ in range(3)], separadas=(l_[0] - l_[1]).length, r=MUESTRA_POS[tr["muestra"]["quien"]][0], lat=MUESTRA_POS[tr["muestra"]["quien"]][1])
    json.dump(dict(x0=x0, y0=y0, x1=x1, y1=y1, frames=N, alto=alto, **extra), open(tr["out"], "w"))
    print("secuencia OK", tr["out"], (x0, y0, x1, y1), flush=True)

def cam_lenta(dest, k, excluir):
    """Cámara baja y cerca del lugar donde cae la carta, del lado de enfrente del que tira; busca un lugar desde el que
    nada tape la carta (vasos, botellas, manos)."""
    mejor = None
    for lat in (0.22, -0.22, 0.34, -0.34, 0.1, -0.1, 0.46, -0.46):
        for atras, alto in ((0.62, 0.46), (0.55, 0.55), (0.7, 0.4), (0.5, 0.65)):
            loc = Vector(dest) - U(k) * atras + V(k) * lat + Vector((0, 0, alto))
            if any(math.hypot(loc.x - ox, loc.y - oy) < rr + 0.12 and loc.z < zt + 0.1 for ox, oy, rr, zt in OBST):
                continue
            dg = bpy.context.evaluated_depsgraph_get()
            tap = 0
            for dx, dy in ((0, 0), (0.05, 0.08), (-0.05, 0.08), (0.05, -0.08), (-0.05, -0.08)):
                p = Vector(dest) + Vector((dx, dy, 0.004)); d = p - loc
                hit, l_, n_, i_, ob, m_ = sc.ray_cast(dg, loc, d.normalized(), distance=d.length - 0.01)
                tap += bool(hit and ob.name not in excluir)
            if mejor is None or tap < mejor[0]:
                mejor = (tap, loc)
            if tap == 0:
                return loc, 0
    return mejor[1], mejor[0]

def lenta(tr):
    """23/12 (Valentín, mejorar escenas): la carta que define, de cerca y en cámara lenta, con el que la tira atrás."""
    plan, mover, alto, giro = plan_secuencia(dict(tr, tipo="tiro"))
    N = tr["frames"]; vc = tr["carta"]; k = CARTA[vc][0]
    f0, f1 = tr.get("rango", (0, N))
    for alt in (0.1, 0.16, 0.24, 0.34):
        mal = []
        for f in range(N + 1):
            aplicar(plan, mover, f / N, alt, giro); mal += errores_cartas(mover)
        if not mal:
            alto = alt; break
    else:
        raise SystemExit(f"VALIDACIÓN DE CARTAS FALLÓ en {tr['out']}: " + "; ".join(sorted(set(mal))))
    aplicar(plan, mover, 1.0, alto, giro)
    dest = CARTA[vc][1].location.copy()
    exc = {c.name for c in CARTA[vc][1].children} | {CARTA[vc][1].name}
    loc, tap = cam_lenta(dest, k, exc)
    print("lenta", tr["out"], "cámara", [round(x, 2) for x in loc], "tapados", tap, flush=True)
    base = tr["base"]
    for f in range(f0, f1):
        u = (f + 1) / N
        aplicar(plan, mover, u, alto, giro)
        e = ease(u)
        l2 = loc + (dest - loc) * 0.1 * e                       # empuja apenas hacia la carta
        # arranca abierto, con la cara del que la tira, y se va cerrando sobre la carta
        w_ = 1 - ease(min(1.0, u / 0.8))
        mira = (dest + Vector((0, 0, 0.03))).lerp(P(k, None, 1.22), 0.62 * w_)
        cam.location = l2
        cam.rotation_euler = (mira - l2).to_track_quat("-Z", "Y").to_euler()
        cd.lens = 34 - 11 * w_; cd.dof.use_dof = True
        cd.dof.focus_distance = (CARTA[vc][1].location - l2).length; cd.dof.aperture_fstop = 5.6
        r.filepath = f"{base}_{f:02d}.png"
        bpy.ops.render.render(write_still=True)
    json.dump(dict(frames=N, tapados=tap), open(tr["out"], "w"))

def _vidrio(o):
    for m_ in getattr(o.data, "materials", []) or []:
        b_ = m_ and m_.node_tree and m_.node_tree.nodes.get("Principled BSDF")
        if b_ and (b_.inputs["Transmission Weight"].default_value > 0 or b_.inputs["Alpha"].default_value < 1):
            return True
    return False

_CAPA = []
def capa(c):
    """23/12: la cabeza y el fondo por separado, así en el montaje la cabeza se mueve suave a 60 cuadros.
    ("fondo", k): todo menos la cabeza de k (que igual hace sombra). ("cabeza", k): solo su cabeza, con transparencia, sin
    recortarle el cuello ni los hombros. ("cuerpo", k): solo su cuerpo: va encima de la cabeza (el pelo queda atrás)."""
    for o, vc_, ho, hr in _CAPA:
        o.visible_camera = vc_; o.is_holdout = ho; o.hide_render = hr
    _CAPA.clear()
    r.film_transparent = False
    r.image_settings.color_mode = "RGB"
    if not c:
        return
    modo, k = c
    propios = set(CARAS[k]["grupo"].children_recursive) | {CARAS[k]["grupo"]}
    del_cuerpo = {p_ + k for p_ in ("cuerpo_", "guante_", "bufanda_", "raya_")}        # la bufanda queda quieta con el cuerpo
    suyo = lambda o: any(m_ and m_.name.split(".")[0] in del_cuerpo for m_ in getattr(o.data, "materials", []) or [])
    propios = {o for o in propios if o.type == "EMPTY" or not suyo(o)}
    for o in sc.objects:
        if o.type in ("LIGHT", "CAMERA", "EMPTY"):
            continue
        cab, cue = o in propios, suyo(o)
        ver = not cab if modo == "fondo" else cab if modo == "cabeza" else cue
        if ver:
            continue
        _CAPA.append((o, o.visible_camera, o.is_holdout, o.hide_render))
        if modo == "cabeza" and cue:
            o.hide_render = True            # sin el cuerpo: si no, la parte del pelo que él tapa sale negra al girar la cabeza
        elif modo == "fondo" or (modo == "cuerpo" and cab) or _vidrio(o):      # el vidrio como recorte deja una mancha con ruido
            o.visible_camera = False
        else:
            o.is_holdout = True
    if modo != "fondo":
        r.film_transparent = True
        r.image_settings.color_mode = "RGBA"

import os as _os
for tr in TRAB:
    if _os.path.exists(tr["out"]):
        continue
    cy.samples = tr.get("muestras", MUESTRAS)
    jugadas = tr.get("jugadas", [])
    repartido = tr.get("repartido", True)
    rt = tr.get("reparto_t")
    camn = tr["cam"]
    MAZO_POS = tuple(tr.get("mazo", MAZO_POS))      # 17/12 (2): el mazo queda al lado de quien reparte
    MAZO_YAW = math.radians(tr.get("mazo_yaw", math.degrees(MAZO_YAW)))
    if not isinstance(camn, str):
        camn = [tuple(camn[0]), tuple(camn[1]), camn[2]]
    pov = camn[4:].split("_")[0] if isinstance(camn, str) and camn.startswith("POV_") else None
    vuelo = tr.get("vuelo")
    vc = vuelo["carta"] if vuelo else None
    for _k, _o in CARTA.values():
        _o.parent = None
        _o.location = (0, 0, -20)
    # caras: en primera persona todos miran al dueño de los ojos; si no, al centro (o a quien diga "mira")
    for k in ORDEN:
        dest = tr.get("mira", {}).get(k)
        if dest:
            dest = CAMS[dest][0] if dest in CAMS else tuple(P(dest))
        elif pov and k != pov:
            dest = tuple(P(pov))
        elif isinstance(camn, str) and (camn.startswith("CU_") or camn.startswith("SENA_") or camn.startswith("OTS_")) and camn.split("_", 1)[1] == k:
            dest = CAMS[camn][0]
        else:
            dest = (0, 0, 0)
        mirar(k, dest)
    # cartas
    for k in ORDEN:
        quedan = [n for n in MANOS[k] if n not in jugadas and n != vc]
        if k in tr.get("sin_cartas", []):
            quedan = []
        if k in tr.get("boca_abajo", []):
            # 22/12 (Valentín): se fueron al mazo: dan vuelta las cartas que les quedan, sin mostrarlas
            for idx, n in enumerate(quedan):
                pos, yaw = lugar_mesa(k, idx)
                poner(CARTA[n][1], pos, yaw, False)
            quedan = []
        if rt is not None:
            for idx, n in enumerate(MANOS[k]):
                ordr = tr.get("orden_reparto", ORDEN)      # 17/12 (3): arranca por el que es mano
                orden = idx * len(ordr) + ordr.index(k)
                u = min(max((rt * (3 * len(ordr) + 1) - orden) / 1.5, 0), 1)
                if u <= 0:
                    continue
                pos, yaw = lugar_mesa(k, idx)
                ini = Vector((MAZO_POS[0], MAZO_POS[1], MESA_Z + 0.04))
                e = ease(u)
                C = desvio_reparto(ini, pos)
                if C is None:
                    p = ini.lerp(pos, e)
                else:       # 22/12: la carta rodea el vaso o la botella que tiene en el camino (curva en el plano)
                    p = (1 - e) ** 2 * ini + 2 * (1 - e) * e * C + e * e * pos
                poner(CARTA[n][1], p + Vector((0, 0, 0.2 * math.sin(math.pi * u))), MAZO_YAW + (yaw - MAZO_YAW) * e, False)
        elif repartido and k != pov:
            for i, n in enumerate(quedan):
                pos, rot = lugar_abanico(k, i, len(quedan))
                CARTA[n][1].location = pos; CARTA[n][1].rotation_euler = rot
        elif repartido and k == pov:
            lado = 1 if ORDEN.index(k) % 2 == 0 else -1
            for i, n in enumerate(quedan):
                o = CARTA[n][1]; a = i - (len(quedan) - 1) / 2
                o.parent = cam
                o.location = tuple(ESC * v for v in (lado * 0.36 + a * 0.1, -0.33 + abs(a) * 0.02, -1.12 - 0.006 * i))
                o.rotation_euler = (math.radians(-12), math.radians(a * -6), math.radians(-a * 11 - lado * 4))
        hechas = [n for n in jugadas if CARTA[n][0] == k]
        for i, n in enumerate(hechas):
            pos, yaw = lugar_jugada(k, i)
            poner(CARTA[n][1], pos, yaw)
    MZ0 = TAPA + 0.003 if ESC < 1 else MESA_Z
    for i, o in enumerate(mazo):
        o.location = (MAZO_POS[0], MAZO_POS[1], MZ0 + 0.004 * ESC * i) if (repartido or rt is not None) else (0, 0, -20)
        o.rotation_euler = (math.pi, 0, MAZO_YAW)
        if tr.get("sin_mazo"):
            o.location = (0, 0, -20)
    if not repartido and rt is None:      # antes de repartir: el mazo entero en el medio
        for i, o in enumerate(mazo):
            o.location = (MAZO_POS[0], MAZO_POS[1], MZ0 + 0.004 * ESC * i)
    if vuelo:
        k = CARTA[vc][0]
        i = len([x for x in jugadas if CARTA[x][0] == k])
        dest, yaw_d = lugar_jugada(k, i)
        quedan = [n for n in MANOS[k] if n not in jugadas]
        ini, _ = lugar_abanico(k, quedan.index(vc), len(quedan))
        u = vuelo["t"]; e = ease(u)
        o = CARTA[vc][1]
        o.location = ini.lerp(dest, e) + Vector((0, 0, 0.3 * math.sin(math.pi * u)))
        o.rotation_euler = (math.pi * (1 - e), 0, yaw_d + math.radians(160) * (1 - e))
    for k, c in CARAS.items():
        pz = tr.get("pose", {}).get(k, {})
        c["grupo"].location.z = c["z0"] + 0.2 * pz.get("salto", 0)
        for o in c["gotas"]:
            o.hide_render = not pz.get("sudor", 0)
        for o in c["ojos"]:
            bx, by, bz = o["base"]
            o.location = (bx, by - 0.03 * pz.get("mirada", 0), bz)
        sor = pz.get("sorpresa", 0); son = pz.get("sonrisa", 0)
        b = tr.get("boca", {}).get(k, 0)
        c["bocao"].hide_render = not sor
        c["abierta"].hide_render = not (b and not sor)
        c["sonrisa"].hide_render = not (son and not b and not sor)
        c["cerrada"].hide_render = bool(b or sor or son)
        ce = pz.get("ceja", 0)
        for o in c["cejas"]:
            o.rotation_euler = (0, 0, math.radians(-22 if o["ceja_x"] < 0 else 22) * (1 if ce > 0 else 0))
            o.location.y = 0.2 + (0.045 if (ce < 0 or sor) else 0)
        # 20/12 (de a 6): gestos de las señas. Derecha e izquierda son las del personaje (en la cara, -x es su derecha).
        g = pz.get("gesto")
        c["nariz"].scale = (0.92, 0.72, 0.62) if g == "nariz" else (0.75, 0.9, 0.55)
        for o in c["arrugas"]:
            o.hide_render = g != "nariz"
        for o in c["blancos"]:
            ex = o.location.x
            o.scale = (1, 1.25 * (0.55 if g == "nariz" else 1.18 if g == "cejas" else 1), 0.35)
            o.hide_render = (g == "guino" and ex < 0)
        for o in c["ojos"]:
            o.hide_render = (g == "guino" and o.location.x < 0)
        c["guino"].hide_render = g != "guino"
        if g == "cejas":
            for o in c["cejas"]:
                o.rotation_euler = (0, 0, math.radians(8 if o["ceja_x"] < 0 else -8))
                o.location.y = 0.275
        if g in ("boca_der", "boca_izq", "labio", "trompita"):
            for nm in ("abierta", "sonrisa", "bocao"):
                c[nm].hide_render = True
            c["cerrada"].hide_render = g == "trompita"
            sx = -0.075 if g == "boca_der" else 0.075 if g == "boca_izq" else 0.0
            c["cerrada"].location.x = sx
            c["cerrada"].rotation_euler = (0, 0, math.radians(16 if g == "boca_der" else -16 if g == "boca_izq" else 0))
            c["cerrada"].location.y = -0.125 if g == "labio" else -0.12
            if g == "trompita":
                c["bocao"].hide_render = False
                c["bocao"].scale = (0.5, 0.62, 1.6)
        else:
            c["cerrada"].location.x = 0.0
            c["cerrada"].rotation_euler = (0, 0, 0)
            c["cerrada"].location.y = -0.12
            c["bocao"].scale = (0.9, 1.2, 1)
        c["dientes"].hide_render = g != "labio"
        # 23/12: expresiones nuevas. cara = risa | enojo | picaro; pesta = ojos cerrados; boca 0.5 = a medio abrir;
        # ladeo / cabeceo / giro en grados y mx (para dónde miran los ojos): la cabeza no queda dura cuando habla
        cara = pz.get("cara")
        cerrados = bool(pz.get("pesta")) and cara != "risa"
        for o in c["parpados"]:
            o.hide_render = not cerrados
        for o in c["ojos_risa"]:
            o.hide_render = cara != "risa"
        if cerrados or cara == "risa":
            for o in c["ojos"] + c["blancos"]:
                o.hide_render = True
        for o in c["ojos"]:
            o.location.x += 0.028 * pz.get("mx", 0)
        bocas = {"cerrada", "abierta", "sonrisa", "bocao"}
        c["semi"].hide_render = True
        for o in c["risa"]:
            o.hide_render = True
        c["triste"].hide_render = True
        def solo(*nm):
            for x in bocas:
                c[x].hide_render = x not in nm
        if b == 0.5 and cara != "risa":
            solo(); c["semi"].hide_render = False
        c["sonrisa"].location.x = 0.0; c["sonrisa"].rotation_euler = (0, 0, 0)
        if cara == "risa":
            solo()
            for o in c["risa"]:
                o.hide_render = False
            f_ = {0: 0.62, 0.5: 0.82, 1: 1.0}[b]
            c["risa"][0].scale.y = 0.95 * f_
            c["risa"][2].location.y = -0.07 - 0.115 * f_
            c["risa"][2].hide_render = b == 0
            for o in c["cejas"]:
                o.location.y = 0.235; o.rotation_euler = (0, 0, math.radians(10 if o["ceja_x"] < 0 else -10))
        elif cara == "enojo":
            if not b:
                solo(); c["triste"].hide_render = False
            for o in c["cejas"]:
                o.location.y = 0.178; o.rotation_euler = (0, 0, math.radians(-20 if o["ceja_x"] < 0 else 20))
        elif cara == "picaro":
            if not b:
                solo("sonrisa"); c["sonrisa"].location.x = 0.035; c["sonrisa"].rotation_euler = (0, 0, math.radians(14))
            for o in c["cejas"]:
                iz = o["ceja_x"] < 0
                o.location.y = 0.185 if iz else 0.262; o.rotation_euler = (0, 0, math.radians(-14 if iz else -6))
        gr = c["grupo"]; yaw = gr.rotation_euler.z + math.radians(pz.get("giro", 0))
        gr.rotation_euler = (Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(math.radians(90 + pz.get("cabeceo", 0)), 3, "X")
                             @ Matrix.Rotation(math.radians(pz.get("ladeo", 0)), 3, "Z")).to_euler()
    poner_cam(camn)
    if tr.get("tipo") == "lenta":
        lenta(tr)
        continue
    if tr.get("tipo") in ("tiro", "muestra"):
        secuencia(tr)
        continue
    if tr.get("muestra_fija"):      # toma con las cartas del tanto ya apoyadas y brillando
        elegir_muestra(dict(tr, tipo="muestra", muestra=tr["muestra_fija"]))
        pl, mv, al, gi = plan_secuencia(dict(tr, tipo="muestra", muestra=tr["muestra_fija"]))
        aplicar(pl, mv, 1.0, al, gi, 1.0, tr["muestra_fija"]["cartas"])
    if ESC < 1:
        validar_cartas(tr["out"])
    if os.environ.get("SOLO_VALIDAR"):
        continue
    r.filepath = tr["out"]
    capa(tr.get("capa"))
    bpy.ops.render.render(write_still=True)
    if tr.get("capa") and tr["capa"][0] == "cabeza":     # dónde está el cuello en la imagen: sobre ese punto gira el montaje
        from bpy_extras.object_utils import world_to_camera_view as _w2c
        bpy.context.view_layer.update()
        k = tr["capa"][1]
        q = _w2c(sc, cam, CARAS[k]["grupo"].matrix_world @ Vector((0, -0.36, 0)))
        json.dump([q.x * W, (1 - q.y) * H], open(tr["out"][:-4] + ".json", "w"))
    capa(None)
print("OK", len(TRAB))
