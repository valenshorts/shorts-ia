"""El salón del Mundial (30/12, Valentín: "un lugar estilo torneo... donde estén todos los personajes, como en un torneo de ajedrez").
Ocho mesas: la que se juega adelante, y las otras siete atrás con los catorce que quedan, moviéndose. El lugar de adelante es
siempre el mismo; quién juega ahí lo dice MUNDIAL=<id del partido> (mundial.json). Unidades en metros, cámara del lado de -Y."""
import json, math, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "duo")]
from base import *
from lugares import luz, madera, tubo
from equipos import IAS
import gorros

LETRA = os.path.join(AQUI, "..", "prueba4", "fuentes", "VT323-Regular.ttf"); FU = os.path.join(AQUI, "..", "canal", "marca", "fuentes"); CG = dict(A=(1.0, 0.55, 0.05), B=(0.10, 0.45, 1.0), C=(1.0, 0.10, 0.10), D=(0.14, 0.70, 0.18))
LUGAR = [(-3.25, 1.50), (3.25, 1.50), (-1.95, 4.15), (1.95, 4.15), (-5.4, 4.5), (5.4, 4.5), (0.0, 6.8)]          # las otras siete mesas
XS, YS, ZS = 10.5, 11.5, 7.0
M_ = json.load(open(f"{AQUI}/mundial.json")); PARTIDOS = [p for p in M_["partidos"] if p["fecha"] == int(os.environ.get("FECHA", 1))]
CASA = dict(A1=0, A2=4, B1=2, B2=6, C2=3, D1=1, D2=5)          # cada partido tiene su mesa; C1 está en la del centro, y se corre al hueco cuando adelante juega otro
GENTE = []          # (personaje, actor, yaw de la mesa, cartas) de las mesas de atrás


def fichas():
    import personajes as Z
    Z.EXTRA.update({k: getattr(gorros, k) for k in gorros.FICHAS if hasattr(gorros, k)})
    for k, (c, a, t, g) in gorros.FICHAS.items(): Z.FICHAS["m_" + k] = dict(color=c, aro=a, nombre=IAS[k]["nombre"], tam=t, gorro=g)
    return Z


