"""Las cinco sedes del Mundial (31/12, Valentín: "imaginate cada lugar": fecha 2, fecha 3, cuartos, semi y final).
Reglas suyas: las mesas NO se mueven nunca (la cámara va de mesa en mesa), agua en todas las mesas (nada de Fernet), y una sola letra en
todo: la de los subtítulos (VT323). Personajes, cartas y medidas de la mesa: los de siempre. El salón del episodio 1 (salon.py) queda igual.

  python3 sedes.py cuadro <sede> <cámara|x,y,z,mx,my,mz,lente> <t> salida.png [cámara t salida]...
  python3 sedes.py paseo  <sede> <carpeta> i/n          recorrido de mesa en mesa a 60 cuadros
  ANCHO=1600 MUESTRAS=32 ...
"""
import json, math, os, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI, os.path.join(AQUI, "..", "duo")]; os.environ["LUGAR"] = "salon"
import bpy
from base import *
import lugares, mesa as T, salon as S0
from lugares import copias, luz, madera, tubo, mat_hoja, hojas_copa
from mesa import caja, mat_imagen, TAPA, MX, MY

LETRA = os.path.join(AQUI, "..", "prueba4", "fuentes", "VT323-Regular.ttf")
CEL, BLA, ORO = (0.20, 0.52, 0.86), (0.86, 0.88, 0.90), (1.0, 0.62, 0.14)
srgb = lambda c: tuple(int(255 * min(1, v) ** (1 / 2.2)) for v in c)
OCHO = [(-4.8, 0.0), (-1.6, 0.0), (1.6, 0.0), (4.8, 0.0), (-4.8, 4.4), (-1.6, 4.4), (1.6, 4.4), (4.8, 4.4)]
_n = [0]


# ---------------------------------------------------------------- carteles: siempre la letra de los subtítulos
def emblema(d, cx, cy, R, col, ancho=None):
    """«El Treinta»: seis cuadraditos de anotar en ronda, cada uno con su diagonal. 6 x 5 = 30."""
    a = ancho or max(2, int(R * 0.075))
    for k in range(6):
        t = math.radians(60 * k - 90); x, y = cx + 0.70 * R * math.cos(t), cy + 0.70 * R * math.sin(t); r = 0.265 * R; g = t + math.pi / 4; q = [(x + r * math.cos(g + math.pi / 2 * i), y + r * math.sin(g + math.pi / 2 * i)) for i in range(4)]
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2)):
            d.line((*q[i], *q[j]), fill=col, width=a)
        for v in q: d.ellipse((v[0] - a * 0.62, v[1] - a * 0.62, v[0] + a * 0.62, v[1] + a * 0.62), fill=col)
    d.ellipse((cx - 0.17 * R, cy - 0.17 * R, cx + 0.17 * R, cy + 0.17 * R), fill=col)


def cartel(w, h, loc, lineas, fondo=(8, 16, 44), giro=0.0, emis=0.0, borde=None, incl=0.0, ppm=None, rug=0.6, emb=()):
    """Un plano con texto. lineas = [(texto, x 0-1, y 0-1, alto en fracción de h, color[, ancla])]. Mira hacia -Y con giro 0."""
    from PIL import Image, ImageDraw, ImageFont
    _n[0] += 1; ppm = ppm or min(700, 2200 / w); W, H = int(w * ppm), int(h * ppm); im = Image.new("RGB", (W, H), fondo); d = ImageDraw.Draw(im)
    if borde: g = max(3, int(min(W, H) * 0.022)); d.rectangle((g * 2, g * 2, W - g * 2, H - g * 2), outline=borde, width=g)
    for ln in lineas:
        t, x, y, a, c = ln[:5]; an = ln[5] if len(ln) > 5 else "mm"; s = max(16, int(a * H)); f = ImageFont.truetype(LETRA, s)
        while d.textlength(t, font=f) > W * ((0.92 if not emb or h > w * 0.7 else 0.74) if an == "mm" else 0.98 - x) and s > 12: s -= 2; f = ImageFont.truetype(LETRA, s)
        d.text((x * W, y * H), t, font=f, fill=c, anchor=an, stroke_width=s // 95, stroke_fill=c)
    for x, y, R, c in emb: emblema(d, x * W, y * H, R * H, c)
    r = f"/tmp/cartel_{os.getpid()}_{_n[0]}.png"; im.save(r); o = imagen(r, w, h, loc, giro, emis, incl, rug); o["texto"] = " ".join(l[0] for l in lineas); return o


def imagen(ruta, w, h, loc, giro=0.0, emis=0.0, incl=0.0, rug=0.6):
    m = mat_imagen("cartel", ruta, rug, emis); o = malla("cartel", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], m, False); uv = o.data.uv_layers.new(name="u")
    for li, q in zip(o.data.polygons[0].loop_indices, ((0, 0), (1, 0), (1, 1), (0, 1))): uv.data[li].uv = q
    o.location = loc; o.rotation_euler = (incl, 0, giro); return o


# ---------------------------------------------------------------- piezas que comparten todas
def clonar(o, padre=None):
    """Copia un objeto con todo lo que cuelga, compartiendo la malla (no pesa)."""
    c = o.copy(); bpy.context.scene.collection.objects.link(c)
    if padre is not None: c.parent = padre
    for h in o.children: clonar(h, c)
    return c


def _rev(perfil, n, f=lambda p: p):
    v = [f((r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), z)) for r, z in perfil for k in range(n)]
    return v, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(perfil) - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((len(perfil) - 1) * n + k for k in range(n))]


COLORES = [(0.42, 0.12, 0.10), (0.10, 0.20, 0.44), (0.12, 0.32, 0.18), (0.46, 0.33, 0.09), (0.28, 0.13, 0.38), (0.36, 0.36, 0.40), (0.08, 0.34, 0.36), (0.45, 0.20, 0.06)]


ROJIBLANCO = [(0.80, 0.020, 0.026), (0.92, 0.90, 0.86), (0.62, 0.012, 0.020), (0.88, 0.86, 0.82), (0.78, 0.03, 0.03), (0.95, 0.93, 0.90), (0.34, 0.30, 0.30), (0.70, 0.02, 0.03)]
def modelos_publico(parado=False, brillo=1.0, ojos=True, colores=None):
    """Espectadores: disco liso y cuerpo simple, más apagados y más chicos que los jugadores. Miran a -Y."""
    out = []; bl = mat("pub_ojo", (0.55 * brillo,) * 3, 0.6); ne = mat("pub_pup", (0.01,) * 3, 0.6); h = 0.62 if parado else 0.0
    for i, c in enumerate(colores or COLORES):
        g_ = sum(c) / 3; c = tuple(v * 0.62 + g_ * 0.38 for v in c) if not colores else c; mc = mat("pub_c", tuple(v * 0.45 * brillo for v in c), 0.8); md = mat("pub_d", tuple(v * 0.80 * brillo for v in c), 0.7); zc = 0.72 + h; al = lambda p: (p[0], -p[2], p[1] + zc)
        pz = [(*_rev([(0.03, 0), (0.17, 0.0), (0.19, 0.28 + h), (0.15, 0.42 + h), (0.04, 0.47 + h)], 10), 0), (*_rev([(0.215, -0.03), (0.23, 0), (0.215, 0.03)], 18, al), 1)]
        if ojos:
            for s in (-1, 1):
                pz.append((*_rev([(0.050, 0.030), (0.046, 0.040)], 10, lambda p, s=s: al((p[0] + s * 0.078, p[1] * 1.2 + 0.045, p[2]))), 2)); pz.append((*_rev([(0.024, 0.041), (0.022, 0.047)], 8, lambda p, s=s: al((p[0] + s * 0.078, p[1] + 0.040, p[2]))), 3))
            y = (-0.075, -0.085)[i % 2]; b = [al((x, y - (0.028 if i % 3 else 0.0) * math.cos(x / 0.075 * 1.57) + e, 0.036)) for e in (0, -0.017) for x in np.linspace(-0.075, 0.075, 7)]; pz.append((b, [(k, k + 1, k + 8, k + 7) for k in range(6)], 3))
        vs, fs, mi = [], [], []
        for v, f, m in pz: n0 = len(vs); vs += v; fs += [tuple(a + n0 for a in q) for q in f]; mi += [m] * len(f)
        o = malla("espectador", vs, fs, mc)
        for m in (md, bl, ne): o.data.materials.append(m)
        o.data.polygons.foreach_set("material_index", mi[:len(o.data.polygons)]); out.append(o)
    return out


def publico(pts, mirar, rng, parado=False, brillo=1.0, ojos=True, lleno=0.93, nombre="publico", colores=None):
    """pts = [(x, y, z)]; mirar = (x, y) o función(p) -> (x, y)."""
    P = np.array(pts, float); P = P[rng.random(len(P)) < lleno]; n = len(P); P[:, :2] += rng.normal(0, 0.035, (n, 2)); M = np.array([mirar(p) if callable(mirar) else mirar for p in P]); d = M - P[:, :2]
    g = np.zeros((n, 3)); g[:, 2] = np.arctan2(d[:, 0], -d[:, 1]) + rng.normal(0, 0.16, n); mo = modelos_publico(parado, brillo, ojos, colores); return copias(nombre, P, g, rng.uniform(0.86, 1.12, n) if parado else rng.uniform(0.92, 1.10, n), mo, rng.integers(0, len(mo), n))


def pano(c1, borde, brillo=None):
    """Mesa con las medidas de siempre: tapa forrada en paño y un marco de madera (o de metal) alrededor."""
    g = vacio("mesa_modelo"); pa = mat("pano", c1, 0.95, tela=0.35, bump=(420, 0.55)); b = borde if not isinstance(borde, tuple) else mat("marco_mesa", borde, 0.35, metal=0.6)
    caja("tapa", (2 * MX - 0.05, 2 * MY - 0.05, 0.03), (0, 0, TAPA - 0.015), pa, 0.001, g)
    for s in (-1, 1):
        caja("marco", (0.042, 2 * MY, 0.050), (s * (MX - 0.021), 0, TAPA - 0.021), b, 0.008, g); caja("marco", (2 * MX - 0.08, 0.042, 0.050), (0, s * (MY - 0.021), TAPA - 0.021), b, 0.008, g); caja("faldon", (0.026, 2 * MY - 0.20, 0.08), (s * (MX - 0.06), 0, TAPA - 0.085), b, 0.004, g); caja("faldon", (2 * MX - 0.12, 0.026, 0.08), (0, s * (MY - 0.10), TAPA - 0.085), b, 0.004, g)
        for u in (-1, 1): caja("pata", (0.058, 0.058, TAPA - 0.04), (s * (MX - 0.065), u * (MY - 0.105), (TAPA - 0.04) / 2), b, 0.008, g)
    if brillo:          # tira de luz abajo del borde
        for s in (-1, 1): caja("tira", (0.010, 2 * MY - 0.02, 0.012), (s * (MX + 0.002), 0, TAPA - 0.052), brillo, 0.002, g); caja("tira", (2 * MX - 0.02, 0.010, 0.012), (0, s * (MY + 0.002), TAPA - 0.052), brillo, 0.002, g)
    return g


def agua():
    """Para cada jugador, su botellita de agua sin marca y su vaso, de su lado y contra el fondo de la mesa. Más el mazo. Nada de Fernet ni gaseosa (31/12)."""
    g = vacio("agua_modelo"); pet = mat("pet", (0.86, 0.95, 1.0), 0.04, trans=1.0, alfa=0.30); aq = mat("agua_b", (0.62, 0.84, 0.95), 0.03, trans=0.9, alfa=0.45); ta = mat("tapa_agua", (0.05, 0.28, 0.70), 0.4); et = mat("faja", (0.30, 0.62, 0.90), 0.5); vi = mat("vidrio_v", (1, 1, 1), 0.02, trans=1.0, alfa=0.28); pf = [(0.024, 0), (0.030, 0.005), (0.031, 0.04), (0.029, 0.058), (0.031, 0.075), (0.031, 0.130), (0.027, 0.152), (0.015, 0.178), (0.0125, 0.188), (0.0125, 0.203)]
    for s, h, niv in ((-1, 0.070, 6), (1, 0.052, 5)):
        b = vacio("botella", (s * 0.300, 0.560, TAPA), g); torno("pet", pf, pet, padre=b, n=28); torno("agua", [(max(0.004, r - 0.003), z + 0.002) for r, z in pf[:niv]], aq, padre=b, n=24); torno("tapa", [(0.0155, 0.191), (0.0155, 0.210), (0.012, 0.213)], ta, padre=b, n=18); torno("faja", [(0.0318, 0.078), (0.0318, 0.122)], et, padre=b, n=28, tapas=False)
        v = vacio("vaso", (s * 0.215, 0.492, TAPA), g); rr = lambda z: 0.026 + 0.007 * z / 0.105; torno("vaso", [(0.016, 0), (0.026, 0), (0.033, 0.105), (0.0308, 0.105), (rr(0.010) - 0.0025, 0.010), (0.002, 0.010)], vi, padre=v, n=26, tapas=False); torno("agua", [(0.002, 0.0105), (rr(0.0105) - 0.003, 0.0105), (rr(h) - 0.003, h)], aq, padre=v, n=22)
    caja("mazo", (T.CW, T.CH, 0.028), (-0.36, -0.52, TAPA + 0.0145), mat("canto_mazo", (0.86, 0.84, 0.78), 0.6), 0.002, g).rotation_euler = (0, 0, 0.15); c = T.carta("dorso"); c.parent = g; c.location = (-0.36, -0.52, TAPA + 0.0295); c.rotation_euler = (math.pi, 0, 0.15); return g


def numero(n, xy, fondo=(14, 40, 92), tinta=(255, 255, 255)):
    """Cartelito parado sobre la mesa con su número."""
    x, y = xy[0], xy[1] + 0.575; o = cartel(0.26, 0.15, (x, y, TAPA + 0.082), [(f"MESA {n}", 0.5, 0.48, 0.62, tinta)], fondo, 0, 0.12, incl=math.radians(-12), ppm=900)
    caja("atril", (0.27, 0.010, 0.158), (x, y + 0.009, TAPA + 0.081), mat("atril", (0.02, 0.02, 0.025), 0.4), 0.003, rot=(math.radians(-12), 0, 0)); return o


def sillas_modelo(estilo):
    """Las sillas de siempre, con la madera o la tapicería de cada sede."""
    out = {}
    for k in ("claude", "gpt"):
        g = T.silla(k)
        if estilo:
            ma, pj = estilo
            for h in g.children: h.data.materials.clear(); h.data.materials.append(pj if h.name.startswith("asiento") else ma)
        out[k] = g
    return out


AUSENTE, AUSENTE_XY, MODELOS, SENTADOS, SOLO_LUZ = None, (0.0, 0.0), {}, [], False          # la mesa del partido, cuando la arma el motor (sede_motor.py)


CARTAS = {}          # las cartas de cada mesa
QUIETO = dict(yaw=0, pitch=0, roll=0, mira=(0, 2))


