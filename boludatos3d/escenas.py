"""Escenas 3D de Boludatos, 100 % por código (Blender / bpy, sin modelos descargados).

Uso: python3 boludatos3d/escenas.py <guion.json> <carpeta_salida> [ancho alto muestras]
Renderiza, para cada plano del guion, N cuadros <plano>_<k>.png (un ciclo que el montaje repite en loop,
con el empuje de cámara encima). Saltea los que ya existen.
"""
import bpy, json, math, os, random, sys
from mathutils import Vector

G = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
W, H, MUESTRAS = (int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (540, 960, 16)
os.makedirs(OUT, exist_ok=True)
rnd = random.Random(7)

# ---------------------------------------------------------------- utilidades
def limpiar():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = MUESTRAS
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.render.image_settings.file_format = "PNG"
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    return sc

def mat(nombre, color, rug=0.5, emis=0.0, sss=0.0, metal=0.0, trans=0.0, ior=1.45, alpha=1.0):
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    if emis:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emis
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.6, 0.4, 0.3)
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
        b.inputs["IOR"].default_value = ior
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def ruido_mat(nombre, c1, c2, escala=6.0, rug=0.8, emis=0.0, bump=0.3):
    m = bpy.data.materials.new(nombre); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = escala; n.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(n.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rug
    if emis:
        nt.links.new(r.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emis
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m

def ob(o, m=None, suave=True):
    if m:
        o.data.materials.append(m)
    if suave and hasattr(o.data, "polygons"):
        for p in o.data.polygons:
            p.use_smooth = True
    return o

def esfera(loc, r, m=None, esc=(1, 1, 1), seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.scale = esc
    return ob(o, m)

def caja(loc, dim, m=None, rot=(0, 0, 0), bisel=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    if bisel:
        bpy.ops.object.transform_apply(scale=True)
        md = o.modifiers.new("b", "BEVEL"); md.width = bisel; md.segments = 4
    return ob(o, m, suave=bool(bisel))

def cil(loc, r, h, m=None, rot=(0, 0, 0), r2=None, v=32):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=v)
    else:
        bpy.ops.mesh.primitive_cone_add(radius1=r, radius2=r2, depth=h, location=loc, rotation=rot, vertices=v)
    return ob(bpy.context.object, m)

def texto(cuerpo, loc, size, m, rot=(math.radians(90), 0, 0)):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.data.body = cuerpo; o.data.size = size; o.data.align_x = "CENTER"
    o.data.extrude = size * 0.06
    o.data.materials.append(m)
    return o

def luz(tipo, loc, energia, color=(1, 1, 1), tam=1.0, mira=None):
    l = bpy.data.lights.new("l", tipo); l.energy = energia; l.color = color
    if tipo == "AREA":
        l.size = tam
    if tipo == "SPOT":
        l.spot_size = math.radians(60); l.spot_blend = 0.6
    o = bpy.data.objects.new("l", l); bpy.context.collection.objects.link(o); o.location = loc
    if mira is not None:
        o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

def camara(loc, mira, lente=35, dof=None, fstop=2.0):
    c = bpy.data.cameras.new("c"); c.lens = lente
    o = bpy.data.objects.new("c", c); bpy.context.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if dof:
        c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fstop
    o["mira"] = list(mira)
    bpy.context.scene.camera = o
    return o

def fondo(color, fuerza=1.0):
    bg = bpy.context.scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*color, 1); bg.inputs[1].default_value = fuerza

def estrellas():
    nt = bpy.context.scene.world.node_tree
    bg = nt.nodes["Background"]
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 400
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.0; rp.color_ramp.elements[0].color = (1, 1, 1, 1)
    rp.color_ramp.elements[1].position = 0.03; rp.color_ramp.elements[1].color = (0, 0, 0, 1)
    nt.links.new(vo.outputs["Distance"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], bg.inputs["Color"])
    bg.inputs[1].default_value = 3.0

def render(nombre):
    p = f"{OUT}/{nombre}.png"
    if os.path.exists(p):
        return
    bpy.context.scene.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("render", nombre, flush=True)

# ---------------------------------------------------------------- personaje: tardígrado (todo con primitivas)
def tardigrado(loc=(0, 0, 0), esc=1.0, color=(0.86, 0.74, 0.58), seco=False):
    raiz = bpy.data.objects.new("tardi", None); bpy.context.collection.objects.link(raiz)
    raiz.location = loc; raiz.scale = (esc, esc, esc)
    piel = mat("piel", color if not seco else (0.42, 0.30, 0.18), rug=0.45 if not seco else 0.9, sss=0.0 if seco else 0.35)
    # cuerpo: segmentos gorditos superpuestos (se leen como las arrugas del bicho)
    sz = 0.62 if seco else 1.0
    for x, r in [(-0.78, 0.40), (-0.30, 0.48), (0.18, 0.50), (0.62, 0.45), (1.00, 0.34)]:
        o = esfera((x, 0, 0), r, piel, esc=(0.75, 0.92, 0.82 * sz), seg=40)
        o.parent = raiz
    # boca (tubo) y ojitos
    oscuro = mat("oscuro", (0.03, 0.02, 0.02), rug=0.3)
    boca = cil((1.32, 0, 0.02), 0.11, 0.18, piel, rot=(0, math.radians(90), 0)); boca.parent = raiz
    hueco = cil((1.41, 0, 0.02), 0.07, 0.03, oscuro, rot=(0, math.radians(90), 0)); hueco.parent = raiz
    for y in (-0.16, 0.16):
        o = esfera((1.16, y, 0.20), 0.05, oscuro); o.parent = raiz
        brillo = esfera((1.19, y + 0.015, 0.225), 0.015, mat("bri", (1, 1, 1), emis=2)); brillo.parent = raiz
    # 8 patas: 4 pares, cada una un pivote para animar
    patas = []
    garra = mat("garra", (0.08, 0.06, 0.05), rug=0.4)
    for i, x in enumerate((-0.80, -0.30, 0.20, 0.65)):
        for lado in (-1, 1):
            piv = bpy.data.objects.new("pata", None); bpy.context.collection.objects.link(piv)
            piv.parent = raiz; piv.location = (x, lado * 0.30, -0.22)
            largo = 0.10 if seco else 0.32
            p = cil((0, lado * 0.06, -largo / 2), 0.11, largo, piel, r2=0.08); p.parent = piv
            if not seco:
                pie = esfera((0, lado * 0.08, -largo), 0.09, piel); pie.parent = piv
                for k in (-1, 0, 1):
                    g = cil((0.05 * k, lado * 0.10, -largo - 0.06), 0.018, 0.12, garra, r2=0.002,
                            rot=(math.radians(-25 * lado), math.radians(20 * k), 0))
                    g.parent = piv
            patas.append((piv, i, lado))
    return raiz, patas

def caminar(patas, fase, amp=0.45):
    for piv, i, lado in patas:
        piv.rotation_euler = (0, amp * math.sin(fase * 2 * math.pi + i * 1.3 + (math.pi if lado > 0 else 0)), 0)

# ---------------------------------------------------------------- escenas del tardígrado
def piso_musgo(z=-0.62):
    caja((0, 0, z - 0.05), (14, 14, 0.1), ruido_mat("tierra", (0.08, 0.06, 0.03), (0.16, 0.12, 0.06), 4))
    verde = ruido_mat("musgo", (0.05, 0.22, 0.04), (0.25, 0.5, 0.08), 18, bump=0.8)
    for _ in range(160):
        x, y = rnd.uniform(-5, 5), rnd.uniform(-1.5, 8)
        if abs(x) < 1.6 and -1.2 < y < 1.2:
            continue
        esfera((x, y, z + rnd.uniform(-0.05, 0.1)), rnd.uniform(0.12, 0.45), verde, esc=(1, 1, rnd.uniform(0.5, 1.2)), seg=12)
    agua = mat("gota", (0.85, 0.95, 1.0), rug=0.02, trans=1.0, ior=1.33)
    for _ in range(14):
        esfera((rnd.uniform(-3, 3), rnd.uniform(0, 5), z + 0.2), rnd.uniform(0.06, 0.16), agua, seg=16)

def alejar(f=1.5):
    """Aleja la cámara de la escena manteniendo a dónde mira (en vertical el bicho entero tiene que entrar)."""
    c = bpy.context.scene.camera
    mira = Vector(c["mira"])
    c.location = mira + (c.location - mira) * f
    if c.data.dof.use_dof:
        c.data.dof.focus_distance = c.data.dof.focus_distance * f

def escena_tardi(plano, k, n):
    sc = limpiar()
    fase = k / n
    if plano in ("hook", "vereda", "gota"):
        piso_musgo()
        fondo((0.10, 0.16, 0.08), 0.6)
        if plano == "gota" and k < n // 2:
            t, patas = tardigrado((0, 0, -0.25), seco=True)
            agua = mat("gota", (0.85, 0.95, 1.0), rug=0.02, trans=1.0, ior=1.33)
            esfera((0, 0, 2.6 - 4.4 * (k / (n // 2))), 0.35, agua, esc=(1, 1, 1.25))
        else:
            t, patas = tardigrado((0, 0, 0), 1.0)
            caminar(patas, fase)
            t.location.z = 0.03 * math.sin(fase * 4 * math.pi)
        luz("AREA", (2.5, -3, 4), 900, (1.0, 0.92, 0.8), 3, (0, 0, 0))
        luz("POINT", (-2.5, 2, 1.5), 150, (0.6, 0.9, 0.6))
        if plano == "hook":
            camara((3.0 - 0.3 * fase, -3.4, 1.0), (0.6, 0, 0.05), 50, dof=4.6, fstop=1.6)
        elif plano == "vereda":
            # baldosas de vereda alrededor: escala humana, el bicho chiquito
            baldosa = ruido_mat("baldosa", (0.35, 0.34, 0.32), (0.5, 0.48, 0.45), 30, bump=0.2)
            for x in (-6, 6):
                caja((x, 2, -0.55), (7.6, 12, 0.3), baldosa, bisel=0.05)
            camara((0.5, -6.5 + fase * 1.2, 4.5 - fase * 1.0), (0.3, 0, 0), 40, dof=6.5)
        else:
            camara((2.6, -3.2, 1.3), (0, 0, 0), 45, dof=4.3)
    elif plano == "espacio":
        estrellas()
        tierra = ruido_mat("tierra_p", (0.02, 0.12, 0.45), (0.10, 0.45, 0.15), 3, rug=0.6, bump=0.2)
        esfera((-6, 30, -11), 14, tierra, seg=64)
        atm = mat("atm", (0.3, 0.6, 1.0), emis=0.6, alpha=0.3)
        t, patas = tardigrado((0, 0, 0), 1.0)
        caminar(patas, fase, 0.7)
        t.rotation_euler = (0.25 * math.sin(fase * 2 * math.pi), 0.2, 0.6 + fase * 0.5)
        luz("SUN", (0, 0, 0), 4.0, (1, 0.97, 0.9)).rotation_euler = (math.radians(40), math.radians(-30), 0)
        camara((3.2, -4.0, 1.2), (0, 0, 0.1), 40, dof=5.1, fstop=11)
    elif plano == "hielo":
        fondo((0.55, 0.75, 0.95), 0.8)
        t, patas = tardigrado((0, 0, 0), 1.0, color=(0.75, 0.80, 0.85))
        caminar(patas, 0.1, 0.1)
        hielo = mat("hielo", (0.80, 0.92, 1.0), rug=0.08, trans=1.0, ior=1.31)
        caja((0.2, 0, 0.0), (3.4, 2.2, 2.0), hielo, bisel=0.12)
        piso = mat("piso", (0.85, 0.92, 1.0), rug=0.3)
        caja((0, 0, -1.1), (20, 20, 0.2), piso)
        for _ in range(40):
            esfera((rnd.uniform(-2, 2.4), rnd.uniform(-1.2, 1.2), rnd.uniform(-0.9, 1.0)), 0.03, mat("b", (1, 1, 1), trans=0.5), seg=8)
        luz("AREA", (2, -3, 4), 700, (0.85, 0.92, 1.0), 4, (0, 0, 0))
        luz("POINT", (-2, 2, 2), 300, (0.4, 0.7, 1.0))
        camara((3.6 + 0.2 * fase, -4.2, 1.5), (0.2, 0, 0), 42, dof=5.6)
    elif plano == "fuego":
        fondo((0.15, 0.03, 0.01), 0.5)
        lava = ruido_mat("lava", (0.35, 0.03, 0.0), (1.0, 0.35, 0.02), 5, rug=0.4, emis=1.2 + 0.4 * math.sin(fase * 2 * math.pi))
        caja((0, 0, -0.75), (20, 20, 0.2), lava)
        roca = ruido_mat("roca", (0.05, 0.04, 0.04), (0.18, 0.12, 0.1), 8)
        cil((0, 0, -0.55), 1.4, 0.3, roca)
        t, patas = tardigrado((0, 0, 0.05), 1.0, color=(0.95, 0.65, 0.45))
        caminar(patas, fase)
        luz("POINT", (0, 0, -0.3), 300, (1.0, 0.4, 0.1))
        luz("AREA", (2, -3, 3), 300, (1.0, 0.7, 0.5), 3, (0, 0, 0))
        camara((3.0, -3.6 + 0.2 * fase, 1.0), (0.2, 0, 0.1), 42, dof=4.8)
    elif plano == "radiacion":
        fondo((0.0, 0.03, 0.0), 0.5)
        verde = mat("rad", (0.3, 1.0, 0.2), emis=6)
        for i in range(3):
            r = 1.6 + i * 0.7 + 0.5 * fase
            bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.03, location=(0.2, 0, 0))
            a = bpy.context.object; ob(a, verde); a.rotation_euler = (math.radians(70), 0, fase + i)
        t, patas = tardigrado((0, 0, 0), 1.0, color=(0.75, 0.95, 0.6))
        caminar(patas, fase, 0.6)
        piso = mat("p", (0.05, 0.08, 0.05), rug=0.5)
        caja((0, 0, -0.75), (20, 20, 0.2), piso)
        luz("POINT", (0.5, -1.5, 1.5), 400, (0.4, 1.0, 0.3))
        camara((3.0, -3.8, 1.3), (0.2, 0, 0.1), 40, dof=4.9)
    elif plano == "tonel":
        fondo((0.25, 0.18, 0.10), 0.6)
        arena = ruido_mat("arena", (0.55, 0.40, 0.22), (0.75, 0.6, 0.35), 20, bump=0.6)
        caja((0, 0, -0.45), (20, 20, 0.2), arena)
        t, patas = tardigrado((0, 0, -0.15), 1.0, seco=True)
        t.rotation_euler = (0, 0, 0.3 + 0.1 * math.sin(fase * 2 * math.pi))
        luz("SUN", (0, 0, 0), 5.0, (1.0, 0.85, 0.6)).rotation_euler = (math.radians(35), math.radians(25), 0)
        camara((2.6 - 0.2 * fase, -3.0, 1.2), (0, 0, -0.2), 45, dof=4.0)
    if plano != "vereda":
        alejar(1.55)
    sc.frame_set(1)

# ---------------------------------------------------------------- terror
def cuarto():
    pared = ruido_mat("pared", (0.20, 0.20, 0.22), (0.28, 0.27, 0.27), 3, rug=0.9, bump=0.1)
    piso = ruido_mat("piso", (0.12, 0.08, 0.05), (0.2, 0.13, 0.08), 12, rug=0.6)
    caja((0, 0, -0.05), (8, 8, 0.1), piso)
    caja((-1.35, 4, 1.5), (5.3, 0.1, 3), pared)        # pared del fondo con el hueco de la puerta (x 1.3 a 2.5)
    caja((3.25, 4, 1.5), (1.5, 0.1, 3), pared)
    caja((1.9, 4, 2.65), (1.2, 0.1, 0.7), pared)
    caja((-4, 0, 1.5), (0.1, 8, 3), pared)
    caja((4, 0, 1.5), (0.1, 8, 3), pared)
    caja((0, 0, 3.0), (8, 8, 0.1), pared)
    # cama y mesa de luz
    tela = mat("tela", (0.25, 0.27, 0.35), rug=0.9)
    caja((-2.2, 0.5, 0.35), (2.0, 3.0, 0.5), tela, bisel=0.15)
    caja((-2.2, 1.7, 0.75), (1.6, 0.5, 0.3), mat("alm", (0.7, 0.7, 0.72), rug=0.9), bisel=0.12)
    madera = mat("mad", (0.18, 0.10, 0.05), rug=0.6)
    caja((-0.6, 1.9, 0.35), (0.6, 0.5, 0.7), madera, bisel=0.02)
    return madera

def puerta(abierta):
    marco = mat("marco", (0.3, 0.28, 0.25), rug=0.7)
    piv = bpy.data.objects.new("piv", None); bpy.context.collection.objects.link(piv)
    piv.location = (2.45, 3.92, 0)          # bisagra a la derecha: al abrirse deja ver el pasillo desde la cama
    h = caja((-0.55, 0, 1.1), (1.1, 0.06, 2.2), mat("hoja", (0.55, 0.5, 0.45), rug=0.6))
    h.parent = piv
    piv.rotation_euler = (0, 0, math.radians(abierta))
    for x in (1.3, 2.5):
        caja((x, 3.95, 1.15), (0.08, 0.15, 2.3), marco)
    # pasillo
    pas = mat("pas", (0.25, 0.23, 0.22), rug=0.9)
    caja((1.9, 6.0, -0.05), (1.8, 4, 0.1), pas)
    caja((1.9, 8.0, 1.5), (1.8, 0.1, 3), pas)
    caja((0.95, 6.0, 1.5), (0.1, 4, 3), pas)
    caja((2.85, 6.0, 1.5), (0.1, 4, 3), pas)
    caja((1.9, 6.0, 3.0), (1.8, 4, 0.1), pas)

def figura(y, z0=0.0, x=1.9, cara=True):
    """La criatura: flaca, más alta que la puerta, brazos que le llegan a las rodillas, cabeza ladeada."""
    negro = mat("sombra", (0.004, 0.004, 0.004), rug=1.0)
    for lado in (-1, 1):                                       # piernas
        cil((x + lado * 0.1, y, 0.55 + z0), 0.045, 1.1, negro, rot=(0, math.radians(-3 * lado), 0))
    cil((x, y, 1.45 + z0), 0.11, 0.9, negro, r2=0.2)          # torso (más ancho arriba)
    esfera((x, y, 1.95 + z0), 0.24, negro, esc=(1.25, 0.6, 0.55))   # hombros
    cil((x + 0.02, y, 2.2 + z0), 0.045, 0.3, negro)            # cuello largo
    cabeza = esfera((x + 0.06, y, 2.48 + z0), 0.17, negro, esc=(0.85, 0.85, 1.25))
    cabeza.rotation_euler = (0, math.radians(18), 0)
    for lado in (-1, 1):                                       # brazos largos colgando
        cil((x + lado * 0.32, y, 1.45 + z0), 0.035, 1.1, negro, rot=(0, math.radians(6 * lado), 0))
        cil((x + lado * 0.36, y, 0.75 + z0), 0.028, 0.5, negro, rot=(0, math.radians(-4 * lado), 0))
        for d in (-0.03, 0.0, 0.03):                           # dedos finos
            cil((x + lado * 0.37 + d, y, 0.42 + z0), 0.008, 0.2, negro)
    if cara:
        brillo = mat("ojo", (1.0, 0.9, 0.7), emis=7)
        esfera((x + 0.0, y - 0.15, 2.53 + z0), 0.011, brillo, seg=12)
        esfera((x + 0.11, y - 0.14, 2.565 + z0), 0.008, brillo, seg=12)
        dientes = mat("dientes", (0.85, 0.82, 0.7), emis=1.2)
        rr = random.Random(3)
        for j in range(15):                                    # sonrisa de oreja a oreja, dientes desparejos
            ang = math.radians(200 + j * 10)
            esfera((x + 0.06 + 0.14 * math.cos(ang), y - 0.155, 2.43 + z0 + 0.055 * math.sin(ang)),
                   0.006 + 0.004 * rr.random(), dientes, esc=(1, 1, 1.6 + rr.random()), seg=8)

def celular(encendido, hora=True, txt="3:00"):
    caja((-0.6, 1.8, 0.72), (0.18, 0.34, 0.02), mat("cel", (0.02, 0.02, 0.02), rug=0.2), bisel=0.01)
    if encendido:
        caja((-0.6, 1.8, 0.732), (0.16, 0.31, 0.002), mat("pant", (0.10, 0.12, 0.20), emis=2.5 * encendido))
        if hora:
            t = texto(txt, (-0.6, 1.83, 0.735), 0.055, mat("hora", (0.9, 0.95, 1.0), emis=12 * encendido), rot=(0, 0, 0))
            t.data.extrude = 0.0005
        luz("POINT", (-0.6, 1.8, 0.95), 18 * encendido, (0.6, 0.75, 1.0))

def niebla(densidad=0.035):
    """Un volumen grande de niebla: la luz del pasillo hace haces."""
    m = bpy.data.materials.new("niebla"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
    v = nt.nodes.new("ShaderNodeVolumePrincipled"); v.inputs["Density"].default_value = densidad
    v.inputs["Color"].default_value = (0.8, 0.85, 1.0, 1)
    nt.links.new(v.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
    caja((0.5, 2.5, 1.5), (8.5, 12, 3.1), m)
    bpy.context.scene.cycles.volume_step_rate = 3.0
    bpy.context.scene.cycles.volume_max_steps = 64

def escena_terror(plano, k, n):
    sc = limpiar()
    sc.view_settings.exposure = 0.7
    sc.cycles.samples = max(MUESTRAS, 20)
    fondo((0.0, 0.0, 0.01), 0.3)
    cuarto()
    f = k / max(1, n - 1)                       # 0 → 1 a lo largo del plano
    parpadeo = 0.8 + 0.2 * math.sin(k * 2.7)
    luz("AREA", (-3.5, -1.0, 1.8), 45, (0.35, 0.45, 0.85), 1.2, (0, 1, 1))   # luna por la ventana
    caja((-3.97, -1.0, 1.6), (0.03, 1.2, 1.2), mat("ventana", (0.18, 0.28, 0.6), emis=1.0))
    marco_v = mat("marco_v", (0.12, 0.1, 0.08), rug=0.7)
    for dz in (-0.62, 0.0, 0.62):
        caja((-3.93, -1.0, 1.6 + dz), (0.06, 1.3, 0.05), marco_v)
    for dy in (-0.62, 0.0, 0.62):
        caja((-3.93, -1.0 + dy, 1.6), (0.06, 0.05, 1.3), marco_v)
    cort = mat("cortina", (0.30, 0.10, 0.10), rug=0.95)
    for dy in (-0.85, 0.85):
        caja((-3.88, -1.0 + dy, 1.75), (0.05, 0.35, 1.9), cort, bisel=0.06)
    pasillo = lambda e=1.0: luz("POINT", (1.9, 7.2, 2.2), 260 * parpadeo * e, (1.0, 0.82, 0.55))
    if plano == "celu":
        puerta(6); celular(1.0)
        niebla(0.02)
        camara((-0.95 + 0.12 * f, 1.15 + 0.2 * f, 1.30 - 0.12 * f), (-0.6, 1.8, 0.72), 40, dof=0.8 - 0.1 * f, fstop=1.4)
    elif plano == "puerta":                       # giro lento de la cabeza hacia la puerta
        puerta(16); celular(0.6, hora=False); pasillo(0.6); niebla()
        camara((-1.5, -1.8, 1.3), (-0.6 + 2.5 * f, 3.0 + 0.9 * f, 1.0 + 0.2 * f), 32)
    elif plano == "puerta2":                      # la puerta se abre sola
        puerta(16 + 34 * f); celular(0.4, hora=False); pasillo(); niebla()
        camara((-1.5 + 0.2 * f, -1.8 + 0.3 * f, 1.3), (1.9, 3.9, 1.2), 32 + 4 * f)
    elif plano == "figura":
        puerta(52); pasillo(); niebla()
        figura(5.8, x=2.3)
        camara((-1.2 + 0.25 * f, -1.5 + 0.5 * f, 1.3), (2.0, 5.0, 1.7), 32 + 6 * f)
    elif plano == "figura_cerca":                 # se acerca a la puerta
        puerta(52); pasillo(); niebla()
        figura(5.4 - 1.1 * f, x=2.25 - 0.3 * f)
        camara((-1.1, -1.4, 1.3), (1.9, 4.6, 1.8), 42 + 10 * f)
    elif plano == "ojos":                         # el susto: la cara en la oscuridad
        puerta(52); pasillo(0.7); niebla(0.03)
        figura(3.7, x=1.9)
        camara((1.95 - 0.02 * k, 2.4 + 0.15 * f, 2.5), (1.96, 3.7, 2.5), 55, dof=1.25, fstop=2.0)
    elif plano == "ventana":
        celular(0.3, hora=False); niebla(0.015)
        luz("SPOT", (-5.5, -1.0, 2.2), 400, (0.5, 0.6, 1.0), mira=(0, -1, 0.5))
        camara((-1.6, 0.6, 1.4), (-4.0, -1.0, 1.6), 30)
    elif plano == "frazada":                       # asomado por arriba de la frazada: la cosa en la puerta
        puerta(52); pasillo(0.9); figura(4.5, x=2.1); niebla(0.02)
        tela = ruido_mat("frazada", (0.06, 0.06, 0.09), (0.14, 0.14, 0.2), 30, rug=1.0, bump=0.8)
        caja((-1.75, -0.45, 0.62), (1.4, 0.05, 0.5), tela, rot=(math.radians(-8), 0, math.radians(35)), bisel=0.08)
        camara((-2.3, -0.95, 0.95), (1.9, 4.2, 1.6), 30)
    sc.frame_set(1)

# ---------------------------------------------------------------- consejo absurdo
def living():
    caja((0, 0, -0.05), (14, 14, 0.1), ruido_mat("parquet", (0.35, 0.22, 0.12), (0.5, 0.33, 0.18), 3))
    caja((0, 4, 2.0), (14, 0.1, 4), mat("pared", (0.85, 0.80, 0.70), rug=0.9))
    fondo((0.9, 0.9, 0.95), 0.8)
    luz("AREA", (2, -3, 4), 900, (1.0, 0.95, 0.88), 4, (0, 0, 0.8))
    luz("AREA", (-3, -1, 3), 300, (0.8, 0.85, 1.0), 3, (0, 0, 0.8))

def sillon(cara="normal", cartel=None):
    tela = mat("sillon", (0.75, 0.15, 0.12), rug=0.8)
    caja((0, 2.6, 0.45), (2.6, 1.1, 0.5), tela, bisel=0.12)
    caja((0, 3.1, 1.05), (2.6, 0.35, 1.2), tela, bisel=0.12)
    for x in (-1.45, 1.45):
        caja((x, 2.6, 0.75), (0.35, 1.1, 0.9), tela, bisel=0.12)
    blanco, negro = mat("bl", (0.97, 0.97, 0.97), rug=0.3), mat("ng", (0.02, 0.02, 0.02))
    for x in (-0.35, 0.35):
        esfera((x, 2.9, 1.25), 0.17, blanco, esc=(1, 0.5, 1))
        esfera((x + (0.04 if cara == "mira" else 0), 2.82, 1.22), 0.07, negro)
    ceja = mat("ceja", (0.1, 0.03, 0.02))
    for x, s in ((-0.35, 1), (0.35, -1)):
        caja((x, 2.84, 1.48), (0.3, 0.04, 0.05), ceja, rot=(0, math.radians(s * (18 if cara == "enojo" else -5)), 0))
    if cara == "sonrisa":
        for j in range(9):                      # sonrisa: arco de puntitos
            a = math.radians(200 + j * 17.5)
            esfera((0.24 * math.cos(a), 2.88, 0.98 + 0.16 * math.sin(a)), 0.035, negro, seg=12)
    else:
        caja((0, 2.9, 0.92), (0.35, 0.04, 0.04), negro)
    if cartel:
        caja((0.9, 2.0, 1.55), (1.5, 0.05, 0.7), mat("cart", (1, 0.95, 0.75)), rot=(0, math.radians(-6), 0))
        cil((0.9, 2.03, 0.9), 0.03, 1.0, mat("palo", (0.3, 0.2, 0.1)))
        texto(cartel, (0.9, 1.96, 1.45), 0.14, mat("tx", (0.1, 0.1, 0.1)), rot=(math.radians(90), math.radians(-6), 0))

def sandia(loc, r=0.45, control=False):
    m = bpy.data.materials.new("sandia"); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 3; w.inputs["Distortion"].default_value = 4
    w.bands_direction = "Z"
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].color = (0.05, 0.25, 0.05, 1); rp.color_ramp.elements[1].color = (0.25, 0.55, 0.15, 1)
    nt.links.new(w.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.35
    o = esfera(loc, r, m, esc=(1, 1, 0.85))
    if control:
        caja((loc[0] + 0.1, loc[1], loc[2] + r * 0.8), (0.12, 0.05, 0.5), mat("ctrl", (0.05, 0.05, 0.06), rug=0.4),
             rot=(0, math.radians(20), 0), bisel=0.01)
    return o

def escena_consejo(plano, k, n):
    sc = limpiar()
    fase = k / n
    if plano == "luna":
        estrellas()
        luna = ruido_mat("luna", (0.55, 0.55, 0.55), (0.85, 0.85, 0.82), 6, rug=0.9, bump=0.6)
        esfera((0, 6, 3), 2.0, luna, seg=64)
        negro = mat("galera", (0.03, 0.03, 0.03), rug=0.5)
        cil((0.3, 6, 5.25 + 0.2 * (1 - fase)), 0.95, 1.3, negro)
        cil((0.3, 6, 4.65 + 0.2 * (1 - fase)), 1.6, 0.08, negro)
        cil((0.3, 6, 4.75 + 0.2 * (1 - fase)), 0.97, 0.2, mat("cinta", (0.7, 0.05, 0.05)))
        luz("SUN", (0, 0, 0), 3.5, (1, 1, 0.95)).rotation_euler = (math.radians(50), math.radians(-30), 0)
        camara((0, -3.5, 1.5), (0, 6, 3.5), 40)
        return
    living()
    if plano in ("sillon", "sillon_cerca"):
        sillon("enojo" if plano == "sillon" else "mira", cartel="QUIERO AUMENTO" if plano == "sillon" else None)
        if plano == "sillon":
            camara((0.9 - 0.4 * fase, -4.0, 1.6), (0.35, 2.5, 1.15), 32)
        else:
            camara((0.1, 0.4 + 0.4 * fase, 1.25), (0, 2.9, 1.2), 50, dof=2.5)
    elif plano == "almohadon":
        sillon("enojo")
        caja((0.6, 2.2, 0.85 + 0.1 * math.sin(fase * 2 * math.pi)), (0.7, 0.25, 0.6), mat("alm", (0.95, 0.85, 0.3), rug=0.9),
             rot=(0, math.radians(10), math.radians(15)), bisel=0.12)
        camara((1.5, -2.5, 1.5), (0.4, 2.4, 0.9), 35)
    elif plano == "sandia":
        caja((0, 0.5, 0.4), (1.6, 1.0, 0.8), mat("mesa", (0.4, 0.25, 0.12), rug=0.5), bisel=0.03)
        sandia((0, 0.5, 1.2), 0.45, control=True)
        camara((1.2 - 0.3 * fase, -1.6, 1.7), (0, 0.5, 1.2), 45, dof=2.2)
    elif plano == "heladera":
        hel = mat("hel", (0.92, 0.93, 0.95), rug=0.25)
        caja((0, 2.6, 1.1), (1.2, 1.0, 2.2), hel, bisel=0.06)
        caja((0.48, 2.08, 1.4), (0.05, 0.05, 0.6), mat("manija", (0.6, 0.6, 0.62), metal=1, rug=0.2))
        # "vos": un muñequito cápsula con anteojos, arriba de la heladera, brazos abiertos (cantando)
        piel = mat("vos", (0.95, 0.72, 0.55), rug=0.6)
        z = 2.2 + 0.08 * abs(math.sin(fase * 2 * math.pi))
        cil((0, 2.6, z + 0.45), 0.22, 0.6, mat("remera", (0.1, 0.4, 0.8)))
        esfera((0, 2.6, z + 0.95), 0.24, piel)
        caja((0, 2.37, z + 0.98), (0.36, 0.04, 0.08), mat("lentes", (0.02, 0.02, 0.02)))
        for s in (-1, 1):
            cil((s * 0.38, 2.6, z + 0.75), 0.05, 0.5, piel, rot=(0, math.radians(s * 60 + 15 * math.sin(fase * 6)), 0))
        notas = mat("nota", (0.1, 0.1, 0.1))
        texto("♪", (0.6, 2.4, z + 1.3 + 0.2 * fase), 0.3, notas)
        sillon("normal")
        bpy.data.objects[-1]
        camara((2.6, -3.0, 2.4), (0.3, 2.6, 2.0), 30)
    elif plano == "final":
        sillon("sonrisa")
        for i in range(9):
            sandia((-1.2 + (i % 5) * 0.6, 1.3 - (i // 5) * 0.55, 0.32 + (i // 5) * 0.0), 0.3)
        camara((1.0 - 0.3 * fase, -3.4, 1.8), (0, 2.3, 0.8), 32)


# ---------------------------------------------------------------- terror: el audio de tu vieja
def vieja(loc, inclina=12, sonrisa=True):
    """La 'madre': bata rosa gastada, pelo oscuro, cara pálida, sonrisa demasiado ancha, cabeza ladeada."""
    x, y, z = loc
    bata = ruido_mat("bata", (0.42, 0.28, 0.32), (0.55, 0.38, 0.42), 25, rug=0.95, bump=0.4)
    piel = mat("piel_v", (0.80, 0.70, 0.64), rug=0.55, sss=0.2)
    pelo = mat("pelo", (0.06, 0.04, 0.03), rug=0.7)
    cil((x, y, z + 0.62), 0.33, 1.24, bata, r2=0.19)
    caja((x, y - 0.17, z + 0.95), (0.42, 0.04, 0.05), mat("cinto", (0.35, 0.22, 0.26), rug=0.9), rot=(math.radians(-8), 0, 0))
    for lado in (-1, 1):
        cil((x + lado * 0.23, y, z + 0.92), 0.065, 0.78, bata, rot=(0, math.radians(2 * lado), 0))
        esfera((x + lado * 0.24, y - 0.01, z + 0.5), 0.05, piel, esc=(0.8, 0.6, 1.3))
    cil((x, y, z + 1.32), 0.05, 0.12, piel)
    cab = bpy.data.objects.new("cabeza", None); bpy.context.collection.objects.link(cab)
    cab.location = (x, y, z + 1.47); cab.rotation_euler = (0, math.radians(inclina), 0)
    def hijo(o):
        o.parent = cab; return o
    hijo(esfera((0, 0, 0), 0.13, piel, esc=(0.92, 0.95, 1.18)))
    hijo(esfera((0, 0.03, 0.04), 0.145, pelo, esc=(1.0, 1.0, 1.15)))
    hijo(caja((0, 0.10, -0.12), (0.28, 0.08, 0.36), pelo, bisel=0.04))
    oscuro = mat("ojo_v", (0.01, 0.01, 0.01), rug=0.2)
    for dx in (-0.045, 0.045):
        hijo(esfera((dx, -0.115, 0.03), 0.018, oscuro, seg=12))
        hijo(esfera((dx + 0.005, -0.13, 0.036), 0.004, mat("glint", (1, 1, 1), emis=4), seg=8))
    if sonrisa:
        labio = mat("labio", (0.25, 0.05, 0.06), rug=0.5)
        dient = mat("diente_v", (0.92, 0.9, 0.82), rug=0.4)
        for j in range(15):
            a = math.radians(200 + j * 10)
            hijo(esfera((0.085 * math.cos(a), -0.118, -0.045 + 0.03 * math.sin(a)), 0.009, labio, seg=8))
            if 3 <= j <= 11:
                hijo(esfera((0.075 * math.cos(a), -0.122, -0.048 + 0.025 * math.sin(a) + 0.006), 0.007, dient, seg=8))

def depto(pieza_ang=0.0, mano_en_puerta=False, flicker=1.0):
    """Pasillo del departamento: puerta de entrada al fondo (y=6), puerta de la pieza a la derecha (x=1, y=2.5)."""
    pared = ruido_mat("pared_d", (0.55, 0.52, 0.48), (0.66, 0.63, 0.58), 4, rug=0.9, bump=0.08)
    piso = ruido_mat("piso_d", (0.20, 0.13, 0.08), (0.30, 0.20, 0.12), 14, rug=0.5)
    caja((0, 2, -0.05), (2.2, 9, 0.1), piso)
    caja((0, 2, 2.6), (2.2, 9, 0.1), pared)
    caja((-1.05, 2, 1.3), (0.1, 9, 2.6), pared)
    caja((1.05, 0.5, 1.3), (0.1, 3.1, 2.6), pared)       # pared derecha con hueco de la pieza (y 2.05-2.95)
    caja((1.05, 4.5, 1.3), (0.1, 3.1, 2.6), pared)
    caja((1.05, 2.5, 2.4), (0.1, 0.9, 0.4), pared)
    caja((-0.75, 6.0, 1.3), (0.62, 0.1, 2.6), pared)      # pared del fondo con la puerta de entrada (x -0.45..0.45)
    caja((0.74, 6.0, 1.3), (0.6, 0.1, 2.6), pared)
    caja((0.0, 6.0, 2.4), (0.9, 0.1, 0.4), pared)
    madera = ruido_mat("puerta_d", (0.30, 0.18, 0.10), (0.40, 0.25, 0.14), 6, rug=0.6)
    caja((0.0, 6.0, 1.1), (0.92, 0.06, 2.12), madera)     # puerta de entrada (4 cm de luz abajo)
    cil((0.0, 5.96, 1.55), 0.012, 0.03, mat("mirilla", (0.6, 0.55, 0.4), metal=1, rug=0.2), rot=(math.radians(90), 0, 0))
    cil((0.33, 5.94, 1.0), 0.02, 0.1, mat("pomo", (0.7, 0.62, 0.4), metal=1, rug=0.25), rot=(math.radians(90), 0, 0))
    # cuadros en la pared
    for yy, c in ((0.8, (0.3, 0.35, 0.3)), (3.8, (0.35, 0.3, 0.25))):
        caja((-0.99, yy, 1.5), (0.03, 0.5, 0.4), mat("cuadro", c, rug=0.6))
    # pieza de la vieja: puerta que se abre hacia adentro, oscuridad total adentro
    piv = bpy.data.objects.new("piv_p", None); bpy.context.collection.objects.link(piv)
    piv.location = (1.08, 2.05, 0); piv.rotation_euler = (0, 0, math.radians(pieza_ang))
    hoja = caja((0.0, 0.45, 1.03), (0.05, 0.9, 2.06), madera); hoja.parent = piv
    caja((2.2, 2.5, 1.3), (2.2, 2.6, 2.6), mat("negro_p", (0.0, 0.0, 0.0), rug=1.0))
    if mano_en_puerta:                                      # dedos largos agarrando el marco, del lado de adentro
        piel = mat("piel_m", (0.85, 0.80, 0.76), rug=0.5, emis=0.15)
        for j in range(4):
            cil((1.07, 2.93, 1.32 - 0.045 * j), 0.014, 0.16, piel, rot=(0, math.radians(90), 0))
        luz("POINT", (0.6, 2.7, 1.4), 6, (0.6, 0.7, 1.0))
    # pasillo del edificio, afuera (y>6): tubo fluorescente frío
    baldosa = ruido_mat("bald", (0.16, 0.17, 0.15), (0.26, 0.27, 0.24), 40, rug=0.4, bump=0.3)
    sucia = ruido_mat("pared_e", (0.20, 0.23, 0.19), (0.32, 0.34, 0.28), 7, rug=0.95, bump=0.3)
    caja((0, 8.0, -0.05), (4, 4, 0.1), baldosa)
    caja((0, 10.0, 1.3), (4, 0.1, 2.6), sucia)
    caja((-1.6, 8.0, 1.3), (0.1, 4, 2.6), sucia); caja((1.6, 8.0, 1.3), (0.1, 4, 2.6), sucia)
    caja((0, 8.0, 2.6), (4, 4, 0.1), sucia)
    caja((0, 7.6, 2.52), (0.12, 1.2, 0.05), mat("tubo", (0.75, 0.95, 0.8), emis=3 * flicker))
    luz("AREA", (0, 7.6, 2.45), 45 * flicker, (0.7, 0.95, 0.75), 1.0, (0, 7.6, 0))

def escena_vieja(plano, k, n):
    sc = limpiar()
    sc.view_settings.exposure = 0.7
    sc.cycles.samples = max(MUESTRAS, 20)
    fondo((0.0, 0.0, 0.01), 0.3)
    f = k / max(1, n - 1)
    flick = 1.0 if (k % 5) != 3 else 0.35
    if plano == "celu":
        cuarto(); puerta(4); celular(1.0, txt="3:10"); niebla(0.02)
        luz("AREA", (-3.5, -1.0, 1.8), 40, (0.35, 0.45, 0.85), 1.2, (0, 1, 1))
        camara((-0.95 + 0.12 * f, 1.15 + 0.2 * f, 1.30 - 0.12 * f), (-0.6, 1.8, 0.72), 40, dof=0.8 - 0.1 * f, fstop=1.4)
        return
    pieza = {"pieza_abre": -(8 + 47 * f)}.get(plano, 0.0)      # se abre hacia adentro de la pieza
    depto(pieza_ang=pieza, mano_en_puerta=(plano == "pieza_abre" and k >= 2), flicker=flick)
    luz("AREA", (-0.9, 1.0, 2.3), 18, (0.35, 0.45, 0.85), 1.5, (0, 1, 0))     # luna tenue
    niebla(0.02)
    if plano == "pieza_cerrada":
        camara((-0.55, 0.3 + 0.25 * f, 1.45), (1.0, 2.5, 1.05), 30)
    elif plano == "puerta_entrada":
        vieja((0.0, 6.55, 0.0), sonrisa=False)               # está ahí: se le ven los pies por la luz de abajo
        luz("POINT", (0.0, 6.35, 0.08), 140 * flick, (0.75, 0.95, 0.8))
        camara((0.1, 3.4 + 1.0 * f, 0.38 - 0.08 * f), (0.0, 6.0, 0.2), 30)
    elif plano in ("mirilla", "mirilla_cerca", "susto"):
        # vista desde la mirilla: ojo de pez
        caja((0.0, 6.0, 1.08), (0.9, 0.06, 2.12), mat("tapa", (0, 0, 0)))  # (la puerta no se ve desde adentro de la mirilla)
        if plano == "mirilla":
            vieja((0.05 * math.sin(f * 3), 7.35, 0.0), inclina=10 + 4 * f)
        elif plano == "mirilla_cerca":
            vieja((0.0, 7.3 - 0.55 * f, 0.0), inclina=14 + 6 * f)
        else:
            vieja((0.0, 6.42 - 0.04 * k, 0.12), inclina=24)
        c = camara((0.0, 6.04, 1.55), (0.0, 8.0, 1.45), 20)
        c.data.type = "PANO"
        try:
            c.data.panorama_type = "FISHEYE_EQUIDISTANT"; c.data.fisheye_fov = math.radians(165)
        except Exception:
            c.data.cycles.panorama_type = "FISHEYE_EQUIDISTANT"; c.data.cycles.fisheye_fov = math.radians(165)
    elif plano == "pieza_abre":
        camara((-0.75, -0.6 + 0.3 * f, 1.4), (1.05, 2.5, 1.1), 30 + 10 * f)
    sc.frame_set(1)

ESCENA = {"tardigrado_3d": escena_tardi, "terror_ab_01": escena_terror, "consejo_sillon_3d": escena_consejo,
          "terror_vieja_01": escena_vieja}
CUADROS = {"tardigrado_3d": {"default": 8, "gota": 12, "tonel": 4},
           "terror_ab_01": {"default": 6, "ojos": 3, "ventana": 2, "frazada": 2},
           "consejo_sillon_3d": {"default": 4},
           "terror_vieja_01": {"default": 6, "pieza_cerrada": 4, "susto": 3}}

if __name__ == "__main__":
    base = G["base"]
    vistos = []
    for l in G["lineas"]:
        if l["plano"] not in vistos:
            vistos.append(l["plano"])
    vistos += [p for p in G.get("planos_extra", []) if p not in vistos]
    vistos = [p for p in vistos if p != "opciones"]
    for plano in vistos:
        n = CUADROS[base].get(plano, CUADROS[base]["default"])
        for k in range(n):
            if os.path.exists(f"{OUT}/{plano}_{k}.png"):
                continue
            ESCENA[base](plano, k, n)
            render(f"{plano}_{k}")
    print("OK", base)