def cil_rapido(self, r, h, loc, m, n=48, rot=(0, 0, 0), esc=(1, 1, 1)):
    """El cilindro de personajes.py hecho sin bpy.ops: con el salón lleno, cada operador recorre toda la escena (90 s de armado)."""
    n = min(n, 40); v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z) for z in (-h / 2, h / 2) for k in range(n)]
    o = malla("cil", v, [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
    for q in list(o.data.polygons)[-2:]: q.use_smooth = False
    o.location = loc; o.rotation_euler = rot; o.scale = esc; return o


def mundo(c, e):
    w = bpy.data.worlds.new("salon"); bpy.context.scene.world = w; b = w.node_tree.nodes["Background"]; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = e


def luces(hora=None):
    """Luz de los que juegan adelante (en las dos capas): un foco de torneo arriba y relleno parejo para las caras."""
    mundo((0.50, 0.58, 0.80), 0.20)
    luz("foco_m", "AREA", (0, 0.2, 3.6), 120, (1.0, 0.93, 0.82), 1.1, a=(0, 0, 0.8))
    luz("relleno", "AREA", (0.6, -3.4, 2.7), 92, (1.0, 0.95, 0.90), 2.6, a=(0, 0, 1.0))
    luz("relleno2", "AREA", (2.8, -2.0, 1.9), 26, (0.95, 0.94, 1.0), 1.6, a=(0.2, 0, 1.1)); luz("contra", "AREA", (-3.0, 2.6, 3.0), 70, (0.55, 0.70, 1.0), 1.4, a=(0, 0, 1.1)); luz("contra2", "AREA", (3.0, 2.6, 3.0), 70, (1.0, 0.75, 0.45), 1.4, a=(0, 0, 1.1))


def pantalla(ruta):
    """El tablero gigante del fondo: el nombre del torneo y los cuatro grupos."""
    from PIL import Image, ImageDraw, ImageFont
    F = lambda s: ImageFont.truetype(LETRA, int(s * 1.45)); W, H = 2000, 760; im = Image.new("RGB", (W, H), (8, 16, 44)); d = ImageDraw.Draw(im)
    for x in range(-H, W, 90): d.line((x, H, x + H, 0), fill=(12, 24, 62), width=30)
    if os.environ.get("VERT"):          # en vertical la libreta y las cartas jugadas tapan los costados: el cartel dice lo suyo en el medio
        for t, y, z, c in (("MUNDIAL", 165, 235, (255, 214, 90)), ("DE TRUCO", 400, 235, (255, 214, 90)), ("FASE DE GRUPOS", 620, 120, (235, 240, 255))): d.text((1056, y), t, fill=c, font=F(z), anchor="mm")
        im.save(ruta); return ruta
    d.text((W / 2, 105), "MUNDIAL DE TRUCO", fill=(255, 214, 90), font=F(150), anchor="mm"); d.text((W / 2, 222), "FASE DE GRUPOS", fill=(235, 240, 255), font=F(66), anchor="mm")
    for i, (g, ks) in enumerate(M_["grupos"].items()):
        x = 40 + i * 485; c = tuple(int(255 * v ** 0.45) for v in CG[g]); d.rounded_rectangle((x, 290, x + 465, 735), 22, fill=(18, 32, 78)); d.rounded_rectangle((x, 290, x + 465, 368), 22, fill=c); d.text((x + 232, 329), f"GRUPO {g}", fill=(8, 14, 34), font=F(50), anchor="mm")
        for j, k in enumerate(ks): d.text((x + 28, 418 + j * 84), IAS[k]["nombre"], fill=(240, 244, 255), font=F(48), anchor="lm")
    im.save(ruta); return ruta


def plano(nombre, ruta, w, h, loc, giro=0, emis=0.0):
    from mesa import mat_imagen
    m = mat_imagen("im_" + nombre, ruta, 0.4, emis); o = malla(nombre, [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, False); uv = o.data.uv_layers.new(name="u")
    for li, q in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = q
    o.location = loc; o.rotation_euler = (0, 0, giro); return o


def bandera(ruta, g):
    from PIL import Image, ImageDraw, ImageFont
    F = lambda s: ImageFont.truetype(LETRA, int(s * 1.45)); c = tuple(int(255 * v ** 0.45) for v in CG[g]); im = Image.new("RGB", (400, 1000), c); d = ImageDraw.Draw(im)
    d.rectangle((22, 22, 378, 978), outline=(255, 255, 255), width=8); d.text((200, 190), "GRUPO", fill=(255, 255, 255), font=F(78), anchor="mm"); d.text((200, 500), g, fill=(255, 255, 255), font=F(420), anchor="mm"); d.text((200, 830), "TRUCO", fill=(255, 255, 255), font=F(78), anchor="mm"); im.save(ruta); return ruta


def copa(x, y):
    o = mat("oro_copa", (1.0, 0.66, 0.16), 0.16, metal=1.0, emis=((1.0, 0.6, 0.12), 0.10)); n = mat("base_copa", (0.02, 0.02, 0.03), 0.25, capa=0.6); g = vacio("copa", (x, y, 0))
    torno("pedestal", [(0.46, 0), (0.46, 0.08), (0.36, 0.12), (0.34, 1.02), (0.44, 1.08), (0.44, 1.14)], n, padre=g, n=48)
    torno("trofeo", [(0.22, 1.14), (0.22, 1.24), (0.10, 1.30), (0.06, 1.48), (0.09, 1.56), (0.24, 1.72), (0.30, 1.96), (0.31, 2.14), (0.29, 2.14), (0.27, 1.96), (0.02, 1.72)], o, padre=g, n=56, tapas=False)
    for s in (-1, 1): curva("asa", [(s * 0.27, 0, 2.06), (s * 0.50, 0, 2.10), (s * 0.47, 0, 1.80), (s * 0.20, 0, 1.70)], [0.026] * 4, o, g, 3)


def tribuna(rng):
    """El público: discos y cuerpos simples en gradas, apagados, para que el salón esté lleno. No son jugadores."""
    from mesa import caja
    es = mat("grada", (0.030, 0.040, 0.085), 0.8); cols = [(0.26, 0.10, 0.10), (0.10, 0.16, 0.30), (0.12, 0.24, 0.16), (0.30, 0.24, 0.10), (0.22, 0.12, 0.28), (0.24, 0.24, 0.27)]; mod = []
    for i, c in enumerate(cols):
        m = mat(f"pub{i}", tuple(v * 0.30 for v in c), 0.8); f = mat(f"pubc{i}", tuple(v * 0.62 for v in c), 0.7); a = torno("pub_c", [(0.02, 0), (0.17, 0), (0.19, 0.30), (0.10, 0.42), (0.02, 0.44)], m, n=14); b = torno("pub_d", [(0.004, -0.03), (0.19, -0.03), (0.20, 0), (0.19, 0.03), (0.004, 0.03)], f, n=20)
        for o in (a, b): bpy.context.scene.collection.objects.unlink(o)
        mod.append((a, b))
    def gente(x, y, z, mira):
        a, b = mod[rng.integers(len(mod))]; g = vacio("pub", (x, y, z)); g.rotation_euler = (0, 0, mira + rng.normal(0, 0.18)); e = rng.uniform(0.90, 1.08); g.scale = (e,) * 3
        for o, l, r in ((a, (0, 0, 0), (0, 0, 0)), (b, (0, -0.02, 0.60), (R_90, 0, 0))): q = o.copy(); bpy.context.scene.collection.objects.link(q); q.parent = g; q.location = l; q.rotation_euler = r
    for f in range(5):
        z = 0.35 + 0.42 * f
        for s in (-1, 1):
            x = s * (7.9 + 0.62 * f); caja("grada", (0.62, 13.0, z), (x, 4.2, z / 2), es, 0.01)
            for y in np.arange(-1.9, 10.4, 0.52):
                if rng.random() < 0.90: gente(x, y + rng.normal(0, 0.05), z, -s * math.pi / 2)
        if f < 4:
            y = 9.35 + 0.55 * f
            for s in (-1, 1):
                caja("grada_f", (4.6, 0.55, z), (s * 4.6, y, z / 2), es, 0.01)
                for x in np.arange(2.55, 6.8, 0.52):
                    if rng.random() < 0.90: gente(s * x + rng.normal(0, 0.05), y, z, 0)


R_90 = math.pi / 2


def mesa_llena(i, p, xy, rng):
    """Una mesa de atrás con sus dos jugadores, las cartas en la mano y alguna jugada."""
    import mesa as T, escena1v1 as E
    from animar import Actor
    Z = sys.modules["personajes"]; g = vacio(f"mesa_{i}", (*xy, 0)); piezas = T.mesa(); [setattr(o, "parent", g) for o in piezas]; T.agua(g)
    mazo = list(json.loads(json.dumps(["1e", "1b", "7e", "7o", "3e", "3b", "2o", "2c", "12e", "11b", "10o", "6c", "5e", "4b", "3o", "12c", "2e", "7c", "11o", "1c"]))); rng.shuffle(mazo); tir = int(rng.integers(0, 4))
    for lado, k in (("claude", p["uno"]), ("gpt", p["dos"])):
        s = T.silla(lado); s.parent = g; loc = (xy[0] + T.LADO[lado] * T.R, xy[1], 0); P = Z.Personaje("m_" + k, loc, T.YAW[lado]); A = Actor(k, 11 + 7 * i + (lado == "gpt"), 9.0); raiz = Matrix.Translation(loc) @ Matrix.Rotation(T.YAW[lado], 4, "Z"); n = max(1, 3 - (tir + (lado == "gpt")) // 2)
        for j in range(n): o = T.carta(mazo.pop()); q, r = E.pose_abanico(j, n); o.rotation_mode = "QUATERNION"; o.location = raiz @ q; o.rotation_quaternion = raiz.to_quaternion() @ r
        for j in range(3 - n): o = T.carta(mazo.pop()); q, y = T.lugar_jugada(lado, j); o.location = q + Vector((*xy, 0)); o.rotation_euler = (0, 0, y)
        r = np.random.default_rng(50 + 13 * i + (lado == "gpt")); t = r.uniform(0.2, 1.0); A.hab = []
        for u in range(4):
            if t > 3.6: break
            A.mirar(t, ("rival", "cartas", "mesa", "rival")[(u + i + (lado == "gpt")) % 4]); A.gesto(t, ceja=r.uniform(0, 0.6), sonrisa=r.choice([-0.3, 0.15, 0.45, 0.8]), incl=r.uniform(1, 6)); t += r.uniform(1.1, 1.9)
        if (i + (lado == "gpt")) % 2: A.hab = [(r.uniform(0.3, 2.2), r.uniform(0.7, 1.3))]
        GENTE.append((P, A, T.LADO[lado], lado))


def posar_gente(t, abre=36):
    """Un instante de las mesas de atrás (t de 0 a 4 s; el montaje lo recorre ida y vuelta)."""
    for P, A, s, lado in GENTE:
        d = A.pose(t); d["abre"] = s * (abre[lado] if isinstance(abre, dict) else abre)
        for a, l in A.hab:
            if a <= t < a + l: d["boca"] = (0.25 + 0.55 * abs(math.sin(t * 11)), 1, 0.1, 0)
        P.posar(d)


def salon(hora=None, detalle=1.0, mesas=True):
    from mesa import caja, mat_imagen
    rng = np.random.default_rng(77); luces(hora); GENTE.clear(); fichas(); q = lambda n, v, m: malla(n, v, [(0, 1, 2, 3)], m, False)
    piso = madera("parquet", (0.115, 0.060, 0.028), (0.20, 0.110, 0.052), (0.28, 0.165, 0.082), (0.8, 7, 1), 0.24, 0.35, 8); az = mat("alfombra", (0.020, 0.060, 0.200), 0.95, bump=(160, 0.8), tela=0.3); bo = mat("borde", (0.75, 0.50, 0.12), 0.8)
    q("piso", [(-XS, -8, 0), (XS, -8, 0), (XS, YS, 0), (-XS, YS, 0)], piso); q("borde", [(-7.32, -4.12, 0.006), (7.32, -4.12, 0.006), (7.32, 8.92, 0.006), (-7.32, 8.92, 0.006)], bo); q("alfombra", [(-7.2, -4.0, 0.012), (7.2, -4.0, 0.012), (7.2, 8.8, 0.012), (-7.2, 8.8, 0.012)], az)
    pa = mat("pared", (0.018, 0.030, 0.085), 0.7); q("fondo", [(-XS, YS, 0), (XS, YS, 0), (XS, YS, ZS), (-XS, YS, ZS)], pa)
    for s in (-1, 1): q("lat", [(s * XS, -8, 0), (s * XS, YS, 0), (s * XS, YS, ZS), (s * XS, -8, ZS)], pa)
    q("techo", [(-XS, -8, ZS), (-XS, YS, ZS), (XS, YS, ZS), (XS, -8, ZS)], mat("techo", (0.010, 0.014, 0.035), 0.9))
    # la pantalla gigante, la copa y las banderas de los grupos
    ruta = pantalla("/tmp/mundial_pantalla.png"); caja("marco_p", (8.4, 0.20, 3.36), (0, YS - 0.25, 3.72), mat("marco_p", (0.02, 0.02, 0.03), 0.3), 0.02); plano("pantalla", ruta, 8.1, 3.08, (0, YS - 0.37, 3.72), 0, 1.15)
    copa(0, 9.45)
    for i, g in enumerate("ABCD"):
        r = bandera(f"/tmp/mundial_b{g}.png", g); x = (-7.9, -5.35, 5.35, 7.9)[i]; plano("ban" + g, r, 1.30, 3.25, (x, YS - 0.30, 4.35), 0, 0.42)
    # columnas de luz y reflectores
    for x, c in ((-9.4, (0.10, 0.45, 1.0)), (-6.62, (1.0, 0.62, 0.15)), (6.62, (1.0, 0.62, 0.15)), (9.4, (0.10, 0.45, 1.0))): caja("tira", (0.09, 0.05, 6.2), (x, YS - 0.12, 3.3), mat("tira", (0, 0, 0), emis=(c, 7.0)), 0.004)
    hi = mat("estructura", (0.09, 0.09, 0.10), 0.35, metal=0.8); fo = mat("reflector", (0, 0, 0), emis=((1.0, 0.92, 0.78), 26.0))
    for y in (2.8, 6.4, 9.4):
        for dz in (0, 0.28): tubo((-XS, y, 5.55 + dz), (XS, y, 5.55 + dz), 0.035, hi, None, 8)
        for x in np.arange(-9, 9.1, 1.0): tubo((x, y, 5.55), (x + 0.5, y, 5.83), 0.016, hi, None, 6); tubo((x + 0.5, y, 5.83), (x + 1.0, y, 5.55), 0.016, hi, None, 6)
        for x in (-7.2, -4.4, -1.6, 1.6, 4.4, 7.2): caja("foco", (0.30, 0.26, 0.26), (x, y - 0.05, 5.33), hi, 0.02); o = torno("lente", [(0.004, 0), (0.105, 0)], fo, n=24, tapas=False); o.location = (x, y - 0.20, 5.30); o.rotation_euler = (math.radians(62), 0, 0)
    # luz de sala: una por mesa de atrás, más el baño del público
    for i, (x, y) in enumerate(LUGAR): luz(f"l_m{i}", "AREA", (x, y - 0.5, 3.7), 78, (1.0, 0.93, 0.82), 1.0, a=(x, y, 0.9)); luz(f"l_f{i}", "AREA", (x * 0.92, y - 2.3, 2.6), 26, (1.0, 0.95, 0.90), 1.4, a=(x, y, 1.2))
    for s in (-1, 1): luz("bano", "AREA", (s * 5.2, 3.5, 5.0), 150, (0.55, 0.68, 1.0), 4.0, a=(s * 9.2, 4.0, 1.2))
    luz("bano_f", "AREA", (0, 6.2, 5.2), 130, (0.70, 0.78, 1.0), 4.0, a=(0, 10.2, 1.2))
    tribuna(rng)
    # cordón dorado delante de la tribuna
    for s in (-1, 1):
        for y in np.arange(-3, 8.9, 1.7): torno("poste", [(0.13, 0), (0.13, 0.02), (0.022, 0.04), (0.022, 0.92), (0.045, 0.94), (0.045, 0.98)], bo, n=16).location = (s * 7.05, y, 0.012)
        pts = [(s * 7.05, y, 0.86 - 0.16 * math.sin(math.pi * (((y + 3) / 1.7) % 1))) for y in np.arange(-3, 8.85, 0.17)]; curva("cordon", pts, [0.020] * len(pts), mat("cordon", (0.45, 0.02, 0.03), 0.7), None, 2, "POLY")
    if mesas:
        Z = sys.modules["personajes"]; lento, Z.Personaje._cil = Z.Personaje._cil, cil_rapido
        aca = (os.environ.get("MUNDIAL") or "").split("_")[-1]
        for i, p in enumerate(PARTIDOS):
            q = p["id"].split("_")[-1]
            if q != aca: mesa_llena(i, p, LUGAR[CASA[q]] if q in CASA else LUGAR[CASA[aca]] if aca in CASA else (0.0, 0.0), rng)
        Z.Personaje._cil = lento; posar_gente(0.5)