def sentar(mesas, estilo_mesa, estilo_silla=None, luz_mesa=(78, 26), color=(1.0, 0.93, 0.82), cartelito=None, alto=3.6, semilla=77, numeros=True):
    """Las mesas con sus dos jugadores. mesas = [(uno, dos, (x, y))]. Cada mesa queda fija en su lugar. None = asiento vacío, sin cartas."""
    import escena1v1 as E
    from animar import Actor
    global AUSENTE_XY
    rng = np.random.default_rng(semilla); Z = S0.fichas(); Z.FUENTE = LETRA          # 31/12 (Valentín): "toda la misma letra en todo", también el nombre en la cara
    for f_ in Z.FICHAS.values(): f_["tam"] = min(0.150, 0.74 / max(5, len(f_["nombre"])) * 1.55) if not f_.get("vt") else f_["tam"]; f_["vt"] = True
    global SENTADOS
    SENTADOS = [tuple(m[:2]) for m in mesas]; S0.GENTE.clear(); CARTAS.clear(); lento, Z.Personaje._cil = Z.Personaje._cil, S0.cil_rapido; T._mat.clear()
    ag = agua(); si = sillas_modelo(estilo_silla); modelos = [estilo_mesa, ag, *si.values()]
    MODELOS.update(mesa=estilo_mesa, agua=ag, sillas=si, numeros=numeros, cartelito=None)
    for i, (uno, dos, xy) in enumerate(mesas):
        if SOLO_LUZ and i != AUSENTE:          # capa de los jugadores: de las otras mesas queda solo la luz
            uno = None
        elif i != AUSENTE:
            g = vacio(f"mesa_{i}", (*xy, 0)); clonar(estilo_mesa, g); clonar(ag, g); [clonar(s, g) for s in si.values()]
            if numeros: numero(i + 1, xy, *(cartelito or ()))
        else: AUSENTE_XY = xy
        mazo = ["1e", "1b", "7e", "7o", "3e", "3b", "2o", "2c", "12e", "11b", "10o", "6c", "5e", "4b", "3o", "12c", "2e", "7c", "11o", "1c"]; rng.shuffle(mazo); tir = int(rng.integers(0, 4))
        for lado, k in (("claude", uno), ("gpt", dos)) if i != AUSENTE and uno else ():
            loc = (xy[0] + T.LADO[lado] * T.R, xy[1], 0); P = Z.Personaje("m_" + k, loc, T.YAW[lado]); A = Actor(k, 11 + 7 * i + (lado == "gpt"), 30.0); raiz = Matrix.Translation(loc) @ Matrix.Rotation(T.YAW[lado], 4, "Z"); n = max(1, 3 - (tir + (lado == "gpt")) // 2)
            A.mesa = i
            for j in range(n): o = T.carta(str(mazo.pop())); CARTAS.setdefault(i, []).append(o); q, r = E.pose_abanico(j, n); g_ = Euler((0, 0, math.radians(21) * T.LADO[lado])).to_quaternion(); q = E.AB + g_ @ (Vector(q) - E.AB); r = g_ @ r; o.rotation_mode = "QUATERNION"; o.location = raiz @ q; o.rotation_quaternion = raiz.to_quaternion() @ r
            for j in range(3 - n): o = T.carta(str(mazo.pop())); CARTAS.setdefault(i, []).append(o); q, y = T.lugar_jugada(lado, j); o.location = q + Vector((*xy, 0)); o.rotation_euler = (0, 0, y)
            r = np.random.default_rng(50 + 13 * i + (lado == "gpt")); t = r.uniform(0.2, 1.0); A.hab = []; u = 0
            while t < 27: A.mirar(t, ("rival", "cartas", "mesa", "rival")[(u + i + (lado == "gpt")) % 4]); A.gesto(t, ceja=r.uniform(0, 0.6), sonrisa=r.choice([-0.3, 0.15, 0.45, 0.8]), incl=r.uniform(1, 6)); t += r.uniform(1.3, 2.6); u += 1
            t = r.uniform(0.3, 3.0)
            while t < 27: d = r.uniform(0.7, 1.5); A.hab.append((t, d)); t += d + r.uniform(2.5, 5)
            S0.GENTE.append((P, A, T.LADO[lado], lado))
        x, y = xy; e1, e2 = luz_mesa; luz("l_mesa", "AREA", (x, y - 0.4, alto), e1, color, 1.0, a=(x, y, 0.9)).visible_glossy = False; o_ = luz("charco", "SPOT", (x, y, alto + 0.6), e1 * 2.2, (1.0, 0.82, 0.55), 0.12, a=(x, y, 0.0)); o_.data.spot_size = math.radians(48); o_.data.spot_blend = 0.55; o_.visible_glossy = False; luz("l_cara", "AREA", (x, y - 2.4, 2.6), e2, (1.0, 0.95, 0.90), 1.4, a=(x, y, 1.2)).visible_glossy = False
    for m in modelos: m.location.z -= 60; m.hide_render = True
    Z.Personaje._cil = lento; S0.posar_gente(0.5)
    sin_sol()


def sin_sol():
    """El sol del club entra por las ventanas y pega en la cancha, las mesas y los cuerpos, pero no en las caras: una franja de sol encima cambia el color del personaje y tapa el gesto."""
    sol = bpy.data.objects.get("sol")
    if not sol: return
    c = bpy.data.collections.get("sin_sol") or bpy.data.collections.new("sin_sol"); sol.light_linking.receiver_collection = c
    for r in [o for o in bpy.data.objects if o.type == "EMPTY" and o.name.startswith("cab_")]:
        for o in r.children_recursive:
            if o.type != "EMPTY" and o.name not in c.objects: c.objects.link(o)
    for x in c.collection_objects: x.light_linking.link_state = "EXCLUDE"


def posar(t, cam=None, quietas=()):
    """Un instante de todas las mesas. Con cam, cada uno abre la cara hacia la cámara, sin dejar de jugar. quietas = {mesa: lado del mazo (-1 o 1)}, las que están entre una mano y otra: manos apoyadas, sin cartas, callados."""
    from escena1v1 import REPOSO as R_
    for i, l_ in dict(quietas).items():
        for h in bpy.data.objects[f"mesa_{i}"].children_recursive:
            if h.name.split(".")[0] in ("mazo", "carta_dorso"): h.location.x = 0.36 * l_
    for i, L in CARTAS.items():
        for o in L:
            for h in (o, *o.children_recursive): h.hide_render = i in quietas
    for P, A, s, lado in S0.GENTE:
        d = A.pose(t % 26); d["abre"] = s * 40
        if A.mesa in quietas: d.update(izq=R_["izq_mesa"], der=R_["der"], boca=(0, 0.96, 0.15, 0), parp=0, ceja=0.1, ceja_izq=0, frunce=0, entrecierra=0, sorpresa=0, incl=2, giro=0, **QUIETO)
        if cam is not None:
            p = P.raiz.location; f = math.degrees(math.atan2(cam[1] - p.y, cam[0] - p.x) - (0 if s < 0 else math.pi)); f = (f + 180) % 360 - 180; d["abre"] = max(-74, min(74, f * 0.86)) if abs(f) < 150 else math.copysign(40, f)
            if A.mesa in quietas: g_ = T.CAMS["general"][0]; w_ = max(0.0, 1 - (Vector(cam) - Vector((p.x - s * T.R + g_[0], p.y + g_[1], g_[2]))).length / 1.6); w_ = w_ * w_ * (3 - 2 * w_); d["abre"] += (s * T.ABRE["general"] - d["abre"]) * w_          # al salir y al llegar, la cabeza igual que en la toma general de la mano
        for a, l in A.hab:
            if a <= t % 26 < a + l and A.mesa not in quietas: d["boca"] = (0.25 + 0.55 * abs(math.sin(t * 11)), 1, 0.1, 0)
        P.posar(d)
    for P, A in MIRONES: d = A.pose(t % 26); d["izq"] = (Vector((0.150, -0.235, 0.640)), "mesa", (0, 0, -0.1)); d["der"] = (Vector((-0.150, -0.235, 0.640)), "mesa", (0, 0, 0.1)); P.posar(d)


def telon(w, h, loc, m, giro=0.0, ondas=16, hondo=0.11, abre=0.0):
    """Tela con pliegues. abre = cuánto se junta abajo hacia un costado (telón recogido)."""
    nx, nz = ondas * 10, 14; vs = []
    for j in range(nz + 1):
        v = j / nz
        for i in range(nx + 1):
            u = i / nx; a = 2 * math.pi * ondas * u; q = 1 - abs(abre) * math.sin(math.pi * min(1, v * 1.15)) * 0.5; x = (u - 0.5) * w; x = x if not abre else (x - math.copysign(w / 2, abre)) * q + math.copysign(w / 2, abre); vs.append((x, hondo * (math.sin(a) + 0.25 * math.sin(2.3 * a + 1)), h * (1 - v)))
    o = malla("telon", vs, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)], m); o.location = loc; o.rotation_euler = (0, 0, giro); return o


def banderines(a, b, n, cae, mats, alto=0.26, ancho=0.20):
    """Hilera de banderines entre dos puntos."""
    a, b = Vector(a), Vector(b); f = lambda u: a.lerp(b, u) + Vector((0, 0, -cae * 4 * u * (1 - u))); curva("hilo", [f(u) for u in np.linspace(0, 1, 13)], [0.006] * 13, mats[0], None, 1); d = (b - a).normalized() * ancho / 2
    for k, m in enumerate(mats):
        vs, fs = [], []
        for i in range(k, n, len(mats)): p = f((i + 0.5) / n); i0 = len(vs); vs += [p - d, p + d, p + Vector((0, 0.03 * math.sin(i * 2.1), -alto))]; fs.append((i0, i0 + 1, i0 + 2))
        malla("banderin", vs, fs, m, False)


NOCHE, DOR = (10, 20, 48), (255, 214, 90)
GRUPO = dict(A=(255, 192, 46), B=(77, 184, 255), C=(255, 122, 107), D=(122, 207, 122))


def oficiales(puestos):
    """Fiscales y mesa de control: uniforme azul noche, gorra con vivo dorado. puestos = [(x, y, z, giro, sentado)]."""
    az = mat("uniforme", (0.012, 0.028, 0.105), 0.6); ca = mat("cara_of", (0.56, 0.50, 0.44), 0.6); go = mat("vivo", (0.95, 0.60, 0.12), 0.35, metal=0.5); bl = mat("ojo_of", (0.75,) * 3, 0.5); ne = mat("pup_of", (0.01,) * 3, 0.5); mo = {}
    for sen in {p[4] for p in puestos}:
        h = 0.0 if sen else 0.62; g = vacio("of_modelo", (0, 0, -60)); torno("cuerpo", [(0.03, 0), (0.17, 0), (0.19, 0.30 + h), (0.15, 0.43 + h), (0.04, 0.48 + h)], az, padre=g, n=20); q = vacio("cab", (0, 0, 0.75 + h), g); q.rotation_euler = (math.pi / 2, 0, 0)
        torno("disco", [(0.225, -0.03), (0.24, 0), (0.225, 0.03)], ca, padre=q, n=32); torno("gorra", [(0.20, 0.0), (0.21, 0.06), (0.15, 0.13), (0.02, 0.15)], az, padre=g, n=24).location = (0, 0, 0.88 + h); torno("vivo", [(0.205, 0.0), (0.213, 0.03)], go, padre=g, n=24, tapas=False).location = (0, 0, 0.885 + h); caja("visera", (0.24, 0.16, 0.014), (0, -0.20, 0.885 + h), az, 0.006, g)
        for s in (-1, 1): esfera("o", 0.036, (s * 0.075, 0.04, 0.032), bl, (1, 1.2, 0.35), q, 16, 10); esfera("p", 0.017, (s * 0.075, 0.037, 0.043), ne, (1, 1, 0.4), q, 12, 8); tubo((s * 0.17, -0.02, 0.36 + h), (s * 0.10, -0.17, 0.20 + h), 0.034, az, padre=g)
        caja("boca", (0.07, 0.008, 0.003), (0, -0.085, 0.034), ne, 0.001, q); mo[sen] = g
    for x, y, z, r, sen in puestos: c = clonar(mo[sen]); c.location = (x, y, z); c.rotation_euler = (0, 0, r)


def control(x, y, z=0.0, giro=0.0, hora="17:32", alto=True, zc=2.42):
    """Mesa de control: tres oficiales, tanteador y reloj."""
    g = vacio("control", (x, y, z)); g.rotation_euler = (0, 0, giro); az = mat("mantel_az", (0.010, 0.024, 0.090), 0.85, tela=0.4); go = mat("fil_c", (0.95, 0.60, 0.12), 0.4, metal=0.5); caja("mc", (3.0, 0.70, 0.76), (0, 0, 0.38), az, 0.01, g); caja("mf", (3.02, 0.72, 0.025), (0, 0, 0.765), go, 0.004, g)
    o = cartel(2.7, 0.44, (0, -0.356, 0.42), [], NOCHE, emb=[(q, 0.5, 0.40, DOR) for q in (0.12, 0.31, 0.5, 0.69, 0.88)]); o.parent = g
    if alto:
        for q in (-1.3, 1.3): tubo((q, 0.98, 0), (q, 0.98, zc + 0.2), 0.022, go, None, 8, g)
        caja("tabla_c", (2.85, 0.05, 0.50), (0, 0.98, zc), az, 0.01, g); o = cartel(2.75, 0.44, (0, 0.95, zc), [("MESA DE CONTROL", 0.5, 0.46, 0.92, (255, 255, 255))], NOCHE, emis=0.45, borde=DOR); o.parent = g
    ne = mat("carcasa", (0.02, 0.02, 0.025), 0.4); caja("tant", (0.62, 0.10, 0.26), (1.05, 0.02, 0.91), ne, 0.01, g); o = cartel(0.56, 0.20, (1.05, -0.034, 0.91), [(hora, 0.5, 0.45, 1.05, (255, 90, 60))], (12, 6, 6), emis=1.2); o.parent = g
    for i in (-1, 0): caja("papeles", (0.21, 0.29, 0.012), (i * 0.95, -0.06, 0.785), mat("papel_c", (0.80, 0.80, 0.76), 0.8), 0.001, g)
    c, s = math.cos(giro), math.sin(giro); oficiales([(x + c * u - s * 0.60, y + s * u + c * 0.60, z + 0.42, giro, True) for u in (-1.0, 0.0, 1.0)]); return g


def tv(x, y, z, giro, op=True):
    """Cámara de la transmisión en su trípode, con operador."""
    g = vacio("tv", (x, y, z)); g.rotation_euler = (0, 0, giro); ne = mat("tv_n", (0.022, 0.024, 0.030), 0.38, metal=0.3); az = mat("tv_a", (0.02, 0.05, 0.16), 0.4); vi = mat("tv_v", (0.02, 0.03, 0.06), 0.05, capa=1.0); ro = mat("tally", (0, 0, 0), emis=((1.0, 0.05, 0.03), 9.0))
    for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6): tubo((0, 0, 1.18), (0.42 * math.cos(a), 0.42 * math.sin(a), 0.02), 0.020, ne, 0.014, 8, g)
    caja("cab_tv", (0.13, 0.13, 0.09), (0, 0, 1.22), ne, 0.02, g); caja("cuerpo_tv", (0.20, 0.46, 0.24), (0, 0.02, 1.40), ne, 0.03, g); caja("lado_tv", (0.206, 0.30, 0.10), (0, 0.06, 1.42), az, 0.01, g); o = torno("optica", [(0.075, 0), (0.075, 0.18), (0.098, 0.20), (0.098, 0.34)], ne, padre=g, n=28); o.location = (0, -0.20, 1.40); o.rotation_euler = (math.pi / 2, 0, 0); o = torno("vid_tv", [(0.004, 0.345), (0.090, 0.342)], vi, padre=g, n=28, tapas=False); o.location = (0, -0.20, 1.40); o.rotation_euler = (math.pi / 2, 0, 0); caja("visor", (0.13, 0.09, 0.09), (0.02, 0.24, 1.53), ne, 0.01, g); esfera("tally", 0.016, (0, -0.16, 1.545), ro, padre=g, nu=10, nv=8); tubo((0.06, 0.20, 1.30), (0.16, 0.50, 1.18), 0.012, ne, None, 6, g)
    c, s = math.cos(giro), math.sin(giro); return [(x - s * 0.62 + c * 0.10, y + c * 0.62 + s * 0.10, z, giro, False)] if op else []


def cordon(tramos, z=0.0, paso=1.7, color=(0.010, 0.030, 0.13)):
    """Postes dorados con cordón azul entre dos puntos. tramos = [((x, y), (x, y))]."""
    bo = mat("poste_or", (0.90, 0.56, 0.12), 0.28, metal=1.0); co = mat("cordon_az", color, 0.7, tela=0.4); mo = torno("poste", [(0.13, 0), (0.13, 0.02), (0.022, 0.04), (0.022, 0.90), (0.045, 0.92), (0.045, 0.97), (0.01, 0.99)], bo, n=16); mo.location.z = -60
    for a, b in tramos:
        a, b = Vector((*a, z)), Vector((*b, z)); n = max(1, round((b - a).length / paso))
        for i in range(n + 1): c = clonar(mo); c.location = a.lerp(b, i / n)
        for i in range(n): p, q = a.lerp(b, i / n), a.lerp(b, (i + 1) / n); us = np.linspace(0, 1, 9); curva("cordon", [p.lerp(q, u) + Vector((0, 0, 0.86 - 0.62 * u * (1 - u))) for u in us], [0.020] * 9, co, None, 2)


def alfombra(x0, x1, y0, y1, z=0.0):
    """Alfombra oficial: azul noche con filete dorado."""
    fi = mat("fil_alf", (0.80, 0.50, 0.12), 0.7); az = mat("alf", (0.008, 0.026, 0.105), 0.95, bump=(170, 0.8), tela=0.35); cuad("alf_f", [(x0, y0, z + 0.008), (x1, y0, z + 0.008), (x1, y1, z + 0.008), (x0, y1, z + 0.008)], fi); m = 0.055; cuad("alf", [(x0 + m, y0 + m, z + 0.013), (x1 - m, y0 + m, z + 0.013), (x1 - m, y1 - m, z + 0.013), (x0 + m, y1 - m, z + 0.013)], az)


def bandera_grupo(g, loc, w=0.9, h=2.1, giro=0.0, emis=0.12):
    return cartel(w, h, loc, [("GRUPO", 0.5, 0.36, 0.20, NOCHE), (g, 0.5, 0.66, 0.60, NOCHE)], GRUPO[g], giro, emis, borde=NOCHE, emb=[(0.5, 0.17, 0.095, NOCHE)])


def cuad(n, v, m): return malla(n, v, [(0, 1, 2, 3)], m, False)


def ondulado(nombre, c, escala, rug=0.45, metal=0.6, fuerza=0.9, eje="X"):
    """Chapa acanalada."""
    m = mat(nombre, c, rug, metal); nt = m.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); w = nt.nodes.new("ShaderNodeTexWave"); w.bands_direction = eje; ent(w, "Scale").default_value = escala; bu = nt.nodes.new("ShaderNodeBump"); ent(bu, "Strength").default_value = fuerza; ent(bu, "Distance").default_value = 0.03
    nt.links.new(tc.outputs["Object"], ent(w, "Vector")); nt.links.new(w.outputs[0], ent(bu, "Height")); nt.links.new(bu.outputs[0], ent(nt.nodes["Principled BSDF"], "Normal")); return m


