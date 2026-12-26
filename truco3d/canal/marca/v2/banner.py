"""Banners v2 (2560x1440; lo importante entra en la franja del medio, 1546x423): python3 banner.py <mesa|anchos> <salida.png> <ancho> <muestras>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from piezas import *


def logo(padre=None, loc=(0, 0, 0), esc=1, lado="B5371A", contorno="1B0E0C"):
    g = grupo("logo", padre, loc, esc=esc); cr = mat("FFF6E3", .35, coat=.4, emi=.12); ro = mat(lado, .35, coat=.4)
    am = mat("F7BE00", .5, coat=.15); am2 = mat("B06A00", .4); bo = mat(contorno, .5)
    letras("TRUCO", 2.62, cr, ro, g, (0, 0, -.42), prof=.5, bisel=.035, sep=1.04, borde=(bo, .075))
    letras("PROYECTO", .80, am, am2, g, (0, 0, .93), prof=.26, bisel=.018, fuente="ArchivoBlack.ttf", sep=1.03, borde=(bo, .05))
    return g


def cielo():
    m = bpy.data.materials.new("cielo"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
    tc = N("ShaderNodeTexCoord"); s = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], s.inputs[0])
    mr = N("ShaderNodeMapRange"); mr.inputs[1].default_value = -9; mr.inputs[2].default_value = 42; L(s.outputs[1], mr.inputs[0])
    r = N("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0; e[0].color = lin("FFC271"); e[1].position = 1; e[1].color = lin("120F33")
    for p, c in ((.10, "FF8F5C"), (.24, "C24E72"), (.42, "5B3283"), (.68, "2A1F5C")): e.new(p).color = lin(c)
    L(mr.outputs[0], r.inputs[0])
    n = N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 1; n.inputs["Detail"].default_value = 7
    mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.035, .22, 1); L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], n.inputs["Vector"])
    nr = N("ShaderNodeMapRange"); nr.inputs[1].default_value = .53; nr.inputs[2].default_value = .75; nr.inputs[4].default_value = .38; L(n.outputs[0], nr.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.inputs[7].default_value = lin("FF9E7A"); L(nr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[6])
    em = N("ShaderNodeEmission"); L(mx.outputs[2], em.inputs[0]); o = N("ShaderNodeOutputMaterial"); L(em.outputs[0], o.inputs[0])
    t = 120; q = malla([(-t, -t, 0), (t, -t, 0), (t, t, 0), (-t, t, 0)], [(0, 1, 2, 3)], m, None, (0, 70, 0), (90, 0, 0), suave=False); q.visible_diffuse = False


def campo():
    rnd = random.Random(7); piso = -6.2
    pa = mat("3A2A3C", .9, relieve=(3, .6)); malla([(-90, -8, piso), (90, -8, piso), (90, 70, piso), (-90, 70, piso)], [(0, 1, 2, 3)], pa, suave=False)
    for y, c, h, k in ((62, "8A4470", 4.2, 1.3), (50, "5B2F5C", 2.6, 4.1), (38, "38204A", 1.3, 8.7)):   # lomas
        n = 120; v = []
        for i in range(n + 1):
            x = -70 + 140 * i / n
            v += [(x, y, piso - 1), (x, y, piso + h * (1.1 + .55 * math.sin(x * .09 + k) + .3 * math.sin(x * .23 + 2 * k)))]
        malla(v, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], mat(c, 1, emi=.35), suave=False)
    # pasto: tres matas repetidas
    matas = []
    for c in ("8C6A3A", "6B5534", "A8743C"):
        v, f = [], []
        for _ in range(26):
            a, d = rnd.uniform(0, 6.28), rnd.uniform(0, .35); x, y = d * math.cos(a), d * math.sin(a); h = rnd.uniform(.5, 1.3); dx = rnd.uniform(-.35, .35); b = len(v)
            v += [(x - .02, y, 0), (x + .02, y, 0), (x + dx * .4 + .014, y, h * .6), (x + dx * .4 - .014, y, h * .6), (x + dx, y, h)]; f += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
        matas.append(malla(v, f, mat(c, .8), None, (0, -50, 0)).data)
    for _ in range(5200):
        y = 3.5 + 34 * rnd.random() ** 1.6; x = rnd.uniform(-1, 1) * (12 + y * .75)
        o = bpy.data.objects.new("p", rnd.choice(matas)); bpy.context.scene.collection.objects.link(o)
        o.location = (x, y, piso); o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); o.scale = (1, 1, rnd.uniform(.7, 1.3))
    # molino
    fe = mat("2A1B33", .6, metal=.3); g = grupo("molino", None, (15.5, 30, piso)); H = 13
    for sx in (-1, 1):
        for sy in (-1, 1): tubo([(sx * 1.5, sy * 1.5, 0), (sx * .2, sy * .2, H)], .09, fe, g)
    for j in range(6):
        a, b = 1.5 - 1.3 * j / 6, 1.5 - 1.3 * (j + 1) / 6; z, z2 = H * j / 6, H * (j + 1) / 6
        for s in (-1, 1): tubo([(-s * a, -a, z), (s * b, -b, z2)], .05, fe, g)
        tubo([(-a, -a, z), (a, -a, z)], .05, fe, g)
    for i in range(18):
        a = 2 * math.pi * i / 18; malla([(math.cos(a - .05) * .7, 0, math.sin(a - .05) * .7), (math.cos(a + .05) * .7, .1, math.sin(a + .05) * .7), (math.cos(a + .13) * 2.7, .3, math.sin(a + .13) * 2.7), (math.cos(a - .11) * 2.7, 0, math.sin(a - .11) * 2.7)], [(0, 1, 2, 3)], fe, g, (0, -.6, H), suave=False)
    aro(1.8, .04, fe, g, (0, -.5, H)); malla([(0, 0, 0), (2.6, 0, -.7), (2.6, 0, .7)], [(0, 1, 2)], fe, g, (.2, .3, H), suave=False)
    # árbol
    tr = mat("24152C", .9); g = grupo("arbol", None, (-18, 30, piso)); tubo([(0, 0, 0), (.3, 0, 2.5), (-.2, 0, 5)], .45, tr, g, radios=[1.3, .9, .6])
    for _ in range(420):
        a = rnd.uniform(0, 6.28); d = 5.2 * math.sqrt(rnd.random()); s = rnd.uniform(.28, .62); al = 2.9 * (1 - (d / 5.4) ** 2)
        bola(tr, g, (d * math.cos(a), d * math.sin(a) * .5, 6.2 + rnd.uniform(-.25, 1) * al), (s, s, s * .7))


def guirnalda(p, q, caida, n):
    """Lamparitas con cable, de p a q."""
    cab = mat("1A1220", .7); foc = mat("FFC766", .3, emi=3.2); pts = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); pts.append(tuple(Vector(p).lerp(Vector(q), t) - Vector((0, 0, caida * 4 * t * (1 - t)))))
    tubo(pts, .022, cab)
    for x, y, z in pts[1::2]:
        torno([(.05, 0), (.05, -.13)], cab, None, 16, loc=(x, y, z)); bola(foc, None, (x, y, z - .25), (.105, .105, .14))


def vaso(loc):
    g = grupo("vaso", None, loc); vi = mat("FFFFFF", .03); vi.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1
    torno(redondo([(.001, 0), (.30, 0), (.36, 1.0), (.33, 1.0), (.275, .06), (.001, .06)], .02), vi, g, 48)
    torno([(.001, .08), (.27, .08), (.315, .76), (.001, .76)], mat("2A0F08", .1, coat=1), g, 48); torno(redondo([(.001, .76), (.318, .76), (.322, .87), (.001, .89)], .03), mat("D9B07A", .8), g, 48)


def jugador(color, x, gira, panuelo, **k):
    g = grupo("j", None, (x, 0, -.18)); c = cabeza(color, g, **k); c.rotation_euler = (0, R(-gira * .25), R(gira)); s = 1 if x < 0 else -1
    b = cuerpo(color, g, panuelo); b.rotation_euler = (0, 0, R(gira * .8)); gu = guante()
    m = grupo("mano", g, (.95 * s, -1.75, -2.35), (-14, 0, 14 * s))       # abanico de tres, de espaldas a la cámara
    for i, a in enumerate((-17, 0, 17)): carta("4c", grupo("e", m, (0, .02 * i, -.5), (0, a, 0)), (0, 0, .85), (0, 0, 180), alto=1.25)
    for i, dx in enumerate((-.16, 0, .16)): tubo([(dx, -.16, -.42), (dx * .9, -.17, -.08)], .09, gu, m)
    bola(gu, m, (0, -.02, -.52), (.27, .22, .24)); torno(redondo([(.001, -.95), (.18, -.95), (.21, -.8), (.19, -.7), (.001, -.7)], .04), gu, m, loc=(0, .05, 0))
    brazo(color, (.55 * s, -.25, -1.55), (1.5 * s, -.6, -3.0), (.95 * s, -1.7, -3.15), g)
    # la otra mano, apoyada en la mesa
    q = (-.55 * s, -1.75, -3.17); brazo(color, (-.6 * s, -.25, -1.6), (-1.35 * s, -.7, -2.9), q, g)
    fundir([(q, (q[0] + .1 * s, q[1] - .22, q[2]), .2, .19)] + [((q[0] + .1 * s + d, q[1] - .3, q[2]), (q[0] + .12 * s + d * 1.5, q[1] - .58, q[2] - .06), .085, .075) for d in (-.13, 0, .13)], gu, g, .016)
    return g


def mesa():
    cielo(); campo()
    jugador(NARANJA, -3.42, 14, "C81E2B", ojo_i="abierto", ojo_d="guino", mira=(.1, -.05), cejas=((.10, -8), (-.09, 10)), boca="media", gorro="rancho", claro="FF8B45")
    jugador(VERDE, 3.42, -14, "F2C230", ojo_i="picaro", ojo_d="abierto", mira=(-.65, 0), cejas=((-.02, 10), (.10, 8)), boca="seria", gorro="boina", bigote=False, claro="2FD08C")
    logo(None, (0, .1, .02), .98)
    ma = mat("7A4524", .5, coat=.25, relieve=(14, .12)); w = rayado(ma, "5E3218", "9A5C30", 1.1, "Y", dureza=.5); w.inputs["Distortion"].default_value = 5; w.inputs["Detail"].default_value = 4; w.inputs["Detail Scale"].default_value = .6
    for i in range(5):                                    # tablones
        o = malla([(a * 5.2, -4.15 + i * .72 + b, c) for c in (-3.75, -3.56) for a, b in ((-1, 0), (1, 0), (1, .70), (-1, .70))],
              [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], ma, suave=False); b = o.modifiers.new("b", "BEVEL"); b.width = .03; b.segments = 3
    for x in (-4.6, 4.6): torno([(.22, -8), (.18, -3.7)], ma, None, 32, loc=(x, -3.7, 0))
    for n, x, y, a in (("1e", -.62, -3.0, 9), ("7e", .30, -2.75, -6), ("3o", 1.05, -3.1, 12), ("12c", -1.5, -2.75, -14)): carta(n, None, (x, y, -3.55 + .004 * x), (-90, 0, a), alto=1.2)
    for i in range(16): carta("dorso", None, (2.15 + .006 * (i % 3), -2.75, -3.55 + .012 * i), (-90, 180, 80 + (i % 4)), alto=1.05)
    vaso((-4.55, -3.0, -3.56)); vaso((4.6, -3.1, -3.56))
    guirnalda((-9.5, 2, 3.9), (0, 1.5, 4.3), 1.0, 8); guirnalda((0, 1.5, 4.3), (9.5, 2, 3.9), 1.0, 8); guirnalda((-12, 7, 4.6), (12, 7, 5.4), 1.3, 15)
    luz((-4, -8, 6), (0, 0, -.5), 1350, 4, "FFF6EC"); luz((5, -8, 3), (0, 0, -.5), 650, 5, "FFF2E6"); luz((0, -7, 1), (0, 0, -1), 260, 5, "FFF2E8")
    luz((-8, 4, 3), (-3, 0, 0), 900, 2.5, "FF7A4A"); luz((8, 4, 3), (3, 0, 0), 900, 2.5, "FF9A5A"); luz((0, 3, 6), (0, 0, 0), 500, 4, "B08CFF")
    camara((0, -26, .55), (0, 0, 0), 60.5, 26, .2)


def anchos():
    fondo("C2331F", "210507", y=9, z=0, radio=11, rayos=(12, .16)); rnd = random.Random(11)
    logo(None, (0, -.3, .02), 1.0, "8E1C10", "180405")
    espada(None, loc=(-3.40, -.2, .54), rot=(0, 9, 0), esc=.55); basto(None, loc=(3.40, -.2, .53), rot=(0, -9, 0), esc=.55)
    for lado, ns in ((-1, ("3b", "2o", "1e")), (1, ("7e", "7o", "1b"))):
        h = grupo("abanico", None, (5.7 * lado, .4, -1.0), (0, 6 * lado, -8 * lado))
        for i, n in enumerate(ns): carta(n, grupo("e", h, (0, -.06 * i, 0), (0, (-26, 0, 26)[i], 0)), (0, 0, 1.15), alto=1.65, curva=.03)
    for x, z, y, r in ((-5.9, -3.0, -1.5, .85), (5.2, 3.0, 1, .8), (-3.0, 3.1, 4, .7), (1.7, -3.0, -2, .8), (-.6, -3.3, 5, .55), (7.3, -3.0, 5, .6), (-7.4, 3.0, 5, .6), (.6, 3.2, 6, .55)):
        moneda(None, r, loc=(x, y, z), rot=(rnd.uniform(-35, 35), rnd.uniform(-40, 40), rnd.uniform(-45, 45)))
    for n, x, z, y, r in (("12o", -4.6, 3.0, 2, (15, -24, 20)), ("11e", 4.3, -3.2, .5, (-20, 28, -25)), ("4b", -8.4, -2.2, 4, (20, 30, 35)), ("dorso", 8.4, 2.0, 4, (10, -20, 30)), ("10b", -2.4, -3.0, 1, (-25, 15, 25)), ("12b", 2.4, 3.1, 3, (10, 14, -20))):
        carta(n, None, (x, y, z), r, alto=1.7, curva=.08)
    luz((-5, -9, 7), (0, 0, 0), 1700, 5, "FFFCF6"); luz((6, -9, 2), (0, 0, 0), 700, 6, "FFFAF2"); luz((0, -9, -5), (0, 0, 0), 250, 6, "FFE8D0")
    luz((-9, 5, 4), (-2, 0, 0), 1000, 3, "FFD27A"); luz((9, 5, 4), (2, 0, 0), 1000, 3, "FFD27A")
    camara((0, -26, 0), (0, 0, 0), 60.5, 26, .12)


if __name__ == "__main__":
    modo, sal, an, mu = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    nueva(an, an * 9 // 16, mu, *(("A9A4D8", .5) if modo == "mesa" else ("FFF6EE", .45))); globals()[modo](); sacar(sal)
