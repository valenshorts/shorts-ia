"""Cosas de la mesa para la cuarta vuelta (18/12): fernet y gaseosa con etiquetas propias (marcas inventadas:
"EL ANCHO", "COLA", "PAMPA"), dos vasos de fernet con coca, paquete de cigarrillos con cenicero, y mate de
calabaza y termo nuevos. Se llama desde escena4.py cuando el guion trae "mesa": 4.

La tapa de la mesa está en z = 0.77; la mesa va de x -0.95..0.95, y -0.66..0.66.
  claude x-, gemini x+, gpt y-, grok y+.
Esquinas: fernet en claude/grok, cigarrillos en gemini/gpt, mate en grok/gemini; claude/gpt libre para la cámara.
"""
import math, os
import bpy, bmesh
from mathutils import Vector, Matrix

AQUI = os.path.dirname(os.path.abspath(__file__))
Z = 0.77

# materiales de la mate vieja que hay que sacar
VIEJOS = {"mate_cuero", "plata", "yerba", "termo", "termo_tapa", "paquete_yerba", "paquete_franja", "plato",
          "bizcochito", "vaso2", "hielo"}


def _mats(o):
    return {s.material.name.split(".")[0] for s in o.material_slots if s.material}


def sacar_mate_viejo():
    for o in list(bpy.data.objects):
        if o.type == "MESH" and _mats(o) & VIEJOS and o.location.z > 0.7:
            bpy.data.objects.remove(o, do_unlink=True)


def _obj(nombre, bm, m, liso=True):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(o)
    if isinstance(m, (list, tuple)):
        for x in m:
            o.data.materials.append(x)
    else:
        o.data.materials.append(m)
    if liso:
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def torno(nombre, perfil, m, loc, n=48, tapa_abajo=True, tapa_arriba=False):
    """Superficie de revolución. perfil = [(radio, z), ...] de abajo hacia arriba."""
    bm = bmesh.new()
    anillos = []
    for r, z in perfil:
        fila = []
        for i in range(n):
            a = 2 * math.pi * i / n
            fila.append(bm.verts.new((r * math.cos(a), r * math.sin(a), z)))
        anillos.append(fila)
    for f0, f1 in zip(anillos, anillos[1:]):
        for i in range(n):
            bm.faces.new((f0[i], f0[(i + 1) % n], f1[(i + 1) % n], f1[i]))
    if tapa_abajo and perfil[0][0] > 0:
        bm.faces.new(list(reversed(anillos[0])))
    if tapa_arriba and perfil[-1][0] > 0:
        bm.faces.new(anillos[-1])
    o = _obj(nombre, bm, m)
    o.location = loc
    return o


def tubo_uv(nombre, r, h, m, loc, n=64, rot_z=0.0):
    """Cilindro abierto con UV de 0 a 1 alrededor (para las etiquetas)."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    ab, ar = [], []
    for i in range(n + 1):
        a = 2 * math.pi * i / n + rot_z
        ab.append(bm.verts.new((r * math.cos(a), r * math.sin(a), 0)))
        ar.append(bm.verts.new((r * math.cos(a), r * math.sin(a), h)))
    for i in range(n):
        f = bm.faces.new((ab[i], ab[i + 1], ar[i + 1], ar[i]))
        for l, (u, v) in zip(f.loops, ((i / n, 0), ((i + 1) / n, 0), ((i + 1) / n, 1), (i / n, 1))):
            l[uv].uv = (u, v)
    o = _obj(nombre, bm, m)
    o.location = loc
    return o


def plano_uv(nombre, w, h, m, loc, rot):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    v = [bm.verts.new(p) for p in ((-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0))]
    f = bm.faces.new(v)
    for l, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l[uv].uv = c
    o = _obj(nombre, bm, m, liso=False)
    o.location = loc; o.rotation_euler = rot
    return o


def caja(nombre, loc, dim, m, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=dim, verts=bm.verts)
    o = _obj(nombre, bm, m, liso=False)
    o.location = loc; o.rotation_euler = rot
    return o


def palito(nombre, p0, p1, r, m, n=16):
    """Cilindro entre dos puntos (bombilla, cigarrillo)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r, depth=d.length)
    o = _obj(nombre, bm, m)
    o.location = (p0 + p1) / 2
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return o