GR = json.load(open(f"{AQUI}/mundial.json")); IAS = S0.IAS
import quien_juega as QJ          # los que se sientan salen de los resultados, nunca escritos a mano
def fecha(n): return QJ.cruces({v: k for k, v in QJ.FECHA.items()}[n])


def persiana(x, y, z, w, h, baja):
    """Persiana de enrollar, de tablitas de madera, con su taparrollo. baja = cuánto cae (0 abierta, 1 cerrada)."""
    ma = mat("persiana", (0.30, 0.165, 0.070), 0.55, capa=0.15); s = 1 if x > 0 else -1; n = 26; p = h / n; V, F = [], []
    for i in range(n):
        for a, b_ in ((-1, 0.0), (1, 0.0), (1, -p * 0.92), (-1, -p * 0.92)): V.append((-s * (0.012 if b_ == 0 else 0.0), a * w / 2, -i * p + b_))
        F.append((4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3))
    o = malla("persiana", V, F, ma, False); o.location = (x, y, z); o.modifiers.new("g", "SOLIDIFY").thickness = 0.010; o.scale = (1, 1, max(0.02, baja)); caja("taparrollo", (0.17, w + 0.10, 0.20), (x, y, z + 0.08), ma, 0.02)
    caja("liston", (0.035, w, 0.045), (x, y, z - h * baja), ma, 0.006, None).name = "liston_p"; tubo((x - s * 0.02, y + w / 2 + 0.10, z), (x - s * 0.02, y + w / 2 + 0.10, z - 1.9), 0.008, mat("cinta_p", (0.55, 0.50, 0.40), 0.8), None, 6); return o


# ================================================================ 1. FECHA 2: EL CLUB DEL BARRIO
def club():
    rng = np.random.default_rng(5); X, Y0, Y1, H, HP = 9.6, -8.5, 11.0, 5.2, 7.2
    S0.mundo((0.62, 0.72, 0.90), 0.42)
    ver = mat("pared_verde", (0.045, 0.190, 0.130), 0.45, capa=0.25, bump=(9, 0.25)); cre = mat("pared_crema", (0.50, 0.42, 0.28), 0.8, bump=(9, 0.35)); fil = mat("filete", (0.55, 0.36, 0.08), 0.5); mad = madera("tablon_club", (0.16, 0.085, 0.036), (0.28, 0.160, 0.070), (0.42, 0.26, 0.125), (0.5, 6, 6), 0.45, 0.25, 9)
    # parquet: listones de distinto tono y las líneas de la cancha
    pi = mat("parquet_club", (0.3, 0.17, 0.08), 0.22, capa=0.35); nt = pi.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; tc = N("ShaderNodeTexCoord"); br = N("ShaderNodeTexBrick"); mp = N("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.pi / 2); L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], ent(br, "Vector"))
    for k, v in dict(Scale=1.0).items(): ent(br, k).default_value = v
    ent(br, "Color1").default_value = (0.36, 0.205, 0.095, 1); ent(br, "Color2").default_value = (0.235, 0.125, 0.052, 1); ent(br, "Mortar").default_value = (0.09, 0.045, 0.02, 1); ent(br, "Mortar Size").default_value = 0.0025; ent(br, "Brick Width").default_value = 0.95; ent(br, "Row Height").default_value = 0.085
    no = N("ShaderNodeTexNoise"); ent(no, "Scale").default_value = 3.0; ent(no, "Detail").default_value = 8; m2 = N("ShaderNodeMapping"); m2.inputs["Scale"].default_value = (9, 0.8, 1); L(tc.outputs["Object"], m2.inputs[0]); L(m2.outputs[0], ent(no, "Vector")); r = rampa(nt, [(0.3, (0.72, 0.72, 0.72)), (0.7, (1.12, 1.10, 1.06))]); L(no.outputs[0], r.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; ent(mx, "Factor_Float").default_value = 1.0; L(br.outputs["Color"], ent(mx, "A_Color")); L(r.outputs[0], ent(mx, "B_Color")); L([s for s in mx.outputs if s.identifier == "Result_Color"][0], ent(b, "Base Color"))
    cuad("piso", [(-X, Y0, 0), (X, Y0, 0), (X, Y1, 0), (-X, Y1, 0)], pi); li = mat("linea", (0.78, 0.76, 0.70), 0.4)
    def tira(p, q, a=0.05): p, q = Vector((*p, 0.004)), Vector((*q, 0.004)); d = (q - p).normalized().cross(Vector((0, 0, 1))) * a / 2; cuad("linea", [p - d, q - d, q + d, p + d], li)
    def aro(c, R, a0=0, a1=2 * math.pi, a=0.05, n=60): t = np.linspace(a0, a1, n); malla("linea", [(c[0] + (R + s * a / 2) * math.cos(u), c[1] + (R + s * a / 2) * math.sin(u), 0.004) for s in (-1, 1) for u in t], [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)], li, False)
    for p, q in (((-6.7, -7.5), (6.7, -7.5)), ((-6.7, 8.7), (6.7, 8.7)), ((-6.7, -7.5), (-6.7, 8.7)), ((6.7, -7.5), (6.7, 8.7)), ((-6.7, 2.2), (6.7, 2.2)), ((-1.8, 8.7), (-1.8, 6.1)), ((1.8, 8.7), (1.8, 6.1)), ((-1.8, 6.1), (1.8, 6.1))): tira(p, q)
    aro((0, 2.2), 1.8); aro((0, 6.1), 1.8, math.pi, 2 * math.pi)
    # paredes: zócalo verde, filete y crema arriba; ventanales altos a los costados
    ys = [Y0 + 0.9 + 2.6 * i for i in range(8)]; vi = mat("vidrio_claro", (0.0, 0.0, 0.0), 0.9, emis=((1, 1, 1), 1.05)); nt = vi.node_tree; tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); nz = nt.nodes.new("ShaderNodeTexNoise"); ent(nz, "Scale").default_value = 1.6; ent(nz, "Detail").default_value = 3; nt.links.new(tc.outputs["Object"], ent(nz, "Vector")); nt.links.new(tc.outputs["Object"], sp.inputs[0]); mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY_ADD"; mm.inputs[1].default_value = 0.42; nt.links.new(sp.outputs[2], mm.inputs[0]); nt.links.new(nz.outputs[0], mm.inputs[2]); cz = rampa(nt, [(0.0, (0.05, 0.12, 0.03)), (0.62, (0.20, 0.32, 0.08)), (0.72, (0.95, 0.80, 0.52)), (1.0, (0.50, 0.70, 0.95))]); dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "MULTIPLY"; dv.inputs[1].default_value = 0.44; nt.links.new(mm.outputs[0], dv.inputs[0]); nt.links.new(dv.outputs[0], cz.inputs[0]); nt.links.new(cz.outputs[0], ent(nt.nodes["Principled BSDF"], "Emission Color")); fe = mat("marco_vent", (0.10, 0.12, 0.12), 0.5, metal=0.4)
    for s in (-1, 1):
        cuad("zocalo", [(s * X, Y0, 0), (s * X, Y1, 0), (s * X, Y1, 2.1), (s * X, Y0, 2.1)], ver); caja("filete", (0.05, Y1 - Y0, 0.09), (s * (X - 0.02), (Y0 + Y1) / 2, 2.12), fil, 0.01); cuad("pared", [(s * X, Y0, 2.1), (s * X, Y1, 2.1), (s * X, Y1, 3.0), (s * X, Y0, 3.0)], cre); cuad("pared", [(s * X, Y0, 4.7), (s * X, Y1, 4.7), (s * X, Y1, H), (s * X, Y0, H)], cre)
        for i, y in enumerate(ys):
            y1 = ys[i + 1] if i < 7 else Y1; w = 1.75; cuad("pared", [(s * X, y + w, 3.0), (s * X, y1, 3.0), (s * X, y1, 4.7), (s * X, y + w, 4.7)], cre)
            if i == 0: cuad("pared", [(s * X, Y0, 3.0), (s * X, y, 3.0), (s * X, y, 4.7), (s * X, Y0, 4.7)], cre)
            for q in (0, w / 3, 2 * w / 3, w): caja("m", (0.06, 0.045, 1.7), (s * X, y + q, 3.85), fe, 0.004)
            for z in (3.0, 3.85, 4.7): caja("m", (0.06, w, 0.045), (s * X, y + w / 2, z), fe, 0.004)
            persiana(s * (X - 0.045), y + w / 2, 4.74, w + 0.14, 1.78, 0.30 if s < 0 else 0.42)
            v = cuad("vidrio", [(s * (X + 0.35), y - 0.6, 2.6), (s * (X + 0.35), y + w + 0.6, 2.6), (s * (X + 0.35), y + w + 0.6, 5.1), (s * (X + 0.35), y - 0.6, 5.1)], vi); v.visible_shadow = False
    cuad("fondo_z", [(-X, Y1, 0), (X, Y1, 0), (X, Y1, 2.1), (-X, Y1, 2.1)], ver); malla("fondo", [(-X, Y1, 2.1), (X, Y1, 2.1), (X, Y1, H), (0, Y1, HP), (-X, Y1, H)], [(0, 1, 2, 3, 4)], cre, False); caja("filete", (2 * X, 0.05, 0.09), (0, Y1 - 0.02, 2.12), fil, 0.01); malla("atras", [(-X, Y0, 0), (X, Y0, 0), (X, Y0, H), (0, Y0, HP), (-X, Y0, H)], [(0, 1, 2, 3, 4)], cre, False)
    ch = ondulado("chapa_techo", (0.34, 0.36, 0.36), 2.2, eje="Y"); hi = mat("cabreada", (0.05, 0.16, 0.12), 0.45, metal=0.5)
    for s in (-1, 1): cuad("techo", [(s * X, Y0, H), (0, Y0, HP), (0, Y1, HP), (s * X, Y1, H)], ch)
    for y in np.arange(Y0 + 1.6, Y1 - 0.5, 3.0):
        tubo((-X, y, H - 0.1), (X, y, H - 0.1), 0.045, hi, None, 8)
        for s in (-1, 1):
            tubo((s * X, y, H - 0.06), (0, y, HP - 0.10), 0.045, hi, None, 8)
            for i in range(1, 5): x = s * X * i / 5; z = HP - 0.1 - (HP - H - 0.04) * i / 5; tubo((x, y, H - 0.1), (x, y, z), 0.020, hi, None, 6); tubo((x, y, H - 0.1), (s * X * (i - 1) / 5, y, HP - 0.1 - (HP - H - 0.04) * (i - 1) / 5), 0.016, hi, None, 6)
        tubo((0, y, H - 0.1), (0, y, HP - 0.1), 0.02, hi, None, 6)
    # escenario con telón, la copa y el nombre del torneo
    EW, EH = 7.6, 3.9; bor = mat("telon_bordo", (0.22, 0.010, 0.024), 0.75, tela=0.6); caja("escenario", (EW + 0.7, 2.2, 0.75), (0, Y1 - 1.1, 0.375), mad, 0.01); telon(EW, EH - 0.75, (0, Y1 - 0.35, 0.75), bor, 0, 20)
    for s in (-1, 1): telon(1.25, EH - 0.70, (s * (EW / 2 - 0.45), Y1 - 1.75, 0.75), bor, 0, 5, 0.09, abre=s * 0.55); caja("columna", (0.30, 0.34, EH + 0.55), (s * (EW / 2 + 0.24), Y1 - 1.95, (EH + 0.55) / 2), cre, 0.02)
    telon(EW, 0.55, (0, Y1 - 1.80, EH - 0.52), bor, 0, 24, 0.05); caja("dintel", (EW + 0.80, 0.34, 0.95), (0, Y1 - 1.95, EH + 0.45), cre, 0.02)
    cartel(EW + 0.2, 0.90, (0, Y1 - 2.135, EH + 0.45), [("MUNDIAL DE TRUCO", 0.5, 0.46, 1.02, DOR)], NOCHE, emis=0.45, borde=DOR, emb=[(0.075, 0.5, 0.36, DOR), (0.925, 0.5, 0.36, DOR)]); antes = set(bpy.data.objects); S0.copa(0, Y1 - 1.35)
    for o in set(bpy.data.objects) - antes:
        if o.parent is None: o.location.z = 0.75
    cartel(1.15, 1.75, (-2.35, Y1 - 0.75, 1.95), [("FECHA", 0.5, 0.36, 0.25, (255, 255, 255)), ("2", 0.5, 0.68, 0.64, DOR)], NOCHE, emis=0.25, borde=DOR, emb=[(0.5, 0.16, 0.10, DOR)]); cartel(1.15, 1.75, (2.35, Y1 - 0.75, 1.95), [], NOCHE, emis=0.25, borde=DOR, emb=[(0.5, 0.5, 0.27, DOR)])
    cartel(EW + 0.6, 0.66, (0, Y1 - 2.212, 0.375), [], NOCHE, emis=0.08, borde=DOR, emb=[(q, 0.5, 0.36, DOR) for q in (0.08, 0.22, 0.36, 0.5, 0.64, 0.78, 0.92)])
    luz("candileja", "AREA", (0, Y1 - 2.6, 3.4), 60, (1.0, 0.86, 0.62), 1.6, a=(0, Y1 - 0.8, 1.7))
    # el nombre del club y la pizarra con los partidos
    cartel(3.15, 0.92, (-7.35, Y1 - 0.03, 3.72), [("CLUB", 0.5, 0.25, 0.46, DOR), ("EL SIETE BRAVO", 0.5, 0.68, 0.62, (255, 255, 255))], (14, 66, 46), emis=0.25, borde=DOR); L_ = [("PARTIDOS DE HOY", 0.5, 0.09, 0.125, (255, 236, 150))]
    for i, (a, b_) in enumerate(fecha(2)): L_.append((f"{i + 1}  {IAS[a]['nombre']} - {IAS[b_]['nombre']}", 0.06, 0.215 + i * 0.098, 0.105, (235, 240, 236), "lm"))
    caja("marco_piz", (2.95, 0.05, 2.35), (7.05, Y1 - 0.05, 3.90), mad, 0.01); cartel(2.80, 2.20, (7.05, Y1 - 0.09, 3.90), L_, (22, 46, 38), emis=0.10)
    # buffet en el rincón: mostrador, estantes y sifones
    caja("mostrador", (3.0, 0.65, 1.05), (-6.95, Y1 - 1.35, 0.525), mad, 0.01); caja("tapa_m", (3.15, 0.80, 0.05), (-6.95, Y1 - 1.35, 1.07), cre, 0.01); cartel(1.9, 0.5, (-6.95, Y1 - 1.69, 0.60), [], (16, 58, 40), borde=DOR, emb=[(0.5, 0.5, 0.36, DOR)]); cartel(1.5, 0.40, (-7.35, Y1 - 0.30, 2.80), [("BUFFET", 0.5, 0.46, 1.0, (255, 255, 255))], (150, 34, 30), emis=0.35, borde=(255, 255, 255)); bo = [mat("bot", c, 0.1, trans=0.5) for c in ((0.10, 0.30, 0.55), (0.55, 0.62, 0.65), (0.12, 0.36, 0.20))]
    for z in (1.55, 2.0): caja("estante", (2.8, 0.26, 0.035), (-6.95, Y1 - 0.16, z), mad, 0.004)
    tr_ = mat("trofeo_c", (0.85, 0.55, 0.16), 0.28, metal=0.9); tm = torno("trofeito", [(0.055, 0), (0.055, 0.05), (0.018, 0.07), (0.015, 0.13), (0.05, 0.17), (0.068, 0.25), (0.06, 0.25), (0.01, 0.17)], tr_, n=16); tm.location = (0, 0, -60)
    for i in range(14): q = clonar(tm); q.location = (-8.15 + 0.40 * (i % 7), Y1 - 0.16, 1.57 + 0.45 * (i // 7)); q.scale = (0.9 + 0.35 * ((i * 5) % 3) / 2,) * 3
    for i in range(3): torno("bandeja", [(0.17, 0), (0.18, 0.02)], bo[1], n=20).location = (-7.8 + 0.75 * i, Y1 - 1.35, 1.10); torno("comida", [(0.13, 0.02), (0.10, 0.09), (0.02, 0.11)], fil, n=16).location = (-7.8 + 0.75 * i, Y1 - 1.35, 1.10)
    # aro de básquet en la pared del costado, banderines y lámparas de campana
    caja("tablero", (0.05, 1.5, 1.0), (X - 0.95, -3.4, 3.35), mat("tablero", (0.80, 0.80, 0.78), 0.4), 0.01); caja("t2", (0.055, 0.50, 0.38), (X - 0.955, -3.4, 3.22), mat("t2", (0.55, 0.05, 0.03), 0.5), 0.004); ar = curva("aro", [(X - 1.22 + 0.225 * math.cos(a), -3.4 + 0.225 * math.sin(a), 3.05) for a in np.linspace(0, 6.283, 25)], [0.012] * 25, mat("aro_b", (0.85, 0.16, 0.02), 0.4), None, 2)
    bm = [mat("cel", CEL, 0.8), mat("bla", BLA, 0.8)]
    for i, y in enumerate((-5.2, -2.4, 0.4, 3.2)): banderines((-X, y, 5.12), (X, y + 0.3, 5.12), 52, 0.34, bm, 0.24, 0.19)
    es = mat("campana", (0.02, 0.16, 0.10), 0.25, capa=0.6, metal=0.2); la = mat("lampara", (1, 1, 1), emis=((1.0, 0.86, 0.62), 14.0))
    for x, y in OCHO: tubo((x, y + 0.2, 4.66), (x, y + 0.2, 5.6), 0.010, fe, None, 6); torno("campana", [(0.05, 0.30), (0.09, 0.24), (0.30, 0.04), (0.33, 0.0), (0.30, 0.02), (0.05, 0.22)], es, n=32, tapas=False).location = (x, y + 0.2, 4.40); torno("foco", [(0.004, 0), (0.075, 0.01), (0.06, 0.10)], la, n=20).location = (x, y + 0.2, 4.44)
    # tablones a los dos costados
    pts = []
    for f in range(3):
        z = 0.42 * (f + 1)
        for s in (-1, 1):
            x = s * (7.55 + 0.68 * f); caja("tablon", (0.36, 11.4, 0.055), (x, 2.4, z), mad, 0.006); caja("contra", (0.03, 11.4, 0.20), (x + s * 0.26, 2.4, z - 0.16), mad, 0.006)
            for y in np.arange(-2.9, 8.0, 0.66): pts.append((x, y, z + 0.02))
            for y in np.arange(-3.0, 8.2, 2.25): caja("caballete", (0.08, 0.08, z), (x, y, z / 2), hi, 0.006)
    publico(pts, lambda p: (p[0] * 0.2, p[1] + (2.2 - p[1]) * 0.35), rng, brillo=0.72)
    pts = [(-8.0 + 0.62 * i, Y1 - 2.35 - 0.1 * (i % 2), 0) for i in range(4)]; publico(pts, (-6.9, Y1), rng, parado=True, brillo=0.8, lleno=1.0, nombre="cola")
    # la pared de atrás: puerta doble, cartel de entrada y los campeones del club
    cuad("zocalo_a", [(-X, Y0 + 0.01, 0), (X, Y0 + 0.01, 0), (X, Y0 + 0.01, 2.1), (-X, Y0 + 0.01, 2.1)], ver); caja("filete", (2 * X, 0.05, 0.09), (0, Y0 + 0.03, 2.12), fil, 0.01)
    for q in (-0.72, 0.72): caja("puerta", (1.38, 0.07, 2.6), (q, Y0 + 0.05, 1.3), mad, 0.02); caja("vid_p", (0.7, 0.08, 0.9), (q, Y0 + 0.06, 1.75), vi, 0.01)
    cartel(6.6, 0.95, (0, Y0 + 0.05, 3.55), [("DEL CLUB AL MUNDIAL", 0.5, 0.46, 0.95, DOR)], NOCHE, math.pi, 0.25, borde=DOR); [cartel(1.5, 2.0, (q, Y0 + 0.05, 3.45), [("CAMPEÓN", 0.5, 0.40, 0.15, NOCHE), (n_, 0.5, 0.68, 0.34, NOCHE)], (236, 226, 196), math.pi, 0.1, borde=NOCHE, emb=[(0.5, 0.18, 0.11, NOCHE)]) for q, n_ in ((-5.4, "1978"), (5.4, "1994"))]
    # lo oficial: alfombra, cordones, banderas de grupo, fiscales y mesa de control
    alfombra(-0.50, 0.50, -7.6, Y1 - 2.35); cordon([((s * 6.95, -3.2), (s * 6.95, 8.1)) for s in (-1, 1)])
    for g, x in (("A", -5.22), ("D", 5.22)): bandera_grupo(g, (x, Y1 - 0.12, 3.35), 0.80, 1.9)
    for g, x, y in (("B", -7.55, 3.4), ("C", 7.55, 3.4)): tubo((x - 0.5, y + 0.02, 5.02), (x + 0.5, y + 0.02, 5.02), 0.015, fe, None, 6); bandera_grupo(g, (x, y, 3.95)); tubo((x, y + 0.02, 5.02), (x, y + 0.02, 5.7), 0.008, fe, None, 5)
    control(7.0, Y1 - 1.75, alto=False); cartel(2.9, 0.44, (7.05, Y1 - 0.30, 2.42), [("MESA DE CONTROL", 0.5, 0.46, 0.92, (255, 255, 255))], NOCHE, emis=0.35, borde=DOR)
    # el emblema en el piso de la entrada y dos cámaras de la transmisión
    fi = mat("fil_red", (0.80, 0.50, 0.12), 0.7); torno("redondel", [(1.36, 0.0145), (0.01, 0.0145)], fi, n=96, tapas=False).location = (0, 2.2, 0); torno("redondel", [(1.31, 0.017), (0.01, 0.017)], mat("red_az", (0.008, 0.026, 0.105), 0.9, tela=0.3), n=96, tapas=False).location = (0, 2.2, 0); o = cartel(1.8, 1.8, (0, 2.2, 0.0195), [], (22, 40, 82), rug=0.9, emb=[(0.5, 0.5, 0.485, DOR)]); o.rotation_euler = (-math.pi / 2, 0, 0)
    ops = tv(-4.85, 9.75, 0, math.radians(24)) + tv(4.85, 9.75, 0, math.radians(-24)); oficiales(ops + [(-6.45, 2.3, 0, 1.1, False), (6.45, 2.3, 0, -1.1, False)])
    # luz: sol de tarde que entra por los ventanales de la izquierda, y las campanas
    luz("sol", "SUN", (0, 0, 5), 11.0, (1.0, 0.68, 0.36), math.radians(0.8), a=(9.4, 2.6, 0.6)); luz("cielo_t", "AREA", (0, 1.5, 4.9), 110, (0.95, 0.95, 1.0), 9.0, a=(0, 1.5, 0)); luz("frente", "AREA", (0, -7.2, 3.8), 70, (1.0, 0.93, 0.85), 5.0, a=(0, 2.0, 1.0)); luz("fondo", "AREA", (0, 6.6, 4.6), 130, (1.0, 0.92, 0.82), 5.0, a=(0, Y1, 2.4))
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(2), OCHO)], pano((0.018, 0.150, 0.070), madera("marco_club", (0.10, 0.048, 0.02), (0.20, 0.10, 0.044), (0.31, 0.17, 0.08), (5, 5, 1), 0.4, 0.3, 9)), None, (88, 30), color=(1.0, 0.90, 0.74), alto=3.4)


