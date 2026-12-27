"""Marca "mesa de verdad" de Proyecto Truco (Blender 5.1). python3 mesa.py <modo> <salida.png> <ancho> <muestras>
banners: manos | noche | anotador    perfiles: p_mano | p_ancho | p_cruz | p_orejear"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "v2"))
from piezas import *
NARA, VERD = "FF7300", "08D672"


def nodo(nt, tipo, **k):
    n = nt.nodes.new(tipo)
    for a, v in k.items():
        if a in n.inputs: n.inputs[a].default_value = v
        else: setattr(n, a, v)
    return n


def madera(oscura="1B0F09", media="4E3220", clara="835B3B", rug=.42):
    m = mat(media, rug, coat=.05); nt = m.node_tree; L = nt.links.new; b = nt.nodes["Principled BSDF"]
    tc = nodo(nt, "ShaderNodeTexCoord"); oi = nodo(nt, "ShaderNodeObjectInfo")
    co = nodo(nt, "ShaderNodeVectorMath", operation="ADD"); mu = nodo(nt, "ShaderNodeVectorMath", operation="SCALE"); mu.inputs[0].default_value = (37, 11, 5)
    L(oi.outputs["Random"], mu.inputs["Scale"]); L(tc.outputs["Object"], co.inputs[0]); L(mu.outputs[0], co.inputs[1])
    def ruido(esc, det, dis, s):
        mp = nodo(nt, "ShaderNodeMapping"); mp.inputs["Scale"].default_value = esc; L(co.outputs[0], mp.inputs[0])
        n = nodo(nt, "ShaderNodeTexNoise", Scale=s, Detail=det, Distortion=dis); L(mp.outputs[0], n.inputs["Vector"]); return n.outputs[0]
    vetas = ruido((.16, 2.6, 1), 5, 1.6, 1.5); fino = ruido((.9, 34, 1), 8, .2, 1.4); manchas = ruido((.5, .7, 1), 4, 0, 1)
    # anillos: seno de la veta ancha
    k = nodo(nt, "ShaderNodeMath", operation="MULTIPLY"); k.inputs[1].default_value = 42; L(vetas, k.inputs[0])
    s = nodo(nt, "ShaderNodeMath", operation="SINE"); L(k.outputs[0], s.inputs[0])
    r1 = nodo(nt, "ShaderNodeMapRange"); r1.inputs[1].default_value = -1; r1.inputs[3].default_value = .28; r1.inputs[4].default_value = .72; L(s.outputs[0], r1.inputs[0])
    mz = nodo(nt, "ShaderNodeMix", data_type="FLOAT"); mz.inputs[0].default_value = .55; L(r1.outputs[0], mz.inputs[2]); L(fino, mz.inputs[3])
    r = nodo(nt, "ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].position = .30; e[0].color = lin(oscura); e[1].position = .70; e[1].color = lin(clara); e.new(.5).color = lin(media); L(mz.outputs[0], r.inputs[0])
    hs = nodo(nt, "ShaderNodeHueSaturation"); r2 = nodo(nt, "ShaderNodeMapRange"); r2.inputs[3].default_value = .65; r2.inputs[4].default_value = 1.3; L(oi.outputs["Random"], r2.inputs[0]); L(r2.outputs[0], hs.inputs["Value"]); L(r.outputs[0], hs.inputs["Color"]); L(hs.outputs[0], b.inputs["Base Color"])
    r3 = nodo(nt, "ShaderNodeMapRange"); r3.inputs[1].default_value = .3; r3.inputs[2].default_value = .7; r3.inputs[3].default_value = rug - .1; r3.inputs[4].default_value = rug + .2; L(manchas, r3.inputs[0]); L(r3.outputs[0], b.inputs["Roughness"])
    bu = nodo(nt, "ShaderNodeBump", Strength=.35, Distance=.012); L(mz.outputs[0], bu.inputs["Height"]); L(bu.outputs[0], b.inputs["Normal"])
    return m


def mesa(m=None, ancho=1.55, n=14, largo=14, y0=None):
    """Tablones a lo largo de X, con juntas."""
    m = m or madera(); y0 = -n * ancho / 2 + .35 if y0 is None else y0
    for i in range(n):
        y = y0 + i * ancho; a = ancho - .018
        o = malla([(sx * largo, sy * a / 2, z) for z in (-.3, 0) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, None, (0, y, 0), suave=False)
        b = o.modifiers.new("b", "BEVEL"); b.width = .022; b.segments = 3


def acostada(n, x, y, giro, alto=1.75, z=.02, dorso=False, comba=-.02):
    """Carta apoyada en la mesa."""
    o = carta("4c" if dorso else n, None, (x, y, z), (90 if dorso else -90, 0, giro), alto=alto, curva=comba if not dorso else -comba)
    for m in o.data.materials: m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = .5
    return o


# ------------------------------------------------------------ mano de robot
def mano(color, loc, giro, esc=1., espejo=1, abre=(14, 4, -5, -15), baja=((8, 24, 26), (6, 24, 28), (8, 26, 28), (12, 28, 30)), alto=1.12, inclina=6):
    """Mano mecánica: los dedos van a +Y y apoyan la punta en la mesa. color = luz de las articulaciones."""
    g = grupo("mano", None, loc, (0, 0, giro), esc); g.scale = (esc * espejo, esc, esc)
    gris = mat("5B626C", .36, metal=.75, relieve=(90, .04)); claro = mat("C9CED4", .28, metal=.85); negro = mat("22242A", .5, coat=.3); goma = mat("1B1C1F", .75)
    luzm = mat(color, .35, emi=1.1)
    p = grupo("palma", g, (0, 0, alto), (-inclina, 0, 0))
    def caja(x, y, z, a, b, c, m, r=.08, padre=p, rot=(0, 0, 0)):
        o = malla([(sx * a, sy * b, sz * c) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                  [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, padre, (x, y, z), rot)
        q = o.modifiers.new("b", "BEVEL"); q.width = r; q.segments = 6; return o
    def eje(x, y, z, r, l, m, padre, rot=(0, 90, 0)): return torno(redondo([(.001, -l), (r, -l), (r, l), (.001, l)], .02), m, padre, 40, loc=(x, y, z), rot=rot)
    caja(0, -.1, -.10, .93, 1.05, .16, negro, .12); caja(0, -.02, .10, .80, .86, .13, gris, .12); caja(0, -.10, .245, .46, .50, .035, claro, .03)
    eje(0, -.10, .29, .20, .03, luzm, p, (0, 0, 0)); eje(0, -.10, .295, .26, .025, negro, p, (0, 0, 0))
    for sx in (-1, 1):
        for y in (-.72, .62): eje(sx * .66, y, .235, .055, .02, claro, p, (0, 0, 0))
    def dedo(x, y, z, yaw, bajas, L, r):
        d = grupo("d", p, (x, y, z), (-bajas[0], 0, yaw)); eje(0, 0, 0, r * 1.12, r * 1.05, claro, d)
        for i, l in enumerate(L):
            k = 1 - .10 * i; a, b = r * k, r * k * .90
            torno(redondo([(.001, a * .8), (a * .55, a * .8), (a, a * 1.25), (b, l - b * 1.3), (b * .55, l - b * .85), (.001, l - b * .85)], .05), gris if i < 2 else goma, d, 40, rot=(-90, 0, 0))
            if i < 2:
                eje(0, l * .5, a * .86, a * .30, .05, luzm if i == 0 else negro, d, (0, 0, 0))
                for s in (-1, 1): tubo([(s * a * .75, a, a * .5), (s * a * .82, l * .5, a * .62), (s * b * .7, l - b, b * .5)], .022, negro, d)
                d = grupo("d", d, (0, l, 0), (-bajas[i + 1], 0, 0)); eje(0, 0, 0, b * 1.06, b * .98, claro, d); eje(0, 0, 0, b * .55, b * 1.10, luzm, d)
            else: bola(goma, d, (0, l - b * .95, 0), (b * .95, b * 1.0, b * .9))
    for (x, y, l), yaw, ba in zip(((.66, .95, .92), (.23, 1.06, 1.0), (-.22, 1.03, .95), (-.65, .90, .80)), abre, baja):
        dedo(x, y, 0, -yaw, ba, (.95 * l, .66 * l, .60 * l), .215)
    dedo(.86, -.42, -.06, -34, (14, 20, 24), (.82, .66, .56), .225)
    # muñeca y antebrazo
    caja(0, -1.22, -.03, .55, .22, .17, claro, .08); eje(0, -1.45, -.03, .23, .60, negro, p); eje(0, -1.45, -.03, .12, .64, luzm, p)
    torno(redondo([(.001, 0), (.50, 0), (.60, .35), (.74, 1.6), (.80, 5), (.001, 5)], .12), gris, p, 64, loc=(0, -1.62, -.03), rot=(90, 0, 0))
    for y in (-2.1, -2.3): torno([(.655 + (-2.1 - y) * .1, -.05), (.70 + (-2.1 - y) * .1, 0), (.655 + (-2.1 - y) * .1, .05)], negro if y == -2.1 else luzm, p, 64, loc=(0, y, -.03), rot=(90, 0, 0))
    for s in (-1, 1): tubo([(s * .5, -1.05, .1), (s * .72, -1.4, .28), (s * .66, -1.9, .42), (s * .5, -2.4, .5)], .05, goma, p)
    return g


# ------------------------------------------------------------ objetos
def vaso(loc, esc=1.):
    g = grupo("vaso", None, loc, esc=esc); vi = mat("FFFFFF", .02); vi.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1; vi.node_tree.nodes["Principled BSDF"].inputs["IOR"].default_value = 1.45
    torno(redondo([(.001, 0), (.62, 0), (.76, 2.5), (.72, 2.5), (.575, .14), (.001, .14)], .03), vi, g, 72)
    torno([(.001, .15), (.565, .15), (.66, 1.75), (.001, 1.75)], mat("1E0A05", .08, coat=1), g, 72)
    torno(redondo([(.001, 1.75), (.664, 1.75), (.68, 2.05), (.001, 2.09)], .05), mat("C99F68", .85, relieve=(14, .9)), g, 72)
    return g


def fosforo(x, y, a, z=.05, largo=.62):
    g = grupo("f", None, (x, y, z), (0, 0, a)); m = mat("E8CFA0", .7)
    malla([(sx * largo / 2, sy * .022, sz * .022) for sz in (-1, 1) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m, g, suave=False)
    bola(mat("B3201A", .8, relieve=(40, .6)), g, (largo / 2, 0, 0), (.055, .036, .036))


def anotador(x, y, giro, esc=1.):
    """Hoja de papel con NOS / ELLOS y los puntos en fósforos (de a cinco: cuadrado y diagonal)."""
    c, s = math.cos(R(giro)), math.sin(R(giro)); P = lambda u, v: (x + (u * c - v * s) * esc, y + (u * s + v * c) * esc)
    g = grupo("hoja", None, (x, y, .012), (0, 0, giro), esc); n = 24; v = []
    for j in range(n + 1):
        for i in range(n + 1):
            u, w = i / n * 2 - 1, j / n * 2 - 1; v.append((u * 1.35, w * 1.75, .05 * max(0, u * w - .35) ** 1.5 + .004 * math.sin(6 * u + 4 * w)))
    malla(v, [(j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)], mat("F3EAD2", .85, relieve=(18, .12)), g)
    tinta = mat("20242E", .7); t = lambda a, u, w, h: letras(a, h, tinta, tinta, g, (u, w, .014), (-90, 0, 0), prof=.004, bisel=0, fuente="Mont600.ttf")
    t("NOS", -.67, 1.42, .30); t("ELLOS", .67, 1.42, .30)
    for a, b, d, e in ((-1.2, 1.18, 1.2, 1.18), (0, 1.6, 0, -1.6)): tubo([(a, b, .012), ((a + d) / 2 + .01, (b + e) / 2 + .01, .012), (d, e, .012)], .011, tinta, g)
    def cinco(u, w, k):
        q = .31
        for i, (du, dw, a) in enumerate(((0, q, 0), (q, 0, 90), (0, -q, 0), (-q, 0, 90), (0, 0, 45))[:k]):
            px, py = P(u + du, w + dw); fosforo(px, py, a + giro + (i * 7) % 5 - 2, .045 + (.045 if i == 4 else 0) , .60 * esc * (1.2 if i == 4 else 1))
    cinco(-.67, .68, 5); cinco(-.67, -.18, 5); cinco(-.67, -1.04, 4); cinco(.67, .68, 5); cinco(.67, -.18, 5); cinco(.67, -1.04, 2)


def mazo(x, y, giro, n=22, alto=1.75):
    for i in range(n): acostada("", x + .012 * math.sin(i * 2.1), y + .012 * math.cos(i * 1.7), giro + 1.6 * math.sin(i * 1.3), alto, .012 + .0125 * i, dorso=True, comba=0)


def titulo(m, y=0, alto=1.32, prof=.09, z=.05, x=0, parado=False):
    rot = (0, 0, 0) if parado else (-90, 0, 0); f = "Playfair900.ttf"
    eje = (lambda d: (x, y, z + d)) if parado else (lambda d: (x, y + d, z))
    letras("TRUCO", alto, m, m, None, eje(-.13), rot, prof=prof, bisel=.012, fuente=f, sep=1.03)
    letras("PROYECTO", alto * .235, m, m, None, eje(alto * .50), rot, prof=prof * .6, bisel=.005, fuente="Mont600.ttf", sep=1.75)


def lampara(x, y, fuerza, alto=4.6, tam=.55, color="FFDDB4", a=None):
    l = luz((x, y, alto), a or (x * .9, 0, 0), fuerza, tam, color); l.visible_glossy = False; l.data.shape = "DISK"; return l


def polvo(): pass


# ------------------------------------------------------------ escenas
MARFIL = lambda: mat("FBF0DA", .38, coat=.35, emi=.05)

def base_banner():
    camara((0, -4.6, 9.4), (0, .10, 0), 34, 10.45, .9)


def manos():
    mesa(); titulo(MARFIL(), .08, 1.17)
    acostada("1e", -2.62, .06, -9); acostada("1b", 2.62, .06, 9)
    mano(NARA, (-4.86, -.18, 0), -86, .74, 1); mano(VERD, (4.86, -.18, 0), 86, .74, -1)
    # fuera de la franja: solo en la tele
    acostada("7e", -1.3, 2.15, 14); acostada("3o", .1, 2.35, -7); acostada("12c", 1.5, 2.1, -18)
    mazo(3.9, 2.5, 24); vaso((-4.3, 2.55, 0), .62); vaso((-4.6, -2.4, 0), .62); anotador(3.2, -2.25, -8, .72)
    acostada("", -1.6, -2.05, 12, dorso=True); acostada("", -.7, -2.15, -4, z=.045, dorso=True)
    lampara(-1.8, 2.2, 300); lampara(1.8, 2.2, 300); luz((0, -7, 5), (0, 0, 0), 60, 6, "88A8FF").visible_glossy = False
    luz((-7, 3, 3), (-4.5, 0, .8), 120, 1.5, "FFB070"); luz((7, 3, 3), (4.5, 0, .8), 120, 1.5, "FFB070"); base_banner()


def anotador_b():
    mesa(madera("120A06", "3D2517", "6E4A2E", .38)); titulo(mat("FFC23D", .38, metal=.25, coat=.4, emi=.22), .08, 1.17, prof=.10)
    acostada("1b", -2.62, .10, 11); acostada("1e", -3.30, -.02, 27, z=.045); acostada("7e", 2.62, .10, -10); acostada("7o", 3.4, .0, -25, z=.045)
    anotador(-4.72, .02, 6, .50); vaso((4.95, .25, 0), .52)
    mazo(1.7, 2.45, 78); acostada("12o", -.9, 2.3, -16); acostada("10b", -2.4, 2.5, 9); vaso((-4.6, 2.7, 0), .52)
    acostada("3c", .6, -2.2, 14); acostada("2e", -1.1, -2.1, -20); acostada("", 3.0, -2.1, 40, dorso=True)
    for x, y, a in ((-2.9, -1.75, 20), (-2.6, -2.1, 75), (-3.3, -2.2, -35), (1.9, -2.6, 60)): fosforo(x, y, a)
    lampara(0, 2.6, 560, 5.2, .7); luz((-7, 1, 4), (-3, 0, 0), 130, 2, "FFC890").visible_glossy = False; luz((7, 1, 4), (3, 0, 0), 130, 2, "FFC890").visible_glossy = False
    luz((0, -7, 5), (0, 0, 0), 50, 6, "88A8FF").visible_glossy = False; luz((0, 7, 6), (0, 0, 0), 160, 5, "FFE2B8"); base_banner()


def noche():
    """Cámara baja, luces de patio desenfocadas atrás."""
    mesa(n=10, y0=-7.0); rnd = random.Random(5)
    m = bpy.data.materials.new("n"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    tc = nodo(nt, "ShaderNodeTexCoord"); se = nodo(nt, "ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], se.inputs[0]); mr = nodo(nt, "ShaderNodeMapRange"); mr.inputs[1].default_value = -3; mr.inputs[2].default_value = 16; L(se.outputs[1], mr.inputs[0])
    r = nodo(nt, "ShaderNodeValToRGB"); e = r.color_ramp.elements; e[0].color = lin("2C1812"); e[1].color = lin("070A14"); e.new(.35).color = lin("15131F"); L(mr.outputs[0], r.inputs[0]); em = nodo(nt, "ShaderNodeEmission"); L(r.outputs[0], em.inputs[0]); o = nodo(nt, "ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])
    malla([(-60, -30, 0), (60, -30, 0), (60, 40, 0), (-60, 40, 0)], [(0, 1, 2, 3)], m, None, (0, 34, 0), (90, 0, 0), suave=False)
    for k, (c, f) in enumerate((("FFB65C", 14), ("FFD79A", 12), ("FF8A3C", 12))):
        q = mat(c, .5, emi=f)
        y, h, d = 13 + 5 * k, 4.35 + .3 * k, .55 + .3 * k; n = 22
        cab = [(-17 + 34 * i / 60, y, h - d * (1 - ((i % 30) / 15 - 1) ** 2)) for i in range(61)]; tubo(cab, .02, mat("0C0A0C", .8))
        for i in range(n): x, yy, z = cab[min(60, round((i + .5) * 60 / n))]; bola(q, None, (x, yy, z - .16), (.10, .10, .13))
    titulo(MARFIL(), .9, 1.36, .22, .62, parado=True)
    acostada("1e", -3.02, .3, -12, 2.1); acostada("1b", 3.02, .3, 12, 2.1); acostada("7e", -1.0, -1.9, 9, 2.1); acostada("7o", 1.1, -2.0, -8, 2.1)
    mano(NARA, (-5.25, -.15, 0), -80, .80, 1); mano(VERD, (5.25, -.15, 0), 80, .80, -1)
    vaso((-3.7, 2.6, 0), .60); vaso((3.7, 2.6, 0), .60); mazo(5.9, 1.3, 15, 24)
    lampara(-2.5, -.5, 260, 5, .6, a=(-2.6, -.6, 0)); lampara(2.5, -.5, 260, 5, .6, a=(2.6, -.6, 0)); luz((0, -6, 5), (0, .9, .8), 230, 1.5, "FFE0B8").visible_glossy = False
    luz((0, 6, 5), (0, 0, .6), 260, 3, "FFB45E"); camara((0, -9.6, 3.3), (0, .3, .88), 34, 10.3, .22)


def cam_p(lente=80, foco=9.2, f=1.4, loc=(0, -2.6, 8.8), a=(0, 0, 0)): camara(loc, a, lente, foco, f)

def p_mano():
    mesa(ancho=2.1); acostada("1e", -.32, .30, -10, 2.75, comba=-.03)
    mano(NARA, (2.05, -1.62, 0), 52, .78, -1, baja=((4, 18, 24), (3, 18, 24), (4, 20, 26), (8, 24, 28)), alto=.95); lampara(-2.0, 2.8, 520, 4.6, .5, a=(0, .3, 0)); luz((4, 1.5, 3), (0, -.6, .6), 160, 1.5, "FFB070"); luz((-4, -3, 4), (0, 0, 0), 45, 4, "88A8FF")
    camara((0, -2.8, 8.8), (0, .05, .1), 84, 9.2, 1.6)

def p_ancho():
    mesa(ancho=2.1); acostada("1e", 0, 0, -13, 3.15, .05, comba=-.05); lampara(-2.3, 2.6, 560, 4.0, .4, a=(.1, -.1, 0)); luz((4, -3, 4), (0, 0, 0), 40, 4, "88A8FF"); cam_p(84)

def p_cruz():
    mesa(ancho=2.1); acostada("1b", .58, .02, -21, 2.6, .02); acostada("1e", -.55, .0, 17, 2.6, .06, comba=-.03); lampara(-2.0, 2.8, 560, 4.2, .45, a=(0, 0, 0)); luz((4, -3, 4), (0, 0, 0), 40, 4, "88A8FF"); cam_p(82)

def p_orejear():
    """Una mano de robot levanta la esquina: abajo está el ancho."""
    mesa(ancho=2.1); acostada("1e", .52, .28, -13, 2.6, .02); acostada("", -.62, .34, 9, 2.6, .07, dorso=True)
    mano(VERD, (-2.35, -1.75, 0), -50, .78, 1, baja=((4, 18, 24), (3, 18, 24), (4, 20, 26), (8, 24, 28)), alto=1.0); lampara(2.2, 2.8, 540, 4.4, .45, a=(0, .1, 0)); luz((-4, 1, 3), (-.6, -.8, .6), 140, 1.5, "FFB070"); luz((4, -3, 4), (0, 0, 0), 45, 4, "88A8FF")
    camara((0, -2.8, 8.8), (0, .1, .1), 82, 9.2, 1.6)


if __name__ == "__main__":
    modo, sal, an, mu = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); p = modo.startswith("p_")
    nueva(an, an if p else an * 9 // 16, mu, "8A93A8", .22); globals()["anotador_b" if modo == "anotador" else modo](); sacar(sal)