def armar(mat, mat_textura, version=4, vasos=None, botellas=None, sin_puchos=False):
    """version 5 (18/12, quinta prueba): sin mate ni termo, un vaso de fernet por jugador.
    Devuelve los obstáculos (x, y, radio, z de arriba) para validar que ninguna carta los atraviese."""
    sacar_mate_viejo()
    obst = []
    tex = lambda n, f, rug=0.45: _rug(mat_textura(n, os.path.join(AQUI, f)), rug)

    if version >= 6:
        obst += botellas6(mat, tex, botellas)
    else:
        # ------------------------------------------------ fernet (esquina claude/grok)
        vidrio_f = mat("vidrio_fernet4", (0.025, 0.012, 0.006), 0.08)
        fx, fy = -0.80, 0.53
        torno("fernet", [(0.0, 0), (0.040, 0.0), (0.043, 0.006), (0.043, 0.20), (0.040, 0.225), (0.026, 0.255),
                         (0.016, 0.275), (0.0145, 0.31), (0.016, 0.315), (0.0, 0.316)], vidrio_f, (fx, fy, Z))
        tubo_uv("fernet_etiqueta", 0.0436, 0.115, tex("et_fernet", "fernet_et.png"), (fx, fy, Z + 0.05),
                rot_z=math.radians(-45))
        tubo_uv("fernet_cuello", 0.0152, 0.026, tex("et_fernet_c", "fernet_cuello.png"), (fx, fy, Z + 0.28),
                rot_z=math.radians(-45))
        torno("fernet_tapa", [(0.0165, 0), (0.0165, 0.022), (0.0, 0.022)], mat("tapa_f4", (0.45, 0.06, 0.04), 0.35,
              metal=0.4), (fx, fy, Z + 0.305), tapa_arriba=True)

        obst.append((fx, fy, 0.047, Z + 0.33))
        # ------------------------------------------------ gaseosa de 2,25 (al lado)
        cx, cy = -0.66, 0.57
        cola = mat("cola4", (0.03, 0.008, 0.003), 0.06, trans=0.25)
        torno("cola", [(0.0, 0.0), (0.045, 0.0), (0.054, 0.012), (0.055, 0.03), (0.055, 0.24), (0.05, 0.27),
                       (0.03, 0.30), (0.016, 0.325), (0.015, 0.335), (0.0, 0.335)], cola, (cx, cy, Z))
        tubo_uv("cola_etiqueta", 0.0556, 0.075, tex("et_cola", "cola_et.png", 0.3), (cx, cy, Z + 0.12),
                rot_z=math.radians(-60))
        torno("cola_tapa", [(0.017, 0), (0.017, 0.018), (0.0, 0.018)], mat("tapa_cola4", (0.75, 0.04, 0.04), 0.4),
              (cx, cy, Z + 0.333), tapa_arriba=True)

        obst.append((cx, cy, 0.059, Z + 0.36))
    # ------------------------------------------------ vasos de fernet con coca
    vaso = mat("vaso4", (0.95, 0.95, 0.95), 0.03, trans=0.95)
    fc = mat("fernet_coca4", (0.06, 0.02, 0.008), 0.08, trans=0.15)
    espuma = mat("espuma4", (0.62, 0.42, 0.26), 0.85)
    hielo = mat("hielo4", (0.88, 0.94, 1.0), 0.05, trans=0.7)
    # v5: uno por jugador, del lado de la mano izquierda (lejos del abanico y del mazo)
    VASOS = (((-0.80, 0.36), (-0.36, -0.51), (0.80, -0.36), (0.36, 0.51)) if version >= 5
             else ((-0.52, 0.56), (0.40, -0.58)))
    if vasos:                    # 20/12: de a 6, los vasos los ubica escena6.py (uno por jugador)
        VASOS = tuple(vasos)
    for i, (x, y) in enumerate(VASOS):
        obst.append((x, y, 0.05, Z + 0.19))
        torno(f"vaso{i}", [(0.0, 0), (0.036, 0.0), (0.037, 0.004), (0.046, 0.17), (0.044, 0.17), (0.034, 0.006),
                           (0.0, 0.006)], vaso, (x, y, Z), tapa_abajo=False)
        torno(f"fc{i}", [(0.0, 0), (0.034, 0.0), (0.0425, 0.13), (0.0, 0.13)], fc, (x, y, Z + 0.007))
        torno(f"esp{i}", [(0.0, 0), (0.0425, 0.0), (0.043, 0.012), (0.03, 0.02), (0.0, 0.022)], espuma,
              (x, y, Z + 0.137))
        for k in range(2):
            caja(f"hielo{i}{k}", (x - 0.012 + 0.024 * k, y + 0.006 * (k - 0.5), Z + 0.15), (0.022, 0.022, 0.02),
                 hielo, rot=(0.3, 0.2, 0.7 * k))

    if sin_puchos:               # 20/12: de a 6 no hay lugar para el cenicero
        print("mesa de a 6: fernet, gaseosa y", len(VASOS), "vasos")
        return obst
    # ------------------------------------------------ cigarrillos (esquina gemini/gpt)
    px, py = 0.80, -0.53
    blanco = mat("pucho_blanco", (0.95, 0.94, 0.9), 0.6)
    caja("puchos", (px, py, Z + 0.011), (0.056, 0.088, 0.022), mat("puchos_caja", (0.92, 0.91, 0.87), 0.5),
         rot=(0, 0, math.radians(20)))
    plano_uv("puchos_frente", 0.056, 0.088, tex("et_puchos", "puchos_frente.png", 0.5), (px, py, Z + 0.0222),
             (0, 0, math.radians(20)))
    filtro = mat("filtro", (0.82, 0.5, 0.2), 0.6)
    rz = math.radians(20)
    d = Vector((-math.sin(rz), math.cos(rz), 0))
    for k, off in enumerate((0.012, -0.004)):
        base = Vector((px, py, Z + 0.006)) + Vector((math.cos(rz), math.sin(rz), 0)) * off + d * 0.03
        palito(f"pucho{k}", base, base + d * (0.06 + 0.02 * k), 0.0042, blanco)
        palito(f"filtro{k}", base + d * (0.06 + 0.02 * k), base + d * (0.08 + 0.02 * k), 0.0043, filtro)

    obst.append((px, py, 0.06, Z + 0.03))
    # cenicero de vidrio con una colilla y uno prendido apoyado
    ax, ay = 0.57, -0.55
    vidrio_c = mat("cenicero", (0.75, 0.82, 0.8), 0.05, trans=0.85)
    torno("cenicero", [(0.0, 0), (0.055, 0.0), (0.062, 0.022), (0.05, 0.024), (0.042, 0.008), (0.0, 0.008)],
          vidrio_c, (ax, ay, Z))
    torno("ceniza", [(0.0, 0), (0.03, 0.0), (0.0, 0.004)], mat("ceniza", (0.35, 0.34, 0.33), 0.9),
          (ax, ay, Z + 0.008))
    palito("colilla", (ax - 0.02, ay + 0.005, Z + 0.012), (ax + 0.005, ay - 0.012, Z + 0.012), 0.0042, filtro)
    a = math.radians(140)
    p_borde = Vector((ax + 0.058 * math.cos(a), ay + 0.058 * math.sin(a), Z + 0.026))
    afuera = Vector((math.cos(a), math.sin(a), 0))
    palito("prendido", p_borde - afuera * 0.035 + Vector((0, 0, -0.006)), p_borde + afuera * 0.03, 0.0042, blanco)
    palito("prendido_f", p_borde + afuera * 0.03, p_borde + afuera * 0.05, 0.0043, filtro)
    palito("brasa", p_borde - afuera * 0.04 + Vector((0, 0, -0.007)), p_borde - afuera * 0.034 + Vector((0, 0, -0.006)),
           0.0044, mat("brasa", (0.9, 0.25, 0.05), 0.5, emis=((1.0, 0.3, 0.05), 6.0)))

    obst.append((ax, ay, 0.066, Z + 0.035))
    if version >= 5:
        print("mesa v5: fernet, gaseosa, 4 vasos, cigarrillos y cenicero (sin mate)")
        return obst
    # ------------------------------------------------ mate de calabaza y termo (esquina grok/gemini)
    mx, my = 0.62, 0.50
    calabaza = mat("calabaza", (0.33, 0.17, 0.07), 0.55)
    torno("mate", [(0.0, 0), (0.022, 0.0), (0.04, 0.012), (0.052, 0.035), (0.055, 0.06), (0.05, 0.085),
                   (0.04, 0.103), (0.034, 0.115)], calabaza, (mx, my, Z))
    alpaca = mat("alpaca", (0.82, 0.82, 0.84), 0.22, metal=1.0)
    torno("virola", [(0.033, 0.0), (0.036, 0.0), (0.037, 0.018), (0.0345, 0.022), (0.031, 0.02)], alpaca,
          (mx, my, Z + 0.105), tapa_abajo=False)
    torno("yerba", [(0.0, 0), (0.032, 0.0), (0.0, 0.004)], mat("yerba4", (0.33, 0.45, 0.12), 0.95),
          (mx, my, Z + 0.112))
    b0 = Vector((mx + 0.006, my - 0.004, Z + 0.07))
    b1 = Vector((mx - 0.035, my + 0.028, Z + 0.25))
    palito("bombilla", b0, b1, 0.0038, alpaca)
    palito("bombilla_pico", b1, b1 + (b1 - b0).normalized() * 0.012 + Vector((-0.012, 0.004, 0.0)), 0.0042, alpaca)

    tx, ty = 0.84, 0.48
    acero = mat("acero_termo", (0.62, 0.64, 0.66), 0.32, metal=1.0)
    negro = mat("termo_negro", (0.04, 0.04, 0.045), 0.5)
    torno("termo", [(0.0, 0), (0.042, 0.0), (0.045, 0.006), (0.045, 0.235), (0.041, 0.25)], acero, (tx, ty, Z))
    torno("termo_cuello", [(0.041, 0.0), (0.032, 0.02), (0.03, 0.03)], negro, (tx, ty, Z + 0.25),
          tapa_abajo=False)
    torno("termo_tapon", [(0.03, 0.0), (0.033, 0.0), (0.035, 0.06), (0.0, 0.062)], negro, (tx, ty, Z + 0.278))
    palito("termo_pico", (tx - 0.025, ty - 0.012, Z + 0.272), (tx - 0.052, ty - 0.025, Z + 0.285), 0.007, negro)
    # manija: un arco del lado de afuera (hacia la esquina), como curva con grosor
    lado = Vector((0.55, 0.83, 0)).normalized()
    cu = bpy.data.curves.new("manija", "CURVE")
    cu.dimensions = "3D"; cu.bevel_depth = 0.008; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    pts = [(0.044, 0.07), (0.085, 0.10), (0.092, 0.17), (0.075, 0.215), (0.043, 0.235)]
    sp.bezier_points.add(len(pts) - 1)
    for bp, (sale, h) in zip(sp.bezier_points, pts):
        bp.co = Vector((tx, ty, Z + h)) + lado * sale
        bp.handle_left_type = bp.handle_right_type = "AUTO"
    om = bpy.data.objects.new("manija", cu)
    om.data.materials.append(negro)
    bpy.context.scene.collection.objects.link(om)
    print("mesa v4: fernet, gaseosa, vasos, cigarrillos, cenicero, mate y termo")
    return obst