# ================================================================ 2. FECHA 3: LA PLAZA DEL PUEBLO
RONDA = [(0 + 5.0 * math.cos(math.radians(a)), 3.4 + 4.0 * math.sin(math.radians(a))) for a in (-112.5, -67.5, -22.5, 22.5, 67.5, 112.5, 157.5, 202.5)]


def lamparitas(tramos, rng, r=0.034, color=(1.0, 0.56, 0.20), fuerza=22.0, paso=0.42):
    """Guirnaldas de lamparitas: cables y focos copiados. tramos = [(a, b, cuánto cae)]."""
    ne = mat("cable", (0.01, 0.01, 0.012), 0.6); fo = mat("foquito", (0, 0, 0), emis=(color, fuerza)); mo = esfera("foquito", 1.0, (0, 0, -80), fo, (1, 1, 1.25), nu=10, nv=8); pts = []
    for a, b, cae in tramos:
        a, b = Vector(a), Vector(b); f = lambda u: a.lerp(b, u) + Vector((0, 0, -cae * 4 * u * (1 - u))); us = np.linspace(0, 1, 11); curva("cable", [f(u) for u in us], [0.007] * 11, ne, None, 1); n = max(2, int((b - a).length / paso)); pts += [f((i + 0.5) / n) - Vector((0, 0, 0.05)) for i in range(n)]
    n = len(pts); mo.location = (0, 0, 0); return copias("lamparitas", [tuple(p) for p in pts], np.zeros((n, 3)), np.full(n, r), [mo])


def puesto(x, y, giro, nombre, c, rng):
    """Puesto de feria: mostrador, toldo rayado y cartel."""
    g = vacio("puesto", (x, y, 0)); g.rotation_euler = (0, 0, giro); md = madera("m_puesto", (0.15, 0.085, 0.04), (0.27, 0.16, 0.08), (0.40, 0.26, 0.14), (1, 5, 5), 0.6, 0, 9); hi = mat("h_puesto", (0.03, 0.03, 0.035), 0.5, metal=0.6); caja("mostrador", (3.0, 0.7, 1.05), (0, 0, 0.525), md, 0.01, g)
    for a in (-1.55, 1.55):
        for b, h in ((-0.75, 2.45), (1.25, 3.05)): tubo((a, b, 0), (a, b, h), 0.032, hi, None, 8, g)
    to = [mat("toldo", c, 0.85, tela=0.3), mat("toldo_b", (0.82, 0.82, 0.80), 0.85, tela=0.3)]; n = 11
    for i in range(n):
        x0, x1 = -1.7 + 3.4 * i / n, -1.7 + 3.4 * (i + 1) / n; malla("toldo", [(x0, 1.3, 3.08), (x1, 1.3, 3.08), (x1, -0.95, 2.44), (x0, -0.95, 2.44), (x1, -0.95, 2.20), (x0, -0.95, 2.20)], [(0, 1, 2, 3), (3, 2, 4, 5)], to[i % 2], False, g)
    o = cartel(2.9, 0.56, (0, -0.98, 2.78), [(nombre, 0.5, 0.46, 0.95, (255, 255, 255))], NOCHE, emis=0.9, borde=DOR); o.parent = g; malla("fondo_p", [(-1.55, 1.25, 0), (1.55, 1.25, 0), (1.55, 1.25, 3.0), (-1.55, 1.25, 3.0)], [(0, 1, 2, 3)], to[1], False, g); luz("l_puesto", "AREA", (0, 0.1, 2.5), 24, (1.0, 0.68, 0.36), 0.8, a=(0, 0.2, 0), padre=g)


def arbol(x, y, alto, rng, hj, tr):
    tubo((x, y, 0), (x + 0.15, y, alto * 0.55), 0.17, tr, 0.11, 10)
    cs = [(x + rng.normal(0, alto * 0.13), y + rng.normal(0, alto * 0.13), alto * (0.62 + 0.10 * k)) for k in range(4)]
    for c in cs: tubo((x + 0.1, y, alto * 0.45), c, 0.07, tr, 0.03, 6)
    return cs, [alto * 0.24, alto * 0.25, alto * 0.21, alto * 0.16]


def luna(sd, radio=1.3):
    """La luna, aparte del resplandor: la rampa del cielo tiene 256 pasos y no puede dibujar algo tan chico (salía de 10 grados). radio en grados."""
    nt = bpy.context.scene.world.node_tree; N, L = nt.nodes.new, nt.links.new; e = nt.nodes["Background"].inputs[0]; de = e.links[0].from_socket; tc = N("ShaderNodeTexCoord"); no = N("ShaderNodeVectorMath"); no.operation = "NORMALIZE"; L(tc.outputs["Generated"], no.inputs[0])
    di = N("ShaderNodeVectorMath"); di.operation = "DISTANCE"; L(no.outputs[0], di.inputs[0]); di.inputs[1].default_value = tuple(sd); r = math.radians(radio); mr = N("ShaderNodeMapRange"); L(di.outputs["Value"], mr.inputs["Value"]); mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = r, r * 0.95
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; q = {i.identifier: i for i in mx.inputs}; L(mr.outputs[0], q["Factor_Float"]); L(de, q["A_Color"]); q["B_Color"].default_value = (0.80, 0.78, 0.66, 1); L([o for o in mx.outputs if o.identifier == "Result_Color"][0], e)


def plaza():
    rng = np.random.default_rng(9); sd = lugares.cielo("noche", -0.44, dict(alto=0.235, halo=[(0.0, (0, 0, 0)), (0.93, (0, 0, 0)), (0.995, (0.020, 0.028, 0.045)), (1.0, (0.05, 0.062, 0.085))])); luna(sd); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
    # adoquines: piedras redondeadas, cada una con su gris
    pi = bpy.data.materials.new("adoquin"); nt = pi.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; tc = N("ShaderNodeTexCoord"); vo = N("ShaderNodeTexVoronoi"); ent(vo, "Scale").default_value = 5.6; ent(vo, "Randomness").default_value = 0.42; L(tc.outputs["Object"], ent(vo, "Vector")); v2 = N("ShaderNodeTexVoronoi"); v2.feature = "DISTANCE_TO_EDGE"; ent(v2, "Scale").default_value = 5.6; ent(v2, "Randomness").default_value = 0.42; L(tc.outputs["Object"], ent(v2, "Vector"))
    sp = N("ShaderNodeSeparateColor"); L(vo.outputs["Color"], sp.inputs[0]); r = rampa(nt, [(0.0, (0.105, 0.100, 0.098)), (0.5, (0.175, 0.165, 0.155)), (1.0, (0.26, 0.24, 0.215))]); L(sp.outputs[0], r.inputs[0]); e = rampa(nt, [(0.0, (0.12, 0.12, 0.12)), (0.07, (1, 1, 1))]); L(v2.outputs[0], e.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; ent(mx, "Factor_Float").default_value = 1.0; L(r.outputs[0], ent(mx, "A_Color")); L(e.outputs[0], ent(mx, "B_Color")); L([q for q in mx.outputs if q.identifier == "Result_Color"][0], ent(b, "Base Color")); ent(b, "Roughness").default_value = 0.42
    al = rampa(nt, [(0.0, (0, 0, 0)), (0.16, (1, 1, 1))]); L(v2.outputs[0], al.inputs[0]); bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.8; ent(bu, "Distance").default_value = 0.02; L(al.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal")); cuad("piso", [(-45, -14, 0), (45, -14, 0), (45, 45, 0), (-45, 45, 0)], pi)
    # tarima del centro, copa y mástil
    pz = mat("piedra", (0.42, 0.39, 0.34), 0.7, bump=(30, 0.4)); fo = mat("filo_t", (0.90, 0.56, 0.12), 0.35, metal=0.9); torno("tarima", [(1.72, 0), (1.72, 0.17), (1.30, 0.17), (1.30, 0.35), (0.01, 0.35)], pz, n=64, tapas=False).location = (0, 3.4, 0)
    for q, z in ((1.725, 0.165), (1.305, 0.345)): torno("filo", [(q, z - 0.03), (q + 0.006, z - 0.012), (q, z + 0.004)], fo, n=64, tapas=False).location = (0, 3.4, 0)
    antes = set(bpy.data.objects); S0.copa(0, 3.15)
    for o in set(bpy.data.objects) - antes:
        if o.parent is None: o.location.z = 0.35
    cartel(0.42, 0.42, (0, 3.15 - 0.365, 0.35 + 0.60), [], (5, 5, 8), emis=0.6, emb=[(0.5, 0.5, 0.46, DOR)]); hi = mat("hierro_n", (0.022, 0.024, 0.028), 0.4, metal=0.8); tubo((0, 4.05, 0.3), (0, 4.05, 7.0), 0.075, hi, 0.05, 14); esfera("bocha", 0.13, (0, 4.05, 7.1), fo)
    # dieciséis guirnaldas del mástil a los postes, como una carpa de luz
    tr = []; po = [(10.9 * math.cos(math.radians(11.25 + 22.5 * k)), 3.4 + 10.4 * math.sin(math.radians(11.25 + 22.5 * k))) for k in range(16)]; po[3], po[4] = (3.9, 13.6), (-3.9, 13.6); po[5] = (-7.7, 10.75); zp = [4.86 if k in (3, 4) else 4.1 for k in range(16)]     # las dos del fondo se atan al arco
    for k, (x, y) in enumerate(po):
        if k not in (3, 4): tubo((x, y, 0), (x, y, 4.15), 0.05, hi, 0.04, 10); torno("base_p", [(0.16, 0), (0.15, 0.10), (0.06, 0.18)], hi, n=16).location = (x, y, 0)
        tr.append(((0, 4.05, 6.9), (x, y, zp[k]), 0.70 if k in (3, 4) else 0.85)); a, c = po[k], po[(k + 1) % 16]
        if k not in (3, 11): tr.append(((*a, zp[k]), (*c, zp[(k + 1) % 16]), 0.45))
    lamparitas(tr, rng); al_ = [(k, g) for k, g in ((6, "A"), (8, "B"), (0, "C"), (14, "D"))]
    for k, g in al_: x, y = po[k]; tubo((x - 0.5, y - 0.06, 3.95), (x + 0.5, y - 0.06, 3.95), 0.014, hi, None, 6); bandera_grupo(g, (x, y - 0.09, 2.88), emis=0.35)
    # arco de entrada, alfombra, cordón, control y fiscales
    for s in (-1, 1): caja("pilar", (0.42, 0.42, 4.75), (s * 3.9, 13.6, 2.37), mat("pilar_az", (0.010, 0.026, 0.10), 0.6), 0.02); caja("tapa_p", (0.52, 0.52, 0.10), (s * 3.9, 13.6, 4.78), fo, 0.02)
    caja("viga", (7.9, 0.30, 1.05), (0, 13.6, 4.05), mat("viga_az", (0.010, 0.026, 0.10), 0.6), 0.02); cartel(7.6, 0.98, (0, 13.43, 4.05), [("MUNDIAL DE TRUCO", 0.5, 0.46, 0.98, DOR)], NOCHE, emis=1.1, borde=DOR, emb=[(0.075, 0.5, 0.36, DOR), (0.925, 0.5, 0.36, DOR)]); cartel(2.9, 0.80, (0, 13.42, 3.02), [("FECHA 3", 0.5, 0.46, 0.95, (255, 255, 255))], NOCHE, emis=0.9, borde=DOR)
    alfombra(-0.5, 0.5, -8.5, 1.62); alfombra(-0.5, 0.5, 5.18, 13.6); El = lambda a, q: (8.35 * q * math.cos(math.radians(a)), 3.4 + 7.95 * q * math.sin(math.radians(a))); an = np.linspace(-60, 82, 14); cordon([(El(an[i], 1), El(an[i + 1], 1)) for i in range(13)] + [(El(180 - an[i], 1), El(180 - an[i + 1], 1)) for i in range(13)], paso=2.4)
    control(4.80, 8.75, hora="21:04", zc=3.35); oficiales([(-2.75, 3.4, 0, 1.2, False), (2.75, 3.4, 0, -1.2, False)])
    pts = [(*El(a, 1.075 + 0.075 * f), 0.0) for f in range(3) for a in np.arange(-58 + 2 * (f % 2), 229, 4.0) if not 82 < a < 98]; publico(pts, (0, 3.4), rng, parado=True, brillo=0.80, lleno=0.90)
    ven = []
    for a, n, c in ((7, "EMPANADAS", (0.10, 0.36, 0.70)), (46, "CHORIPÁN", (0.62, 0.07, 0.05)), (119, "TORTAS FRITAS", (0.10, 0.36, 0.70)), (166, "CHORIPÁN", (0.62, 0.07, 0.05))): x, y = 13.4 * math.cos(math.radians(a)), 3.4 + 12.4 * math.sin(math.radians(a)); g_ = math.atan2(-(x * 0.55), y + 8); puesto(x, y, g_, n, c, rng); ven.append((x - 0.55 * math.sin(g_), y + 0.55 * math.cos(g_), 0.12))
    publico(ven, (0, 0), rng, parado=True, brillo=1.0, lleno=1.0, nombre="vendedores"); hj = mat_hoja("hoja_pl", (0.030, 0.075, 0.020), (0.085, 0.14, 0.035), 0.45); tro = madera("tronco_pl", (0.08, 0.06, 0.045), (0.16, 0.12, 0.09), (0.26, 0.2, 0.15), (3, 3, 0.5), 0.95, 0, 6); cs, rs = [], []
    for x, y, h in ((-17.5, 9, 7.5), (-12.6, 18.5, 8.0), (-7.6, 20.5, 7.0), (16.8, 10, 7.6), (13.6, 18, 7.8), (-20, 17, 9), (20.5, 18, 8.8), (-15, 1.5, 6.4), (15.4, 2.0, 6.4)): c, r_ = arbol(x, y, h, rng, hj, tro); cs += c; rs += r_; luz("l_arbol", "AREA", (x * 0.94, y - 1.6, 0.3), 42, (1.0, 0.66, 0.34), 0.6, a=(x, y, h * 0.8))
    hojas_copa("follaje", cs, rs, hj, 15000, 0.30, rng); iglesia(5.4, 27.0)
    ca = [mat("casa", c, 0.9, bump=(8, 0.3)) for c in ((0.34, 0.22, 0.14), (0.40, 0.33, 0.24), (0.22, 0.26, 0.30), (0.36, 0.17, 0.12))]; ve = mat("ventana_l", (0, 0, 0), emis=((1.0, 0.60, 0.24), 3.2)); os_ = mat("ventana_o", (0.02, 0.025, 0.04), 0.2)
    for i, (x, w, h) in enumerate(((-33, 7, 5), (-26, 6.4, 6.6), (-19.4, 6, 4.8), (-13, 6.2, 6.0), (-6.4, 6, 4.6), (16.5, 6, 5.4), (23, 6.4, 6.8), (30, 7, 5))):
        caja("casa", (w, 6, h), (x, 32, h / 2), ca[i % 4], 0.03); caja("cornisa", (w + 0.3, 0.4, 0.25), (x, 28.95, h - 0.1), ca[(i + 1) % 4], 0.03)
        for j in range(3):
            for z in ((1.7,) if h < 5.2 else (1.5, 4.4)): caja("vent", (0.95, 0.08, 1.45), (x + (j - 1) * w * 0.3, 28.97, z), ve if rng.random() < 0.55 else os_, 0.02)
    # luz: la carpa de lamparitas desde arriba, el fondo y las mesas
    luz("carpa", "AREA", (0, 3.4, 6.4), 380, (1.0, 0.64, 0.32), 7.0, a=(0, 3.4, 0)); luz("frente", "AREA", (0, -8.0, 4.4), 90, (1.0, 0.76, 0.52), 4.0, a=(0, 3, 1)); luz("copa_l", "AREA", (0, 0.9, 4.2), 60, (1.0, 0.86, 0.62), 0.7, a=(0, 3.2, 1.9))
    for s in (-1, 1): luz("borde", "AREA", (s * 6.0, 3.5, 5.0), 130, (1.0, 0.62, 0.32), 3.0, a=(s * 10.5, 5.0, 1.0))
    luz("borde_f", "AREA", (0, 8.4, 5.2), 170, (1.0, 0.64, 0.34), 5.0, a=(0, 13.5, 1.2))
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(3), RONDA)], pano((0.012, 0.055, 0.210), madera("marco_pl", (0.22, 0.13, 0.06), (0.36, 0.23, 0.12), (0.50, 0.35, 0.20), (5, 5, 1), 0.45, 0.2, 9)), None, (78, 30), color=(1.0, 0.86, 0.68), alto=3.5)


def iglesia(x, y):
    """Iglesia de pueblo: nave con frontón, campanario con reloj y cúpula, iluminada desde abajo."""
    re = mat("revoque", (0.66, 0.56, 0.42), 0.85, bump=(5, 0.35)); mo = mat("moldura", (0.78, 0.70, 0.56), 0.8); os_ = mat("hueco", (0.02, 0.016, 0.014), 0.8); lu = mat("vitral", (0, 0, 0), emis=((1.0, 0.55, 0.18), 3.5)); te = mat("teja", (0.20, 0.075, 0.045), 0.85)
    malla("nave", [(x - 4.6, y, 0), (x + 4.6, y, 0), (x + 4.6, y, 7.6), (x, y, 10.6), (x - 4.6, y, 7.6)] + [(x - 4.6, y + 12, 0), (x + 4.6, y + 12, 0), (x + 4.6, y + 12, 7.6), (x, y + 12, 10.6), (x - 4.6, y + 12, 7.6)], [(0, 1, 2, 3, 4), (1, 6, 7, 2), (5, 0, 4, 9), (4, 3, 8, 9), (3, 2, 7, 8)], re, False)
    for s in (-1, 1): caja("alero", (5.7, 0.55, 0.30), (x + s * 2.32, y - 0.1, 9.16), mo, 0.04, rot=(0, s * math.atan2(3.0, 4.6), 0)); [caja("pilastra", (0.55, 0.30, 7.5), (x + s * q, y - 0.12, 3.75), mo, 0.04) for q in (4.3, 1.75)]
    caja("cornisa", (9.8, 0.5, 0.35), (x, y - 0.12, 7.45), mo, 0.04)
    def arco(cx, z, w, h, m, dy=0.04): n = 14; pts = [(cx - w / 2, z), (cx + w / 2, z)] + [(cx + w / 2 * math.cos(a), z + h + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, n)]; malla("arco", [(a, y - dy, b) for a, b in pts], [tuple(range(len(pts)))], m, False)
    arco(x, 0, 2.5, 3.4, mo, 0.03); arco(x, 0, 2.0, 3.3, os_, 0.05); arco(x - 3.0, 3.0, 1.0, 1.8, lu); arco(x + 3.0, 3.0, 1.0, 1.8, lu); o = torno("roseton", [(0.01, 0), (0.75, 0)], lu, n=32, tapas=False); o.location = (x, y - 0.06, 8.35); o.rotation_euler = (math.pi / 2, 0, 0); o = torno("aro_r", [(0.75, 0), (0.80, 0.12), (0.95, 0.10), (0.98, 0)], mo, n=32, tapas=False); o.location = (x, y - 0.05, 8.35); o.rotation_euler = (math.pi / 2, 0, 0)
    tx = x - 6.4; caja("torre", (3.6, 3.6, 11.0), (tx, y + 1.8, 5.5), re, 0.05)
    for z in (5.2, 10.9): caja("faja_t", (4.0, 4.0, 0.35), (tx, y + 1.8, z), mo, 0.05)
    caja("campanario", (3.0, 3.0, 3.2), (tx, y + 1.8, 12.5), re, 0.05); caja("faja_t", (3.5, 3.5, 0.3), (tx, y + 1.8, 14.2), mo, 0.05); torno("cupula", [(1.55, 0), (1.45, 0.7), (1.05, 1.45), (0.45, 1.95), (0.14, 2.2), (0.12, 2.8), (0.02, 3.0)], te, n=24).location = (tx, y + 1.8, 14.3); mo2 = mat("cruz", (0.80, 0.55, 0.16), 0.4, metal=0.8); caja("cruz", (0.09, 0.09, 1.2), (tx, y + 1.8, 17.8), mo2, 0.01); caja("cruz", (0.7, 0.09, 0.09), (tx, y + 1.8, 17.95), mo2, 0.01)
    yy = y; y = y + 0.28; arco(tx, 11.3, 1.3, 1.2, lu); y = yy; arco(tx, 0.6, 1.0, 2.0, os_)
    o = torno("reloj", [(0.01, 0), (0.80, 0)], mat("esfera_r", (0.8, 0.8, 0.75), 0.6, emis=((1.0, 0.93, 0.78), 1.4)), n=36, tapas=False); o.location = (tx, y - 0.04, 8.4); o.rotation_euler = (math.pi / 2, 0, 0); caja("aguja", (0.06, 0.02, 0.62), (tx, y - 0.07, 8.66), os_, 0.004); caja("aguja", (0.45, 0.02, 0.07), (tx - 0.20, y - 0.07, 8.42), os_, 0.004)
    for a, e in ((x - 2.6, 120), (x + 2.6, 120), (tx, 170)): luz("l_ig", "AREA", (a, y - 3.0, 0.5), e, (1.0, 0.68, 0.36), 1.0, a=(a, y + 0.4, 7.0))


# ================================================================ 3. CUARTOS: EL TEATRO EL DORADO
ARCO = [(-4.35, 0.2), (-1.5, 1.35), (1.5, 1.35), (4.35, 0.2)]


def herradura(s, r=9.0, y0=6.0, yc=13.0):
    """Punto de la herradura a s metros del arranque: (x, y, normal hacia afuera, giro para mirar al escenario)."""
    a, b = yc - y0, math.pi * r
    if s < a: return -r, y0 + s, (-1.0, 0.0)
    if s < a + b: t = math.pi - (s - a) / r; return r * math.cos(t), yc + r * math.sin(t), (math.cos(t), math.sin(t))
    return r, yc - (s - a - b), (1.0, 0.0)