def _brillo(m, coat=1.0):
    b = m.node_tree.nodes["Principled BSDF"]
    for s in b.inputs:
        if s.name in ("Coat Weight", "Clearcoat"):
            s.default_value = coat
        if s.name in ("Coat Roughness", "Clearcoat Roughness"):
            s.default_value = 0.03
    return m


def mat_pet(nombre):
    """Plástico transparente fino (botella vacía): refleja la luz pero no deforma lo de atrás."""
    m = bpy.data.materials.new(nombre)
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (0.93, 0.97, 1.0, 1)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.02
    lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
    mx = nt.nodes.new("ShaderNodeMixShader")
    mp = nt.nodes.new("ShaderNodeMath"); mp.operation = "MULTIPLY_ADD"
    mp.inputs[1].default_value = 0.8; mp.inputs[2].default_value = 0.08
    nt.links.new(lw.outputs["Fresnel"], mp.inputs[0])
    nt.links.new(mp.outputs[0], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])
    return m


def botellas6(mat, tex, botellas=None):
    """18/12 (6): fernet y gaseosa con la forma y los colores de las del video de Santi, sin marcas.
    Fernet: vidrio verde oscuro brillante, cuello y tapa negros, etiqueta crema grande con sello redondo oscuro.
    Gaseosa: botella de 2,25 de plástico transparente casi vacía, tapa roja, banda roja ancha con una ola blanca."""
    obst = []
    fx, fy = botellas[0] if botellas else (-0.80, 0.53)
    verde = _brillo(mat("vidrio_fernet6", (0.012, 0.11, 0.035), 0.05))
    torno("fernet", [(0.0, 0), (0.038, 0.0), (0.041, 0.004), (0.041, 0.185), (0.039, 0.205), (0.033, 0.222),
                     (0.024, 0.236), (0.017, 0.25), (0.0155, 0.265), (0.0155, 0.30), (0.017, 0.303),
                     (0.017, 0.31), (0.0, 0.31)], verde, (fx, fy, Z), n=64)
    tubo_uv("fernet_etiqueta", 0.0413, 0.122, tex("et_fernet6", "fernet_et6.png", 0.55), (fx, fy, Z + 0.042),
            rot_z=math.atan2(-fy, -fx) - math.pi)    # el centro de la etiqueta mira al medio de la mesa
    negro = _brillo(mat("capsula_f6", (0.012, 0.012, 0.014), 0.25), 0.6)
    torno("fernet_capsula", [(0.0199, 0.0), (0.0173, 0.012), (0.0166, 0.022), (0.0166, 0.054), (0.0182, 0.058),
                             (0.0182, 0.072), (0.0, 0.072)], negro, (fx, fy, Z + 0.244), n=48, tapa_abajo=False)
    obst.append((fx, fy, 0.045, Z + 0.33))

    cx, cy = botellas[1] if botellas else (-0.66, 0.57)
    pet = mat_pet("pet6")
    torno("cola", [(0.0, 0.004), (0.03, 0.0), (0.046, 0.003), (0.054, 0.014), (0.055, 0.03), (0.055, 0.055),
                   (0.0525, 0.062), (0.055, 0.07), (0.055, 0.205), (0.0525, 0.212), (0.055, 0.22), (0.054, 0.24),
                   (0.048, 0.265), (0.036, 0.29), (0.022, 0.31), (0.0165, 0.318), (0.0165, 0.335), (0.0, 0.335)],
          pet, (cx, cy, Z), n=64)
    liquido = mat("cola6", (0.035, 0.01, 0.004), 0.05, trans=0.35)
    torno("cola_liquido", [(0.0, 0.0), (0.042, 0.004), (0.051, 0.014), (0.052, 0.03), (0.052, 0.085),
                           (0.0, 0.085)], liquido, (cx, cy, Z + 0.001), n=64)
    tubo_uv("cola_etiqueta", 0.0556, 0.078, tex("et_cola6", "cola_et6.png", 0.3), (cx, cy, Z + 0.112),
            rot_z=math.atan2(-cy, -cx) + math.pi)    # la unión de la banda queda del lado de afuera
    torno("cola_tapa", [(0.0178, 0), (0.0178, 0.021), (0.0, 0.021)], _brillo(mat("tapa_cola6", (0.78, 0.02, 0.03),
          0.35), 0.5), (cx, cy, Z + 0.318), tapa_arriba=True)
    obst.append((cx, cy, 0.059, Z + 0.36))
    print("mesa v6: botellas como las de Santi, sin marcas")
    return obst


def _rug(m, r):
    b = m.node_tree.nodes["Principled BSDF"]
    for s in b.inputs:
        if s.name == "Roughness":
            s.default_value = r
    return m