def teatro():
    rng = np.random.default_rng(21); S0.mundo((0.30, 0.16, 0.10), 0.10)
    oro = mat("oro_v", (0.78, 0.47, 0.13), 0.34, metal=0.85, bump=(30, 0.25)); mar = mat("marfil", (0.62, 0.52, 0.38), 0.55, bump=(16, 0.25)); bor = mat("terciopelo", (0.27, 0.008, 0.024), 0.8, tela=0.9); osc = mat("fondo_palco", (0.085, 0.008, 0.012), 0.9); neg = mat("negro_t", (0.006, 0.006, 0.007), 0.9)
    tab = madera("tablas", (0.070, 0.036, 0.018), (0.125, 0.066, 0.032), (0.19, 0.105, 0.052), (6, 0.5, 1), 0.30, 0.3, 9); n = 40
    for i in range(n): w = 17.0 / n; caja("tabla", (w - 0.006, 11.5, 0.05), (-8.5 + w * (i + 0.5), -0.75, -0.025), tab, 0.003)
    caja("frente", (17, 0.12, 1.15), (0, 5.02, -0.60), oro, 0.02); cuad("platea", [(-9.2, 5, -1.15), (9.2, 5, -1.15), (9.2, 23, -0.45), (-9.2, 23, -0.45)], mat("alf_t", (0.12, 0.008, 0.014), 0.95, tela=0.4))
    for s in (-1, 1): cuad("cn", [(s * 9.6, -8, 0), (s * 9.6, 5.2, 0), (s * 9.6, 5.2, 11), (s * 9.6, -8, 11)], neg)
    cuad("cn", [(-9.6, -8, 0), (9.6, -8, 0), (9.6, -8, 11), (-9.6, -8, 11)], neg); cuad("cn", [(-9.6, -8, 9.2), (9.6, -8, 9.2), (9.6, 5.0, 9.2), (-9.6, 5.0, 9.2)], neg); cuad("cn", [(-9.6, -8, -0.03), (9.6, -8, -0.03), (9.6, -6.4, -0.03), (-9.6, -6.4, -0.03)], neg)
    # platea: filas de butacas con gente
    pts = []; bu = mat("butaca", (0.24, 0.010, 0.022), 0.75, tela=0.7)
    for f in range(12):
        y = 7.2 + 1.0 * f; z = -1.15 + 0.70 * (y - 5) / 18; m = 7.6 if y < 13 else math.sqrt(max(0.1, 8.0 ** 2 - (y - 13) ** 2)) - 0.3
        for s in (-1, 1):
            a, b = 0.75, m
            if b - a < 1: continue
            caja("respaldo_b", (b - a, 0.10, 0.62), (s * (a + b) / 2, y + 0.26, z + 0.72), bu, 0.03); caja("filo_b", (b - a, 0.11, 0.03), (s * (a + b) / 2, y + 0.26, z + 1.04), oro, 0.01); pts += [(s * x, y, z + 0.42) for x in np.arange(a + 0.33, b - 0.2, 0.62)]
    # tres pisos de palcos: baranda marfil y dorada, columnas, cortinas y gente adentro
    L = 14.0 + math.pi * 9; NP = 25; paso = L / NP; ap = []; PISOS = (0.75, 3.55, 6.35); m = 160
    def cinta(r0, r1, z0, z1, mt, nombre):
        vs = []
        for k in range(m + 1): x, y, (nx, ny) = herradura(min(L - 1e-6, L * k / m)); vs += [(x + nx * r0, y + ny * r0, z0), (x + nx * r1, y + ny * r1, z1)]
        malla(nombre, vs, [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) for k in range(m)], mt)
    for p, z in enumerate(PISOS):
        cinta(0.0, -0.10, z - 0.10, z + 0.45, mar, "baranda"); cinta(-0.10, 0.0, z + 0.45, z + 0.95, mar, "baranda")
        for zz, g in ((z - 0.14, 0.07), (z + 0.02, 0.035), (z + 0.92, 0.05), (z + 1.0, 0.075)): cinta(-0.05 - g, -0.05 - g, zz - g, zz + g, oro, "moldura"); cinta(-0.05 - g, 0.12, zz + g, zz + g, oro, "moldura")
        cinta(0.0, 1.9, z, z, osc, "piso_p"); cinta(1.9, 1.9, z, z + 2.7, osc, "pared_p"); cinta(0.0, 1.9, z + 2.62, z + 2.62, osc, "techo_p")
        for i in range(NP + 1):
            x, y, (nx, ny) = herradura(min(L - 1e-6, i * paso)); torno("columna", [(0.10, 0), (0.085, 0.06), (0.062, 0.12), (0.055, 1.35), (0.085, 1.42), (0.11, 1.50)], oro, n=12).location = (x + nx * 0.05, y + ny * 0.05, z + 1.02); caja("tabique", (0.05, 1.8, 2.6), (x + nx * 1.0, y + ny * 1.0, z + 1.3), osc, 0.005, rot=(0, 0, math.atan2(ny, nx) - math.pi / 2)); ap.append((x - nx * 0.17, y - ny * 0.17, z + 1.62))
            if i < NP:
                x, y, (nx, ny) = herradura((i + 0.5) * paso); g = math.atan2(ny, nx) - math.pi / 2; telon(paso - 0.12, 0.42, (x + nx * 0.10, y + ny * 0.10, z + 2.12), bor, g, 6, 0.03); caja("escudo", (0.62, 0.03, 0.30), (x - nx * 0.10, y - ny * 0.10, z + 0.46), oro, 0.05, rot=(0, 0, g))
                for u, d in ((-0.48, 0.42), (0.02, 0.50), (0.50, 0.42)): pts.append((x + nx * d - ny * u, y + ny * d + nx * u, z + 0.62))
    cinta(-0.05, -0.05, 9.05, 9.75, mar, "cornisa_t"); cinta(-0.13, -0.13, 9.0, 9.14, oro, "cornisa_t"); cinta(-0.13, -0.13, 9.68, 9.84, oro, "cornisa_t"); publico(pts, lambda p: (p[0] * 0.25, 0.5), rng, brillo=0.70, lleno=0.97)
    lu = mat("aplique", (0, 0, 0), emis=((1.0, 0.62, 0.26), 26.0)); mo = esfera("aplique", 1.0, (0, 0, 0), lu, (1, 1, 1.35), nu=10, nv=8); copias("apliques", ap, np.zeros((len(ap), 3)), np.full(len(ap), 0.058), [mo])
    # palco de honor con el emblema, cúpula y araña
    cartel(2.2, 0.98, (0, 21.72, PISOS[1] + 0.46), [], NOCHE, emis=0.35, borde=DOR, emb=[(0.5, 0.5, 0.44, DOR)]); cartel(4.2, 0.62, (0, 21.56, PISOS[2] + 0.46), [("CUARTOS DE FINAL", 0.5, 0.46, 0.98, DOR)], NOCHE, emis=0.45, borde=DOR)
    cu = mat("cupula", (0.050, 0.075, 0.17), 0.8); torno("cupula", [(9.4, 9.8), (8.6, 10.5), (6.8, 11.4), (4.4, 12.1), (1.8, 12.45), (0.02, 12.5)], cu, n=64, tapas=False).location = (0, 13, 0); malla("cielorraso", [(-9.4, 4.9, 9.8), (9.4, 4.9, 9.8), (9.4, 13, 9.8), (-9.4, 13, 9.8)], [(0, 1, 2, 3)], cu, False)
    for k in range(16): a = 2 * math.pi * k / 16; curva("nervio", [(r * math.cos(a), 13 + r * math.sin(a), z - 0.05) for r, z in ((9.2, 9.9), (8.6, 10.5), (6.8, 11.4), (4.4, 12.1), (1.8, 12.45))], [0.07] * 5, oro, None, 2)
    ar = []; cx, cy, cz = 0, 12.0, 8.3; tubo((cx, cy, cz), (cx, cy, 12.4), 0.03, oro, None, 8); torno("cuerpo_a", [(0.03, 0.9), (0.12, 0.7), (0.07, 0.4), (0.22, 0.15), (0.10, -0.2), (0.20, -0.45), (0.03, -0.75)], oro, n=24).location = (cx, cy, cz); cr = mat("cristal", (1.0, 0.93, 0.80), 0.05, emis=((1.0, 0.74, 0.40), 1.6)); mc = esfera("cristal", 1.0, (0, 0, -70), cr, (0.6, 0.6, 1.5), nu=8, nv=6); cp = []
    for r, dz, n_ in ((1.75, 0.0, 22), (1.20, 0.55, 15), (0.65, 1.0, 9)):
        curva("aro_a", [(cx + r * math.cos(a), cy + r * math.sin(a), cz + dz) for a in np.linspace(0, 2 * math.pi, 41)], [0.032] * 41, oro, None, 2)
        for k in range(n_):
            a = 2 * math.pi * k / n_; p = (cx + r * math.cos(a), cy + r * math.sin(a), cz + dz + 0.14); ar.append(p); cp += [(p[0], p[1], p[2] - 0.26 - 0.13 * j) for j in range(3)]
            if k % 3 == 0: curva("brazo_a", [(cx, cy, cz + dz - 0.25), (cx + r * 0.6 * math.cos(a), cy + r * 0.6 * math.sin(a), cz + dz - 0.30), (cx + r * math.cos(a), cy + r * math.sin(a), cz + dz)], [0.022] * 3, oro, None, 2)
    ma = esfera("arania_luz", 1.0, (0, 0, 0), mat("arania_luz", (0, 0, 0), emis=((1.0, 0.70, 0.34), 34.0)), (1, 1, 1.5), nu=10, nv=8); copias("arania", ar, np.zeros((len(ar), 3)), np.full(len(ar), 0.062), [ma]); mc.location = (0, 0, 0); copias("cristales", cp, np.zeros((len(cp), 3)), np.full(len(cp), 0.040), [mc])
    # boca del escenario vista de atrás: patas de terciopelo recogidas y bambalina
    for s in (-1, 1): telon(2.6, 8.2, (s * 7.6, 4.75, 0), bor, 0, 9, 0.14, abre=s * 0.5); telon(2.2, 8.2, (s * 8.0, 1.6, 0), bor, 0, 8, 0.12)
    telon(17, 1.5, (0, 4.70, 6.9), bor, 0, 44, 0.10); caja("fleco", (17, 0.05, 0.13), (0, 4.56, 6.88), oro, 0.01)
    for s in (-1, 1): h = telon(8.7, 8.2, (s * 4.3, -3.6, 0), bor, 0, 26, 0.13); h.name = "telon_fondo_" + ("d" if s > 0 else "i")
    can = mat("candileja_m", (0, 0, 0), emis=((1.0, 0.66, 0.30), 12.0))
    for x in np.arange(-6.6, 6.7, 0.66):
        if abs(x) > 0.6: esfera("can", 0.055, (x, 4.82, 0.07), can, nu=10, nv=8); torno("pantallita", [(0.10, 0), (0.09, 0.11)], oro, n=14, tapas=False).location = (x, 4.72, 0)
    alfombra(-0.5, 0.5, -5.8, 3.45); S0.copa(0, 4.06); cartel(0.42, 0.42, (0, 4.06 - 0.365, 0.60), [], (5, 5, 8), emis=0.6, emb=[(0.5, 0.5, 0.46, DOR)]); oficiales([(-1.35, 3.95, 0, 0.15, False), (1.35, 3.95, 0, -0.15, False)]); control(-6.2, 3.1, 0, 0.75, "21:37", alto=False)
    cartel(6.4, 1.30, (0, 4.45, 6.22), [("MUNDIAL DE TRUCO", 0.5, 0.33, 0.54, DOR), ("CUARTOS DE FINAL", 0.5, 0.76, 0.40, (255, 255, 255))], NOCHE, emis=0.55, borde=DOR, emb=[(0.070, 0.5, 0.26, DOR), (0.930, 0.5, 0.26, DOR)]); [tubo((q, 4.47, 6.85), (q, 4.47, 9.1), 0.02, oro, None, 6) for q in (-2.8, 2.8)]
    oficiales(tv(6.55, 2.5, 0, math.radians(-42))); luz("tras", "AREA", (0, -7.6, 5.5), 70, (1.0, 0.70, 0.50), 2.0, a=(0, -3.6, 2.5)); luz("arania_l", "AREA", (0, 12, 7.6), 480, (1.0, 0.72, 0.42), 3.5, a=(0, 12, 0)); luz("cupula_l", "AREA", (0, 12, 9.4), 160, (1.0, 0.76, 0.48), 3.0, a=(0, 12.5, 12.5)); luz("honor", "AREA", (0, 14.5, 6.6), 230, (1.0, 0.72, 0.42), 3.0, a=(0, 22, 4.6))
    for s in (-1, 1): luz("palcos", "AREA", (s * 3.0, 11.5, 6.0), 230, (1.0, 0.70, 0.40), 3.0, a=(s * 9.2, 12.5, 4.0)); luz("contra_t", "AREA", (s * 4.2, 4.2, 5.6), 95, (1.0, 0.74, 0.46), 1.2, a=(s * 2.6, 0.6, 1.0))
    luz("copa_l", "AREA", (0, 1.6, 4.6), 80, (1.0, 0.86, 0.62), 0.6, a=(0, 4.0, 1.7))
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(4), ARCO)], pano((0.085, 0.004, 0.010), madera("marco_t", (0.05, 0.02, 0.01), (0.105, 0.044, 0.02), (0.17, 0.08, 0.036), (5, 5, 1), 0.25, 0.6, 9)), (oro, mat("tapizado", (0.25, 0.008, 0.024), 0.8, tela=0.8)), (130, 40), color=(1.0, 0.92, 0.80), alto=4.2)


# ================================================================ 4. SEMIFINALES: EL ESTADIO CUBIERTO
def haz(p, q, r, color, fuerza=0.10):
    """Haz de luz: un cono casi transparente, más claro en el centro."""
    m = bpy.data.materials.new("haz"); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; out = nt.nodes["Material Output"]; em = N("ShaderNodeEmission"); em.name = "haz"; em.inputs[0].default_value = (*color, 1); em.inputs[1].default_value = 1.0; tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); lw = N("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.5; r_ = rampa(nt, [(0.0, (fuerza,) * 3), (0.45, (fuerza * 0.45,) * 3), (0.95, (0, 0, 0))]); L(lw.outputs["Facing"], r_.inputs[0]); L(r_.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    p, q = Vector(p), Vector(q); o = torno("haz", [(0.10, 0), (r, (q - p).length)], m, n=36, tapas=False); o.location = p; o.rotation_euler = (q - p).to_track_quat("Z", "Y").to_euler(); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False; return o


def anillo(r, z, h, n, textos, fondo=NOCHE, emis=1.2, a0=0.0, centro=(0, 0), incl=0.0):
    """Cinta de carteles en ronda, mirando al centro."""
    base = []
    for ln in textos: base.append(cartel(2 * r * math.tan(math.pi / n) * 1.005, h, (0, 0, -90), ln[0], fondo, 0, emis, emb=ln[1] if len(ln) > 1 else ()))
    for k in range(n): a = a0 + 2 * math.pi * k / n; c = clonar(base[k % len(base)]); c.location = (centro[0] + r * math.sin(a), centro[1] + r * math.cos(a), z); c.rotation_euler = (incl, 0, -a)


def estadio():
    rng = np.random.default_rng(33); S0.mundo((0.05, 0.09, 0.20), 0.05); neg = mat("piso_neg", (0.012, 0.015, 0.024), 0.30); led = mat("led_cel", (0, 0, 0), emis=((0.10, 0.45, 1.0), 9.0)); leo = mat("led_oro", (0, 0, 0), emis=((1.0, 0.55, 0.14), 5.0)); gr = mat("gris_pl", (0.035, 0.040, 0.055), 0.35, metal=0.4)
    cuad("piso", [(-16, -16, -0.6), (16, -16, -0.6), (16, 16, -0.6), (-16, 16, -0.6)], neg); torno("plataforma", [(7.5, -0.6), (7.5, -0.32), (6.52, -0.32), (6.5, 0.0), (0.01, 0.0)], neg, n=128, tapas=False).data.shade_flat()
    for r, z in ((7.51, -0.40), (6.53, -0.08)): torno("anillo_l", [(r, z - 0.045), (r + 0.012, z), (r, z + 0.045)], led, n=96, tapas=False)
    torno("filo_o", [(6.42, 0.004), (6.36, 0.004)], leo, n=96, tapas=False); torno("circulo", [(1.52, 0.004), (1.47, 0.004)], leo, n=64, tapas=False).location = (0, 1.7, 0)
    # tribunas en los cuatro costados, casi a oscuras, con celulares prendidos
    F = 22; pr = [(13.6, -0.6), (13.6, 0.9)]
    for f in range(F): pr += [(13.6 + 0.92 * f + 0.02, 0.9 + 0.60 * f), (13.6 + 0.92 * (f + 1), 0.9 + 0.60 * f)]
    pr += [(34.5, 15.5), (36, 24)]; torno("tribuna", pr, mat("tribuna_o", (0.018, 0.022, 0.036), 0.9), n=96, tapas=False); pts = []
    for f in range(F):
        r = 14.05 + 0.92 * f; n = int(2 * math.pi * r / 0.62)
        for k in range(n):
            a = 2 * math.pi * k / n
            if abs((a * 8 / math.pi + 0.5) % 1 - 0.5) * math.pi / 8 * r > 0.55: pts.append((r * math.sin(a), r * math.cos(a), 0.92 + 0.60 * f))
    publico(pts, (0, 0), rng, brillo=0.62, lleno=0.94); cel = mat("celular", (0, 0, 0), emis=((0.80, 0.90, 1.0), 22.0)); mo = esfera("cel", 1.0, (0, 0, 0), cel, nu=6, nv=4); ii = rng.choice(len(pts), 420, replace=False); c = np.array(pts)[ii]; c[:, :2] *= 1 - 0.35 / np.hypot(c[:, 0], c[:, 1])[:, None]; c[:, 2] += rng.uniform(0.75, 1.15, len(c)); copias("celulares", c, np.zeros((len(c), 3)), rng.uniform(0.018, 0.034, len(c)), [mo])
    anillo(13.52, 0.32, 0.95, 28, [([("MUNDIAL DE TRUCO", 0.5, 0.46, 0.95, DOR)],), ([("SEMIFINALES", 0.60, 0.46, 0.70, (255, 255, 255))], [(0.10, 0.5, 0.34, DOR)])], emis=0.9)
    # cubo de cuatro pantallas y estructura del techo
    C = (0, 1.0, 6.4); caja("cubo", (4.5, 4.5, 2.7), C, gr, 0.04); caras = ([("SEMIFINALES", 0.5, 0.19, 0.24, DOR), ("DOS MESAS", 0.5, 0.52, 0.24, (255, 255, 255)), ("DOS LUGARES EN LA FINAL", 0.5, 0.78, 0.17, (120, 190, 255))], [])
    for k in range(4): a = k * math.pi / 2; x, y = C[0] + 2.27 * math.sin(a), C[1] - 2.27 * math.cos(a); cartel(4.4, 2.5, (x, y, C[2]), caras[k % 2], NOCHE, a, 1.7, emb=() if k % 2 == 0 else [(0.5, 0.5, 0.42, DOR)])
    o = cartel(4.4, 4.4, (C[0], C[1], 5.035), [], NOCHE, 0, 0.7, borde=DOR, emb=[(0.5, 0.5, 0.40, DOR)]); o.rotation_euler = (math.pi / 2, 0, 0)
    for z in (5.02, 7.78): [caja("led_c", (4.62 if s[0] == 0 else 0.05, 0.05 if s[0] == 0 else 4.62, 0.07), (C[0] + s[0] * 2.29, C[1] + s[1] * 2.29, z), led, 0.004) for s in ((0, -1), (0, 1), (-1, 0), (1, 0))]
    for s in (-1, 1): [tubo((C[0] + s * 1.9, C[1] + t * 1.9, 7.7), (C[0] + s * 1.9, C[1] + t * 1.9, 13.4), 0.02, gr, None, 6) for t in (-1, 1)]
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]: p = Vector((9.0 * math.cos(a), 1 + 9.0 * math.sin(a), 13.2)); q = Vector((9.0 * math.cos(a + math.pi / 6), 1 + 9.0 * math.sin(a + math.pi / 6), 13.2)); [tubo(p + Vector((0, 0, d)), q + Vector((0, 0, d)), 0.05, gr, None, 6) for d in (0, 0.5)]; caja("foco_c", (0.4, 0.4, 0.45), p - Vector((0, 0, 0.35)), gr, 0.03); haz(p - Vector((0, 0, 0.5)), (6.9 * math.cos(a), 6.9 * math.sin(a), -0.4), 0.85, (0.14, 0.45, 1.0), 0.040)
    lente = mat("lente_c", (0, 0, 0), emis=((0.55, 0.78, 1.0), 60.0))
    for a in np.linspace(0, 2 * math.pi, 13)[:-1]: esfera("lente", 0.12, (9.0 * math.cos(a), 1 + 9.0 * math.sin(a), 12.62), lente, (1, 1, 0.5), nu=12, nv=8)
    for s in (-1, 1): haz((s * 2.2, -0.4, 12.9), (s * 2.2, 0, 0.0), 1.45, (1.0, 0.93, 0.80), 0.016)
    alfombra(-0.5, 0.5, -6.3, 0.1, 0.002); S0.copa(0, 1.7); cartel(0.42, 0.42, (0, 1.7 - 0.365, 0.60), [], (5, 5, 8), emis=1.0, emb=[(0.5, 0.5, 0.46, DOR)]); oficiales([(-4.25, 1.5, 0, 0.9, False), (4.25, 1.5, 0, -0.9, False)]); control(0, 4.7, hora="22:10")
    luz("copa_l", "SPOT", (0, -0.6, 8.8), 900, (1.0, 0.88, 0.66), 0.3, a=(0, 1.7, 1.5)); bpy.data.lights["copa_l"].spot_size = 0.32; [luz("tribuna_l", "AREA", (9.0 * math.cos(a), 9.0 * math.sin(a), 11.5), 620, (0.24, 0.46, 1.0), 4.0, a=(24 * math.cos(a), 24 * math.sin(a), 6.0)) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    for s in (-1, 1): luz("contra_c", "AREA", (s * 5.2, 3.6, 3.6), 34, (0.18, 0.50, 1.0), 1.4, a=(s * 2.4, 0, 1.1))
    luz("trib_f", "AREA", (0, 8.0, 9.5), 700, (0.24, 0.45, 1.0), 6.0, a=(0, 24, 6))
    br = mat("marco_e", (0.03, 0.035, 0.05), 0.25, metal=0.8); sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(5), ((-2.2, 0.0), (2.2, 0.0)))], pano((0.010, 0.026, 0.120), br, led), (br, mat("tapiz_e", (0.012, 0.028, 0.11), 0.7, tela=0.5)), (290, 62), color=(1.0, 0.95, 0.88), alto=4.0)


# ================================================================ 5. FINAL: LA CANCHA
def cancha():
    from animar import Actor
    rng = np.random.default_rng(55); Zp = -0.45; w = lugares.cielo("noche", 0.55, dict(alto=0.75)); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.5
    # pasto en franjas, líneas y arcos
    pa = bpy.data.materials.new("pasto_c"); nt = pa.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new; tc = N("ShaderNodeTexCoord"); sx = N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sx.inputs[0]); mo_ = N("ShaderNodeMath"); mo_.operation = "PINGPONG"; mo_.inputs[1].default_value = 5.25; L(sx.outputs[0], mo_.inputs[0]); gt = N("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = 2.625; L(mo_.outputs[0], gt.inputs[0]); r = rampa(nt, [(0.0, (0.030, 0.115, 0.022)), (1.0, (0.058, 0.185, 0.036))]); L(gt.outputs[0], r.inputs[0]); no = N("ShaderNodeTexNoise"); ent(no, "Scale").default_value = 55; ent(no, "Detail").default_value = 6; L(tc.outputs["Object"], ent(no, "Vector")); r2 = rampa(nt, [(0.3, (0.55, 0.55, 0.55)), (0.7, (1.25, 1.25, 1.2))]); L(no.outputs[0], r2.inputs[0]); mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; ent(mx, "Factor_Float").default_value = 1.0; L(r.outputs[0], ent(mx, "A_Color")); L(r2.outputs[0], ent(mx, "B_Color")); L([q for q in mx.outputs if q.identifier == "Result_Color"][0], ent(b, "Base Color")); ent(b, "Roughness").default_value = 0.85; bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.9; ent(bu, "Distance").default_value = 0.03; L(no.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal"))
    cuad("campo", [(-62, -44, Zp), (62, -44, Zp), (62, 44, Zp), (-62, 44, Zp)], pa); li = mat("cal", (0.80, 0.82, 0.80), 0.8); z = Zp + 0.012
    def raya(x0, y0, x1, y1, a=0.12): d = Vector((x1 - x0, y1 - y0, 0)).normalized().cross(Vector((0, 0, 1))) * a / 2; p, q = Vector((x0, y0, z)), Vector((x1, y1, z)); cuad("cal", [p - d, q - d, q + d, p + d], li)
    def curvo(cx, cy, R, a0, a1, a=0.12): t = np.linspace(a0, a1, 90); malla("cal", [(cx + (R + s * a / 2) * math.cos(u), cy + (R + s * a / 2) * math.sin(u), z) for s in (-1, 1) for u in t], [(i, i + 1, 91 + i, 90 + i) for i in range(89)], li, False)
    for s in (-1, 1):
        raya(-52.5, s * 34, 52.5, s * 34); raya(s * 52.5, -34, s * 52.5, 34); raya(s * 36, -20.16, s * 36, 20.16); [raya(s * 36, t * 20.16, s * 52.5, t * 20.16) for t in (-1, 1)]
        for t in (-3.66, 3.66): tubo((s * 52.5, t, Zp), (s * 52.5, t, Zp + 2.44), 0.06, li, None, 8)
        tubo((s * 52.5, -3.66, Zp + 2.44), (s * 52.5, 3.66, Zp + 2.44), 0.06, li, None, 8)
    raya(0, -34, 0, 34); curvo(0, 0, 9.15, 0, 2 * math.pi)
    # plataforma blanca con filete dorado y anillo celeste
    bl = mat("plat_b", (0.36, 0.38, 0.41), 0.62); oro = mat("plat_o", (0.95, 0.60, 0.14), 0.28, metal=0.9); ce = mat("plat_c", (0.14, 0.42, 0.80), 0.45); torno("plataforma", [(4.2, Zp), (4.2, Zp + 0.20), (3.6, Zp + 0.20), (3.6, 0.0), (0.0004, 0.0)], bl, n=128, tapas=False).data.shade_flat()
    for r_, zz in ((4.205, Zp + 0.17), (3.605, -0.03)): torno("filo", [(r_, zz - 0.03), (r_ + 0.012, zz), (r_, zz + 0.03)], oro, n=96, tapas=False)
    torno("anillo_c", [(3.40, 0.005), (2.72, 0.005)], ce, n=96, tapas=False); [torno("anillo_o", [(q + 0.025, 0.007), (q - 0.025, 0.007)], oro, n=96, tapas=False) for q in (3.43, 2.69)]
    S0.copa(2.0, 0.9); cartel(0.42, 0.42, (2.0, 0.9 - 0.365, 0.60), [], (5, 5, 8), emis=0.8, emb=[(0.5, 0.5, 0.46, DOR)]); alfombra(-0.5, 0.5, -34, -4.3, Zp + 0.004); oficiales([(0.16, 3.15, 0, 0.0, False)]); control(-10.2, 5.2, Zp, 1.0, "23:00")
    # tribunas de dos bandejas en rectángulo redondeado
    def borde(d):
        hx, hy, R = 60.0 + d, 42.0 + d, 18.0 + d; P = []
        for cx, cy, a0 in ((hx - R, hy - R, 0), (-(hx - R), hy - R, 90), (-(hx - R), -(hy - R), 180), (hx - R, -(hy - R), 270)): P += [(cx + R * math.cos(math.radians(a0 + a)), cy + R * math.sin(math.radians(a0 + a))) for a in range(0, 91, 6)]
        return P
    def extr(perfil, mt, nombre): A = [borde(d) for d, _ in perfil]; n = len(A[0]); vs = [(x, y, zz) for q, (_, zz) in zip(A, perfil) for x, y in q]; malla(nombre, vs, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(perfil) - 1) for k in range(n)], mt, False)
    ce_ = mat("cemento", (0.10, 0.11, 0.13), 0.9); B = [(0, 20, 1.2, 0.85, 0.50), (19.5, 21, 14.0, 0.82, 0.64)]; pts = []
    for d0, F, z0, pd, pz in B:
        pr = [(d0, z0 - (2.0 if d0 == 0 else 2.6))] + [q for f in range(F) for q in ((d0 + pd * f + 0.01, z0 + pz * f), (d0 + pd * (f + 1), z0 + pz * f))] + [(d0 + pd * F, z0 + pz * F + 1.4)]; extr(pr, ce_, "bandeja")
        for f in range(F):
            P = borde(d0 + pd * f + 0.42); P.append(P[0]); acc = 0.0
            for (x0, y0), (x1, y1) in zip(P, P[1:]):
                l = math.hypot(x1 - x0, y1 - y0); s = acc
                while s < l: pts.append((x0 + (x1 - x0) * s / l, y0 + (y1 - y0) * s / l, z0 + pz * f + 0.03)); s += 0.68
                acc = s - l
    pts = [p for p in pts if abs((math.atan2(p[1], p[0]) * 20 / math.pi) % 1 - 0.5) < 0.485]; publico(pts, (0, 0), rng, brillo=1.0, ojos=False, lleno=0.93, colores=ROJIBLANCO); print("público de la cancha:", len(pts), flush=True)
    # cinta de carteles, trapos en la bandeja alta y pantalla de la cabecera
    ps = [([("MUNDIAL DE TRUCO", 0.5, 0.46, 0.95, DOR)], [(0.07, 0.5, 0.40, DOR), (0.93, 0.5, 0.40, DOR)]), ([("LA FINAL", 0.5, 0.46, 0.95, (255, 255, 255))], [(0.25, 0.5, 0.40, DOR), (0.75, 0.5, 0.40, DOR)])]; ba = [cartel(7.9, 1.05, (0, 0, -90), a, NOCHE, 0, 0.9, emb=e) for a, e in ps]
    for i in range(13):
        for s in (-1, 1): c = clonar(ba[i % 2]); c.location = (-48 + 8 * i, s * 38.5, Zp + 0.55); c.rotation_euler = (0, 0, 0 if s > 0 else math.pi)
    for i in range(9):
        for s in (-1, 1): c = clonar(ba[i % 2]); c.location = (s * 57.0, -32 + 8 * i, Zp + 0.55); c.rotation_euler = (0, 0, -s * math.pi / 2)
    tr = [("FALTA ENVIDO", (196, 22, 30), (255, 255, 255)), ("VALE CUATRO", (248, 246, 240), (190, 18, 26)), ("CON 33 ALCANZA", (196, 22, 30), (255, 255, 255)), ("QUIERO RETRUCO", (248, 246, 240), (190, 18, 26)), ("EL ENVIDO ESTÁ PRIMERO", (196, 22, 30), (255, 255, 255)), ("PRIMERA VALE DOBLE", (248, 246, 240), (190, 18, 26)), ("SON BUENAS", (196, 22, 30), (255, 255, 255))]
    for i, (t_, f_, c_) in enumerate(tr): cartel(10.5, 1.8, (-39 + 13 * i, 42 + 19.1, 13.95), [(t_, 0.5, 0.46, 0.80, c_)], f_, 0, 0.10); cartel(10.5, 1.8, (-39 + 13 * i, -(42 + 19.1), 13.95), [(tr[(i + 3) % 7][0], 0.5, 0.46, 0.80, tr[(i + 3) % 7][2])], tr[(i + 3) % 7][1], math.pi, 0.10)
    caja("marco_pan", (27, 1.2, 10.4), (0, 82.5, 34.5), mat("marco_pan", (0.02, 0.022, 0.03), 0.5), 0.1); cartel(26, 9.6, (0, 81.8, 34.5), [("GRAN FINAL", 0.5, 0.30, 0.44, DOR), ("MUNDIAL DE TRUCO", 0.5, 0.72, 0.32, (255, 255, 255))], NOCHE, 0, 1.5, borde=DOR)
    import hinchada; hinchada.armar(borde, Zp)          # 31/12, Valentín: "Hacela roja y blanca"
    # cuatro torres de luz, cada una con su material y su foco para poder apagarlas de a una
    hi = mat("torre_h", (0.20, 0.21, 0.23), 0.5, metal=0.6)
    for k, (x, y) in enumerate(((-41, 74), (41, 74), (-41, -74), (41, -74))):
        lm = mat(f"torre{k}", (0, 0, 0), emis=((0.92, 0.96, 1.0), 60.0)); s = 1 if y < 0 else -1; g = math.atan2(-x, y) ; H = 47
        for a, c in ((-1.6, -1.6), (1.6, -1.6), (1.6, 1.6), (-1.6, 1.6)): tubo((x + a, y + c, 0), (x + a * 0.5, y + c * 0.5, H), 0.22, hi, 0.15, 8)
        for j in range(9): zz = H * j / 9; q = 1.6 * (1 - 0.5 * j / 9); q2 = 1.6 * (1 - 0.5 * (j + 1) / 9); [tubo((x - q, y + t * q, zz), (x + q2, y + t * q2, H * (j + 1) / 9), 0.08, hi, None, 5) for t in (-1, 1)]
        p = vacio("panel_t", (x, y, H + 3)); p.rotation_euler = (0, 0, math.atan2(-x, y)) if y > 0 else (0, 0, math.atan2(-x, y)); d = Vector((-x, -y, 0)).normalized(); p.rotation_euler = (0, 0, math.atan2(d.x, -d.y)); caja("panel", (10.5, 0.6, 7.0), (0, 0, 0), hi, 0.05, p)
        for i in range(6):
            for j in range(4): o = torno("foco_t", [(0.01, 0), (0.62, 0)], lm, n=16, tapas=False); o.parent = p; o.location = (-4.25 + 1.7 * i, -0.36, -2.5 + 1.67 * j); o.rotation_euler = (math.pi / 2, 0, 0)
        hl = bpy.data.materials.new(f"halo{k}"); nt = hl.node_tree; N, L = nt.nodes.new, nt.links.new; em = N("ShaderNodeEmission"); em.name = "halo"; em.inputs[0].default_value = (0.72, 0.86, 1.0, 1); em.inputs[1].default_value = 0.8; t_ = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); gd = N("ShaderNodeTexGradient"); gd.gradient_type = "SPHERICAL"; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / 17,) * 3; L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], gd.inputs[0]); rr = rampa(nt, [(0.0, (0, 0, 0)), (0.5, (0.06, 0.06, 0.06)), (1.0, (0.55, 0.55, 0.55))]); L(gd.outputs[0], rr.inputs[0]); L(rr.outputs[0], mx.inputs[0]); L(t_.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes["Material Output"].inputs[0]); o = torno("halo", [(0.01, 0), (17, 0)], hl, n=40, tapas=False); o.parent = p; o.location = (0, -0.9, 0); o.rotation_euler = (math.pi / 2, 0, 0); o.visible_shadow = False; o.visible_diffuse = False
        luz(f"torre{k}", "AREA", (x * 0.97, y * 0.97, H + 2), 25000, (0.90, 0.95, 1.0), 8.0, a=(0, y * 0.10, 0))
    luz("final_m", "SPOT", (0, -1.0, 9.0), 3800, (1.0, 0.88, 0.70), 0.35, a=(0, 0.4, 0.6)); bpy.data.lights["final_m"].spot_size = 0.60; haz((0, -0.9, 13.0), (0, 0, 0.0), 2.2, (1.0, 0.86, 0.62), 0.022); luz("copa_f", "SPOT", (2.6, -2.8, 6.0), 700, (1.0, 0.88, 0.66), 0.2, a=(2.0, 0.9, 1.6)).data.spot_size = 0.30
    # los catorce que perdieron, en primera fila
    sentar([(*fecha(6)[0], (0.0, 0.0))], pano((0.055, 0.240, 0.520), madera("marco_f", (0.10, 0.048, 0.02), (0.21, 0.105, 0.045), (0.33, 0.18, 0.08), (5, 5, 1), 0.22, 0.7, 9)), (mat("silla_f", (0.86, 0.55, 0.14), 0.3, metal=0.8), mat("tapiz_f", (0.66, 0.70, 0.74), 0.7, tela=0.4)), (130, 44), color=(1.0, 0.95, 0.88), alto=4.4, numeros=False)
    cartel(0.26, 0.15, (0.0, 0.575, TAPA + 0.082), [("FINAL", 0.5, 0.48, 0.66, DOR)], NOCHE, 0, 0.12, incl=math.radians(-12), ppm=900); caja("atril", (0.27, 0.010, 0.158), (0.0, 0.584, TAPA + 0.081), mat("atril", (0.02, 0.02, 0.025), 0.4), 0.003, rot=(math.radians(-12), 0, 0))
    Z = sys.modules["personajes"]; lento, Z.Personaje._cil = Z.Personaje._cil, S0.cil_rapido; si = sillas_modelo((mat("silla_e", (0.10, 0.12, 0.16), 0.35, metal=0.6), mat("tapiz_f2", (0.02, 0.05, 0.16), 0.7)))["claude"]; si.location = (0, 0, -60); si.rotation_euler = (0, 0, 0); MIRONES.clear(); aa = mat("tarima_e", (0.010, 0.024, 0.090), 0.7)
    for a0, a1 in ((4, 44.5), (59, 81), (94, 172)):          # el hueco de la derecha es para la copa: desde la cámara no tapa a nadie
        t_ = np.radians(np.linspace(a0, a1, 40)); pf = [(5.55, Zp), (5.55, Zp + 0.22), (6.95, Zp + 0.22), (6.95, Zp)]; vs = [(q * math.cos(u), q * math.sin(u), zz) for q, zz in pf for u in t_]; malla("tarima_e", vs, [(i * 40 + k, i * 40 + k + 1, (i + 1) * 40 + k + 1, (i + 1) * 40 + k) for i in range(3) for k in range(39)] + [(0, 40, 80, 120), (39, 79, 119, 159)], aa, False); curva("filo_e", [(5.545 * math.cos(u), 5.545 * math.sin(u), Zp + 0.215) for u in t_], [0.018] * 40, oro, None, 2)
        luz("elim", "AREA", (3.4 * math.cos(math.radians((a0 + a1) / 2)), 3.4 * math.sin(math.radians((a0 + a1) / 2)), 3.6), 70, (0.85, 0.92, 1.0), 2.0, a=(6.2 * math.cos(math.radians((a0 + a1) / 2)), 6.2 * math.sin(math.radians((a0 + a1) / 2)), 0.7)).visible_glossy = False
    el = QJ.eliminados()[:14]; v0 = (14 - len(el)) // 2          # los que todavía juegan no miran: su silla queda vacía
    for i, k in enumerate([None] * v0 + el + [None] * (14 - len(el) - v0)):
        a = math.radians((10, 19.5, 29, 38.5, 65, 75, 100, 109.4, 118.8, 128.2, 137.6, 147, 156.4, 165.8)[i]); x, y = 6.2 * math.cos(a), 6.2 * math.sin(a); g = math.atan2(-x, y); c = clonar(si); c.location = (x, y, Zp + 0.22); c.rotation_euler = (0, 0, g)
        if not k: continue
        P = Z.Personaje("m_" + k, (x, y, Zp + 0.22), g); A = Actor(k, 200 + i, 30.0); r = np.random.default_rng(300 + i); t = r.uniform(0.3, 1.5)
        while t < 27: A.mirar(t, (float(r.uniform(-14, 14)), float(r.uniform(0, 10)))); A.gesto(t, ceja=r.uniform(0, 0.7), sonrisa=r.choice([-0.3, -0.3, 0.15, 0.45]), incl=r.uniform(0, 4)); t += r.uniform(1.6, 3.4)
        MIRONES.append((P, A))
    Z.Personaje._cil = lento; posar(0.5)


MIRONES = []


SEDES = {"club": club, "plaza": plaza, "teatro": teatro, "estadio": estadio, "cancha": cancha}
# posición, a dónde mira, lente. "general", "cerca" (una mesa) y "camino" (entre dos mesas)
CAMS = {
    "club": {"general": ((0.0, -6.7, 2.50), (0.0, 3.6, 1.70), 19.5), "cerca": ((1.35, 1.95, 2.45), (1.60, 4.42, 0.98), 30), "camino": ((-3.35, -2.75, 1.85), (-0.7, 3.4, 1.10), 24), "copa": ((1.05, 10.55, 2.75), (-0.75, 2.0, 1.15), 21)},
    "plaza": {"general": ((-5.4, -5.6, 2.55), (1.7, 6.2, 2.35), 20), "cerca": ((-2.15, -2.80, 2.40), (-1.90, -0.28, 0.98), 30), "camino": ((-6.5, 0.4, 1.95), (1.0, 4.4, 1.55), 22)},
    "teatro": {"general": ((-5.6, -3.6, 2.35), (1.5, 6.5, 2.75), 19), "cerca": ((-1.75, -1.15, 2.40), (-1.50, 1.37, 0.98), 30), "camino": ((0.0, -4.3, 2.0), (0.0, 7.0, 3.0), 19)},
    "estadio": {"general": ((-2.3, -8.0, 1.75), (0.25, 2.4, 3.62), 16.5), "cerca": ((-2.45, -2.50, 2.40), (-2.20, 0.02, 0.98), 30), "camino": ((-4.9, -2.9, 1.85), (1.4, 1.6, 1.62), 23)},
    "cancha": {"general": ((-0.75, -5.0, 1.80), (0.55, 3.2, 2.50), 20), "cerca": ((-0.25, -2.50, 2.40), (0.0, 0.02, 0.98), 30), "camino": ((0.0, -66.0, 31.0), (0.0, 6.0, 1.0), 26)},
}
EXPO = {"club": 0.15, "plaza": 0.35, "teatro": 0.60, "estadio": 0.55, "cancha": 0.25}
# recorrido de 10 segundos: (segundo, posición, mira, lente). Dos claves iguales seguidas = la cámara está parada en esa mesa.
PASEO = {
    "club": [(0, (0.0, -7.2, 2.9), (0.0, 3.4, 1.60), 21), (2.4, (0.0, -4.5, 2.10), (-0.7, 1.8, 1.25), 23), (4.4, (-1.05, -2.85, 1.80), (-1.55, 0.2, 1.10), 26), (6.2, (-1.15, -2.72, 1.76), (-1.58, 0.1, 1.09), 27), (7.0, (-0.25, -2.25, 1.85), (0.1, 2.6, 1.25), 24), (8.0, (0.15, -0.55, 1.82), (1.1, 3.9, 1.18), 25), (9.2, (1.32, 1.42, 1.76), (1.60, 4.4, 1.14), 27), (10, (1.36, 1.48, 1.75), (1.60, 4.4, 1.14), 27)],
    "plaza": [(0, (-7.2, -9.0, 6.9), (0.6, 5.0, 1.5), 20), (1.4, (-6.8, -8.7, 6.2), (0.6, 5.0, 1.6), 20), (2.8, (-4.6, -7.5, 3.0), (-0.3, 3.4, 1.45), 21), (4.0, (-1.9, -4.7, 2.15), (-1.3, 1.6, 1.35), 23), (5.0, (-2.4, -3.35, 1.85), (-1.75, 0.0, 1.16), 26), (6.4, (-2.5, -3.25, 1.82), (-1.80, 0.0, 1.15), 27), (8.0, (-5.2, -1.9, 1.85), (-3.0, 2.2, 1.20), 25), (9.4, (-7.05, -0.95, 1.80), (-4.3, 2.2, 1.18), 25), (10, (-7.12, -0.88, 1.80), (-4.3, 2.25, 1.18), 25)],
    "teatro": [(0, (0.0, -7.2, 1.9), (0.0, 4.0, 1.9), 22), (2.0, (0.0, -6.6, 2.1), (0.0, 7.0, 2.6), 21), (3.8, (0.0, -4.6, 2.5), (0.0, 9.0, 3.1), 20), (5.4, (-2.1, -2.6, 1.95), (-1.5, 2.4, 1.45), 24), (6.7, (-2.0, -2.2, 1.85), (-1.45, 2.2, 1.38), 25), (8.6, (1.35, -2.1, 1.85), (1.65, 2.4, 1.45), 25), (9.5, (1.75, -2.1, 1.85), (1.75, 2.4, 1.45), 25), (10, (1.78, -2.1, 1.85), (1.76, 2.4, 1.45), 25)],
    "estadio": [(0, (0.0, -9.6, 6.6), (0.0, 1.0, 5.9), 22), (1.6, (0.0, -9.6, 5.6), (0.0, 1.0, 3.4), 21), (3.8, (-2.6, -5.0, 2.2), (-1.9, 1.0, 1.35), 24), (5.0, (-2.75, -3.1, 1.85), (-1.95, 0.3, 1.18), 25), (6.4, (-2.55, -3.0, 1.82), (-1.90, 0.3, 1.17), 26), (8.2, (0.4, -3.9, 1.85), (1.2, 0.5, 1.25), 25), (9.4, (2.55, -3.1, 1.82), (1.95, 0.3, 1.17), 25), (10, (2.65, -3.05, 1.82), (1.92, 0.3, 1.17), 25)],
    "cancha": [(0, (0.0, -67.0, 33.0), (0.0, 4.0, 10.5), 24), (1.2, (0.0, -64.0, 30.5), (0.0, 4.0, 9.0), 24), (4.4, (-1.6, -10.5, 4.0), (0.2, 3.0, 2.2), 22), (6.0, (-1.0, -4.0, 1.90), (0.38, 1.0, 1.74), 19), (8.2, (-0.85, -3.95, 1.88), (0.35, 1.0, 1.78), 19), (10, (-0.7, -3.9, 1.86), (0.45, 1.0, 1.78), 19)],
}
# segundos del paseo que se numeran en el plano del dossier
MARCAS = dict(club=[0, 2.4, 5.2, 8.0, 9.7], plaza=[0, 4.0, 5.8, 8.0, 9.7], teatro=[0, 3.8, 6.0, 9.6], estadio=[0, 5.6, 8.2, 9.7], cancha=[4.4, 8.0])
FPSV = int(os.environ.get("FPSV", 60))


def recorrido(sede, t):
    """Curva suave por las claves del paseo, sin pasarse en las frenadas."""
    K = PASEO[sede]; T_ = [k[0] for k in K]; V = np.array([[*k[1], *k[2], k[3]] for k in K], float); n = len(K); D = np.diff(V, axis=0) / np.diff(T_)[:, None]; M = np.zeros_like(V)
    for i in range(1, n - 1): a, b = D[i - 1], D[i]; ok = a * b > 0; M[i][ok] = 2 * a[ok] * b[ok] / (a[ok] + b[ok])
    i = min(n - 2, max(0, int(np.searchsorted(T_, t, "right")) - 1)); h = T_[i + 1] - T_[i]; u = min(1, max(0, (t - T_[i]) / h)); v = (2 * u ** 3 - 3 * u * u + 1) * V[i] + (u ** 3 - 2 * u * u + u) * h * M[i] + (3 * u * u - 2 * u ** 3) * V[i + 1] + (u ** 3 - u * u) * h * M[i + 1]; return tuple(v[:3]), tuple(v[3:6]), float(v[6])


def traslado(sede, i, j, u):
    """La cámara viaja de la mesa i a la j (desde 0), de u = 0 a 1: sale de la toma "general" del motor, sube por encima de las cabezas y baja en la "general" de la otra. Las mesas no se mueven."""
    xy = {"club": OCHO, "plaza": RONDA, "teatro": ARCO, "estadio": [(-2.2, 0.0), (2.2, 0.0)]}[sede]; (p, a, l) = T.CAMS["general"]; A, B = Vector((*xy[i], 0)), Vector((*xy[j], 0)); s = u * u * u * (u * (6 * u - 15) + 10); f = math.sin(math.pi * s); c = A.lerp(B, s); h = f
    if sede == "plaza":          # la ronda tiene la copa y el mástil en el centro: si el viaje pasa cerca, la rodea
        d = (B - A).normalized(); O = Vector((0, 3.6 + 3.0, 0)); k = max(0.0, min((B - A).length, (O - A).dot(d))); q = A + d * k - O; e = 2.3 - q.length
        if e > 0: c += (q.normalized() if q.length > 0.05 else Vector((-d.y, d.x, 0))) * e * f
        h = f ** 0.6 * 1.12
    return tuple(c + Vector(p) + Vector((0, -0.35 * f, 1.30 * h))), tuple(c + Vector(a) + Vector((0, 0.15 * f, -0.10 * f))), l + (26 - l) * f


_luz0 = {}
def _prender(k, u):
    """Sube o baja (0 a 1) todas las luces y materiales que emiten cuyo nombre empieza con k."""
    for l in bpy.data.lights:
        if l.name.startswith(k): l.energy = _luz0.setdefault("L" + l.name, l.energy) * u
    for m in bpy.data.materials:
        if m.name.startswith(k) and m.node_tree: e = ent(m.node_tree.nodes["Principled BSDF"], "Emission Strength"); e.default_value = _luz0.setdefault("M" + m.name, e.default_value) * u


def momento(sede, t):
    """Lo que se va a recordar de cada sede (dossier): el sol que cruza, las lamparitas que se prenden, el telón, el apagón, las torres."""
    sua = lambda a, b: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (t - a) / (b - a))))
    if sede == "club": o = bpy.data.objects["sol"]; a = Vector((9.4, 5.2 - 5.4 * sua(-2, 11), 0.6)); o.rotation_euler = (a - Vector((0, 0, 5))).to_track_quat("-Z", "Y").to_euler()
    if sede == "teatro":          # el telón se abre
        u = sua(0.6, 3.4) if t < 90 else 1
        for l, s in (("i", -1), ("d", 1)): o = bpy.data.objects["telon_fondo_" + l]; o.scale.x = 1 - 0.86 * u; o.location.x = s * (4.3 + 0.86 * u * 4.35)
    if sede == "estadio":          # apagón, y dos focos que caen a la vez
        n = 1 - sua(0.8, 1.1) * (1 - sua(1.9, 2.0)); f = 1 - sua(0.8, 1.1) + sua(1.9, 2.0) if t < 1.9 else 1.0
        for k in ("l_mesa", "l_cara", "copa_l", "charco"): _prender(k, 0.0 if 1.0 < t < 1.9 else (f if t >= 1.9 else 0.25 * n))
        for k in ("led_", "contra_c", "tribuna_l", "trib_f", "lente_c", "cartel"): _prender(k, 0.03 + 0.97 * (n if t < 1.5 else sua(2.3, 3.2)))
        for m in bpy.data.materials:
            if m.name.startswith("haz"): m.node_tree.nodes["haz"].inputs[1].default_value = n if t < 1.5 else sua(1.9, 2.6)
    if sede == "cancha":          # las torres se apagan una por una
        import hinchada; hinchada.mover(t, max(0.35, sua(7.7, 8.1)))          # lluvia de papelitos cuando queda prendida la mesa
        for k, a in enumerate((6.0, 6.5, 7.0, 7.5)):
            u = 1 - sua(a, a + 0.12); _prender(f"torre{k}", u); h = bpy.data.materials[f"halo{k}"].node_tree.nodes["halo"]; h.inputs[1].default_value = 0.8 * u
        _prender("cartel", 1 - 0.75 * sua(7.5, 7.9))
    if sede == "plaza":
        u = 0.02 + 0.98 * sua(1.25, 1.55); v = 0.05 + 0.95 * sua(1.25, 1.75)
        _prender("foquito", u); [_prender(k, v) for k in ("carpa", "borde", "charco", "l_mesa", "l_cara", "copa_l", "frente", "l_puesto")]


def controlar_gente(sede):
    """Mira la escena ya armada: quién quedó sentado de verdad y si cada jugador tiene su botella y su vaso. Si algo no va, no se renderiza."""
    g = [P.k[2:] for P, *_ in S0.GENTE]; it = iter(g); QJ.controlar(sede, [(next(it), next(it)) if m[0] else (None, None) for m in SENTADOS], [P.k[2:] for P, _ in MIRONES] if sede == "cancha" else ())
    for i in range(len(SENTADOS)):
        q = [h.name.split(".")[0] for h in bpy.data.objects[f"mesa_{i}"].children_recursive]
        if (q.count("botella"), q.count("vaso")) != (2, 4): raise SystemExit(f"{sede}, mesa {i + 1}: {q.count('botella')} botellas y {q.count('vaso') // 2} vasos. No se renderiza.")


def preparar(sede):
    bpy.ops.wm.read_factory_settings(use_empty=True); SEDES[sede](); controlar_gente(sede); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; W = int(os.environ.get("ANCHO", 1280)); r.resolution_x, r.resolution_y = W, W * 9 // 16
    c = sc.cycles; c.samples = int(os.environ.get("MUESTRAS", 14)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_quality = os.environ.get("LIMPIEZA", "HIGH"); c.denoising_prefilter = "FAST" if os.environ.get("LIMPIEZA") else "ACCURATE"; c.max_bounces = 5; c.transparent_max_bounces = 16; c.seed = 7; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
    if os.environ.get("RAPIDO"): c.max_bounces = 3; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 2; c.transparent_max_bounces = 8; c.adaptive_threshold = 0.12; c.adaptive_min_samples = 4; c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = EXPO.get(sede, 0.3); r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95


def poner_cam(p, a, lente, foco=None):
    c = bpy.data.objects.get("cam_sede")
    if not c: c = bpy.data.objects.new("cam_sede", bpy.data.cameras.new("cam_sede")); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera = c; c.data.clip_end = 900
    p, a = Vector(p), Vector(a); c.location = p; c.rotation_euler = (a - p).to_track_quat("-Z", "Y").to_euler(); c.data.lens = lente; c.data.dof.use_dof = foco is not None
    if foco is not None: c.data.dof.focus_distance = (a - p).length; c.data.dof.aperture_fstop = foco


def main():
    modo, sede = sys.argv[1:3]; t0 = time.time(); preparar(sede); print("armado", round(time.time() - t0, 1), flush=True)
    if modo == "cuadro":
        for cam, t, sal in zip(*[iter(sys.argv[3:])] * 3):
            if cam in CAMS[sede]: p, a, l = CAMS[sede][cam]
            else: v = [float(x) for x in cam.split(",")]; p, a, l = v[:3], v[3:6], v[6]
            posar(float(t), p); momento(sede, 6.0); poner_cam(p, a, l, 5.6 if cam == "cerca" else None); bpy.context.scene.render.filepath = os.path.abspath(sal); t1 = time.time(); bpy.ops.render.render(write_still=True); print(cam, "render", round(time.time() - t1, 1), flush=True)

    elif modo == "traslado":          # python3 sedes.py traslado club 2 7 1.6 carpeta i/n   (de la mesa 2 a la 7 en 1,6 s)
        a, b, dur = int(sys.argv[3]) - 1, int(sys.argv[4]) - 1, float(sys.argv[5]); sal = os.path.abspath(sys.argv[6]); os.makedirs(sal, exist_ok=True); i, n = map(int, (sys.argv[7] if len(sys.argv) > 7 else "0/1").split("/")); F = list(range(0, int(dur * FPSV) + 1, int(os.environ.get("SALTO", 1)))); F = F[i * len(F) // n:(i + 1) * len(F) // n]; momento(sede, 6.0)
        for f in F: p, q, l = traslado(sede, a, b, f / int(dur * FPSV)); posar(6 + f / FPSV, p); poner_cam(p, q, l); bpy.context.scene.render.filepath = f"{sal}/{f:05d}.jpg"; bpy.ops.render.render(write_still=True)

    elif modo == "paseo":
        sal = os.path.abspath(sys.argv[3]); os.makedirs(sal, exist_ok=True); i, n = map(int, sys.argv[4].split("/")); salto = int(os.environ.get("SALTO", 1)); F = list(range(0, int(PASEO[sede][-1][0] * FPSV), salto)); F = F[i * len(F) // n:(i + 1) * len(F) // n]; t1 = time.time()
        for f in F: t = f / FPSV; p, a, l = recorrido(sede, t); posar(t, p); momento(sede, t); poner_cam(p, a, l); sede == "cancha" and __import__("hinchada").despejar(bpy.context.scene.camera); bpy.context.scene.render.filepath = f"{sal}/{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
        print(len(F), "cuadros,", round((time.time() - t1) / max(1, len(F)), 2), "s por cuadro", flush=True)


if __name__ == "__main__": main()
