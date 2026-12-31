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
        while d.textlength(t, font=f) > W * (0.92 if an == "mm" else 0.98 - x) and s > 12: s -= 2; f = ImageFont.truetype(LETRA, s)
        d.text((x * W, y * H), t, font=f, fill=c, anchor=an, stroke_width=s // 95, stroke_fill=c)
    for x, y, R, c in emb: emblema(d, x * W, y * H, R * H, c)
    r = f"/tmp/cartel_{os.getpid()}_{_n[0]}.png"; im.save(r); return imagen(r, w, h, loc, giro, emis, incl, rug)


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


def modelos_publico(parado=False, brillo=1.0, ojos=True):
    """Espectadores: disco liso y cuerpo simple, más apagados y más chicos que los jugadores. Miran a -Y."""
    out = []; bl = mat("pub_ojo", (0.55 * brillo,) * 3, 0.6); ne = mat("pub_pup", (0.01,) * 3, 0.6); h = 0.62 if parado else 0.0
    for i, c in enumerate(COLORES):
        mc = mat("pub_c", tuple(v * 0.45 * brillo for v in c), 0.8); md = mat("pub_d", tuple(v * 0.80 * brillo for v in c), 0.7); zc = 0.72 + h; al = lambda p: (p[0], -p[2], p[1] + zc)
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


def publico(pts, mirar, rng, parado=False, brillo=1.0, ojos=True, lleno=0.93, nombre="publico"):
    """pts = [(x, y, z)]; mirar = (x, y) o función(p) -> (x, y)."""
    P = np.array(pts, float); P = P[rng.random(len(P)) < lleno]; n = len(P); P[:, :2] += rng.normal(0, 0.035, (n, 2)); M = np.array([mirar(p) if callable(mirar) else mirar for p in P]); d = M - P[:, :2]
    g = np.zeros((n, 3)); g[:, 2] = np.arctan2(d[:, 0], -d[:, 1]) + rng.normal(0, 0.16, n); mo = modelos_publico(parado, brillo, ojos); return copias(nombre, P, g, rng.uniform(0.92, 1.10, n), mo, rng.integers(0, len(mo), n))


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
    """Botella de agua sin marca, dos vasos y un mazo. Nada de Fernet ni gaseosa (31/12)."""
    g = vacio("agua_modelo"); pet = mat("pet", (0.86, 0.95, 1.0), 0.04, trans=1.0, alfa=0.30); aq = mat("agua_b", (0.62, 0.84, 0.95), 0.03, trans=0.9, alfa=0.45); ta = mat("tapa_agua", (0.05, 0.28, 0.70), 0.4); et = mat("faja", (0.30, 0.62, 0.90), 0.5); vi = mat("vidrio_v", (1, 1, 1), 0.02, trans=1.0, alfa=0.28)
    b = vacio("botella", (-0.17, 0.52, TAPA), g); pf = [(0.028, 0), (0.037, 0.006), (0.038, 0.05), (0.0355, 0.075), (0.038, 0.10), (0.038, 0.185), (0.034, 0.215), (0.018, 0.255), (0.0135, 0.270), (0.0135, 0.290)]
    torno("pet", pf, pet, padre=b, n=32); torno("agua", [(max(0.004, r - 0.003), z + 0.002) for r, z in pf[:7]], aq, padre=b, n=28); torno("tapa", [(0.0165, 0.274), (0.0165, 0.297), (0.013, 0.300)], ta, padre=b, n=20); torno("faja", [(0.0388, 0.108), (0.0388, 0.170)], et, padre=b, n=32, tapas=False)
    for x, y, h in ((-0.33, 0.45, 0.080), (0.33, 0.47, 0.062)):
        v = vacio("vaso", (x, y, TAPA), g); rr = lambda z: 0.028 + 0.007 * z / 0.115; torno("vaso", [(0.017, 0), (0.028, 0), (0.035, 0.115), (0.0328, 0.115), (rr(0.010) - 0.0025, 0.010), (0.002, 0.010)], vi, padre=v, n=28, tapas=False); torno("agua", [(0.002, 0.0105), (rr(0.0105) - 0.003, 0.0105), (rr(h) - 0.003, h)], aq, padre=v, n=24)
    caja("mazo", (T.CW, T.CH, 0.028), (-0.33, -0.50, TAPA + 0.0145), mat("canto_mazo", (0.86, 0.84, 0.78), 0.6), 0.002, g).rotation_euler = (0, 0, 0.15); c = T.carta("dorso"); c.parent = g; c.location = (-0.33, -0.50, TAPA + 0.0295); c.rotation_euler = (math.pi, 0, 0.15); return g


def numero(n, xy, fondo=(14, 40, 92), tinta=(255, 255, 255)):
    """Cartelito parado sobre la mesa con su número."""
    x, y = xy[0] + 0.12, xy[1] + 0.56; o = cartel(0.26, 0.15, (x, y, TAPA + 0.082), [(f"MESA {n}", 0.5, 0.48, 0.62, tinta)], fondo, 0, 0.12, incl=math.radians(-12), ppm=900)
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


def sentar(mesas, estilo_mesa, estilo_silla=None, luz_mesa=(78, 26), color=(1.0, 0.93, 0.82), cartelito=None, alto=3.6, semilla=77, numeros=True):
    """Las mesas con sus dos jugadores. mesas = [(uno, dos, (x, y))]. Cada mesa queda fija en su lugar."""
    import escena1v1 as E
    from animar import Actor
    rng = np.random.default_rng(semilla); Z = S0.fichas(); Z.FUENTE = LETRA          # 31/12 (Valentín): "toda la misma letra en todo", también el nombre en la cara
    for f_ in Z.FICHAS.values(): f_["tam"] = min(0.150, 0.74 / max(5, len(f_["nombre"])) * 1.55) if not f_.get("vt") else f_["tam"]; f_["vt"] = True
    S0.GENTE.clear(); lento, Z.Personaje._cil = Z.Personaje._cil, S0.cil_rapido; T._mat.clear()
    ag = agua(); si = sillas_modelo(estilo_silla); modelos = [estilo_mesa, ag, *si.values()]
    for i, (uno, dos, xy) in enumerate(mesas):
        g = vacio(f"mesa_{i}", (*xy, 0)); clonar(estilo_mesa, g); clonar(ag, g); [clonar(s, g) for s in si.values()]
        if numeros: numero(i + 1, xy, *(cartelito or ()))
        mazo = ["1e", "1b", "7e", "7o", "3e", "3b", "2o", "2c", "12e", "11b", "10o", "6c", "5e", "4b", "3o", "12c", "2e", "7c", "11o", "1c"]; rng.shuffle(mazo); tir = int(rng.integers(0, 4))
        for lado, k in (("claude", uno), ("gpt", dos)):
            loc = (xy[0] + T.LADO[lado] * T.R, xy[1], 0); P = Z.Personaje("m_" + k, loc, T.YAW[lado]); A = Actor(k, 11 + 7 * i + (lado == "gpt"), 30.0); raiz = Matrix.Translation(loc) @ Matrix.Rotation(T.YAW[lado], 4, "Z"); n = max(1, 3 - (tir + (lado == "gpt")) // 2)
            for j in range(n): o = T.carta(str(mazo.pop())); q, r = E.pose_abanico(j, n); o.rotation_mode = "QUATERNION"; o.location = raiz @ q; o.rotation_quaternion = raiz.to_quaternion() @ r
            for j in range(3 - n): o = T.carta(str(mazo.pop())); q, y = T.lugar_jugada(lado, j); o.location = q + Vector((*xy, 0)); o.rotation_euler = (0, 0, y)
            r = np.random.default_rng(50 + 13 * i + (lado == "gpt")); t = r.uniform(0.2, 1.0); A.hab = []; u = 0
            while t < 27: A.mirar(t, ("rival", "cartas", "mesa", "rival")[(u + i + (lado == "gpt")) % 4]); A.gesto(t, ceja=r.uniform(0, 0.6), sonrisa=r.choice([-0.3, 0.15, 0.45, 0.8]), incl=r.uniform(1, 6)); t += r.uniform(1.3, 2.6); u += 1
            t = r.uniform(0.3, 3.0)
            while t < 27: d = r.uniform(0.7, 1.5); A.hab.append((t, d)); t += d + r.uniform(2.5, 5)
            S0.GENTE.append((P, A, T.LADO[lado], lado))
        x, y = xy; e1, e2 = luz_mesa; luz("l_mesa", "AREA", (x, y - 0.4, alto), e1, color, 1.0, a=(x, y, 0.9)); luz("l_cara", "AREA", (x, y - 2.4, 2.6), e2, (1.0, 0.95, 0.90), 1.4, a=(x, y, 1.2))
    for m in modelos: m.location.z -= 60; m.hide_render = True
    Z.Personaje._cil = lento; S0.posar_gente(0.5)


def posar(t, cam=None):
    """Un instante de todas las mesas. Con cam, cada uno abre la cara hacia la cámara, sin dejar de jugar."""
    for P, A, s, lado in S0.GENTE:
        d = A.pose(t % 26); d["abre"] = s * 40
        if cam is not None:
            p = P.raiz.location; f = math.degrees(math.atan2(cam[1] - p.y, cam[0] - p.x) - (0 if s < 0 else math.pi)); f = (f + 180) % 360 - 180; d["abre"] = max(-74, min(74, f * 0.86)) if abs(f) < 150 else math.copysign(40, f)
        for a, l in A.hab:
            if a <= t % 26 < a + l: d["boca"] = (0.25 + 0.55 * abs(math.sin(t * 11)), 1, 0.1, 0)
        P.posar(d)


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


def control(x, y, z=0.0, giro=0.0):
    """Mesa de control: tres oficiales, tanteador y reloj."""
    g = vacio("control", (x, y, z)); g.rotation_euler = (0, 0, giro); az = mat("mantel_az", (0.010, 0.024, 0.090), 0.85, tela=0.4); go = mat("fil_c", (0.95, 0.60, 0.12), 0.4, metal=0.5); caja("mc", (3.0, 0.70, 0.76), (0, 0, 0.38), az, 0.01, g); caja("mf", (3.02, 0.72, 0.025), (0, 0, 0.765), go, 0.004, g)
    o = cartel(2.7, 0.44, (0, -0.356, 0.42), [("MESA DE CONTROL", 0.56, 0.47, 0.80, (255, 255, 255))], NOCHE, emb=[(0.09, 0.5, 0.42, DOR)]); o.parent = g
    ne = mat("carcasa", (0.02, 0.02, 0.025), 0.4); caja("tant", (0.62, 0.10, 0.26), (1.05, 0.02, 0.91), ne, 0.01, g); o = cartel(0.56, 0.20, (1.05, -0.034, 0.91), [("17:32", 0.5, 0.45, 1.05, (255, 90, 60))], (12, 6, 6), emis=1.2); o.parent = g
    for i in (-1, 0): caja("papeles", (0.21, 0.29, 0.012), (i * 0.95, -0.06, 0.785), mat("papel_c", (0.80, 0.80, 0.76), 0.8), 0.001, g)
    c, s = math.cos(giro), math.sin(giro); oficiales([(x + c * u - s * 0.60, y + s * u + c * 0.60, z + 0.42, giro, True) for u in (-1.0, 0.0, 1.0)]); return g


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
def fecha(n): return [(p["uno"], p["dos"]) for g in "ABCD" for p in GR["partidos"] if p["fecha"] == n and p["id"].split("_")[1][0] == g]


# ================================================================ 1. FECHA 2: EL CLUB DEL BARRIO
def club():
    rng = np.random.default_rng(5); X, Y0, Y1, H, HP = 9.6, -8.5, 11.0, 5.2, 7.2
    S0.mundo((0.62, 0.72, 0.90), 0.42)
    ver = mat("pared_verde", (0.045, 0.190, 0.130), 0.45, capa=0.25, bump=(9, 0.25)); cre = mat("pared_crema", (0.62, 0.53, 0.36), 0.8, bump=(9, 0.35)); fil = mat("filete", (0.55, 0.36, 0.08), 0.5); mad = madera("tablon_club", (0.16, 0.085, 0.036), (0.28, 0.160, 0.070), (0.42, 0.26, 0.125), (0.5, 6, 6), 0.45, 0.25, 9)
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
    ys = [Y0 + 0.9 + 2.6 * i for i in range(8)]; vi = mat("vidrio_claro", (0.8, 0.9, 1.0), 0.3, emis=((0.80, 0.90, 1.0), 2.2)); fe = mat("marco_vent", (0.10, 0.12, 0.12), 0.5, metal=0.4)
    for s in (-1, 1):
        cuad("zocalo", [(s * X, Y0, 0), (s * X, Y1, 0), (s * X, Y1, 2.1), (s * X, Y0, 2.1)], ver); caja("filete", (0.05, Y1 - Y0, 0.09), (s * (X - 0.02), (Y0 + Y1) / 2, 2.12), fil, 0.01); cuad("pared", [(s * X, Y0, 2.1), (s * X, Y1, 2.1), (s * X, Y1, 3.0), (s * X, Y0, 3.0)], cre); cuad("pared", [(s * X, Y0, 4.7), (s * X, Y1, 4.7), (s * X, Y1, H), (s * X, Y0, H)], cre)
        for i, y in enumerate(ys):
            y1 = ys[i + 1] if i < 7 else Y1; w = 1.75; cuad("pared", [(s * X, y + w, 3.0), (s * X, y1, 3.0), (s * X, y1, 4.7), (s * X, y + w, 4.7)], cre)
            if i == 0: cuad("pared", [(s * X, Y0, 3.0), (s * X, y, 3.0), (s * X, y, 4.7), (s * X, Y0, 4.7)], cre)
            for q in (0, w / 3, 2 * w / 3, w): caja("m", (0.06, 0.045, 1.7), (s * X, y + q, 3.85), fe, 0.004)
            for z in (3.0, 3.85, 4.7): caja("m", (0.06, w, 0.045), (s * X, y + w / 2, z), fe, 0.004)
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
    EW, EH = 7.6, 3.9; bor = mat("telon_bordo", (0.30, 0.012, 0.030), 0.75, tela=0.6); caja("escenario", (EW + 0.7, 2.2, 0.75), (0, Y1 - 1.1, 0.375), mad, 0.01); telon(EW, EH - 0.75, (0, Y1 - 0.35, 0.75), bor, 0, 20)
    for s in (-1, 1): telon(1.25, EH - 0.70, (s * (EW / 2 - 0.45), Y1 - 1.75, 0.75), bor, 0, 5, 0.09, abre=s * 0.55); caja("columna", (0.30, 0.34, EH + 0.55), (s * (EW / 2 + 0.24), Y1 - 1.95, (EH + 0.55) / 2), cre, 0.02)
    telon(EW, 0.55, (0, Y1 - 1.80, EH - 0.52), bor, 0, 24, 0.05); caja("dintel", (EW + 0.80, 0.34, 0.95), (0, Y1 - 1.95, EH + 0.45), cre, 0.02)
    cartel(EW + 0.2, 0.90, (0, Y1 - 2.135, EH + 0.45), [("MUNDIAL DE TRUCO", 0.5, 0.46, 1.02, DOR)], NOCHE, emis=0.45, borde=DOR, emb=[(0.075, 0.5, 0.36, DOR), (0.925, 0.5, 0.36, DOR)]); antes = set(bpy.data.objects); S0.copa(0, Y1 - 1.35)
    for o in set(bpy.data.objects) - antes:
        if o.parent is None: o.location.z = 0.75
    for x in (-2.35, 2.35): cartel(1.15, 1.75, (x, Y1 - 0.75, 1.95), [("FECHA", 0.5, 0.36, 0.25, (255, 255, 255)), ("2", 0.5, 0.68, 0.64, (255, 214, 90))], NOCHE, emis=0.25, borde=DOR, emb=[(0.5, 0.16, 0.10, DOR)])
    cartel(EW + 0.6, 0.66, (0, Y1 - 2.212, 0.375), [], NOCHE, emis=0.08, borde=DOR, emb=[(q, 0.5, 0.36, DOR) for q in (0.08, 0.22, 0.36, 0.5, 0.64, 0.78, 0.92)])
    luz("candileja", "AREA", (0, Y1 - 2.6, 3.4), 90, (1.0, 0.86, 0.62), 1.6, a=(0, Y1 - 0.8, 1.7))
    # el nombre del club y la pizarra con los partidos
    cartel(3.0, 0.62, (-6.95, Y1 - 0.03, 3.15), [("CLUB EL SIETE BRAVO", 0.5, 0.46, 0.95, (18, 70, 50))], (226, 214, 176)); L_ = [("PARTIDOS DE HOY", 0.5, 0.09, 0.125, (255, 236, 150))]
    for i, (a, b_) in enumerate(fecha(2)): L_.append((f"{i + 1}  {IAS[a]['nombre']} - {IAS[b_]['nombre']}", 0.06, 0.215 + i * 0.098, 0.105, (235, 240, 236), "lm"))
    caja("marco_piz", (2.95, 0.05, 2.35), (6.95, Y1 - 0.05, 3.35), mad, 0.01); cartel(2.80, 2.20, (6.95, Y1 - 0.09, 3.35), L_, (22, 46, 38), emis=0.10)
    # buffet en el rincón: mostrador, estantes y sifones
    caja("mostrador", (3.0, 0.65, 1.05), (-6.95, Y1 - 1.35, 0.525), mad, 0.01); caja("tapa_m", (3.15, 0.80, 0.05), (-6.95, Y1 - 1.35, 1.07), cre, 0.01); cartel(1.9, 0.5, (-6.95, Y1 - 1.69, 0.60), [("BUFFET", 0.5, 0.46, 1.0, (255, 255, 255))], (150, 34, 30)); bo = [mat("bot", c, 0.1, trans=0.5) for c in ((0.10, 0.30, 0.55), (0.55, 0.62, 0.65), (0.12, 0.36, 0.20))]
    for z in (1.55, 2.0): caja("estante", (2.8, 0.26, 0.035), (-6.95, Y1 - 0.16, z), mad, 0.004)
    for i in range(24): torno("bot", [(0.036, 0), (0.038, 0.15), (0.014, 0.22), (0.014, 0.27)], bo[i % 3], n=12).location = (-8.2 + 0.215 * (i % 12), Y1 - 0.16, 1.57 + 0.45 * (i // 12))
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
    publico(pts, lambda p: (p[0] * 0.2, p[1] + (2.2 - p[1]) * 0.35), rng, brillo=0.80)
    pts = [(-8.0 + 0.62 * i, Y1 - 2.35 - 0.1 * (i % 2), 0) for i in range(4)]; publico(pts, (-6.9, Y1), rng, parado=True, brillo=0.8, lleno=1.0, nombre="cola")
    # la pared de atrás: puerta doble, cartel de entrada y los campeones del club
    cuad("zocalo_a", [(-X, Y0 + 0.01, 0), (X, Y0 + 0.01, 0), (X, Y0 + 0.01, 2.1), (-X, Y0 + 0.01, 2.1)], ver); caja("filete", (2 * X, 0.05, 0.09), (0, Y0 + 0.03, 2.12), fil, 0.01)
    for q in (-0.72, 0.72): caja("puerta", (1.38, 0.07, 2.6), (q, Y0 + 0.05, 1.3), mad, 0.02); caja("vid_p", (0.7, 0.08, 0.9), (q, Y0 + 0.06, 1.75), vi, 0.01)
    cartel(6.6, 0.95, (0, Y0 + 0.05, 3.55), [("DEL CLUB AL MUNDIAL", 0.5, 0.46, 0.95, DOR)], NOCHE, math.pi, 0.25, borde=DOR); [cartel(1.5, 2.0, (q, Y0 + 0.05, 3.45), [("CAMPEÓN", 0.5, 0.40, 0.15, NOCHE), (n_, 0.5, 0.68, 0.34, NOCHE)], (236, 226, 196), math.pi, 0.1, borde=NOCHE, emb=[(0.5, 0.18, 0.11, NOCHE)]) for q, n_ in ((-5.4, "1978"), (5.4, "1994"))]
    # lo oficial: alfombra, cordones, banderas de grupo, fiscales y mesa de control
    alfombra(-0.50, 0.50, -7.6, Y1 - 2.35); cordon([((s * 6.95, -3.2), (s * 6.95, 8.1)) for s in (-1, 1)])
    for g, x, y in (("A", -7.75, 0.6), ("B", -7.75, 5.0), ("C", 7.75, 0.6), ("D", 7.75, 5.0)): tubo((x - 0.5, y + 0.02, 5.02), (x + 0.5, y + 0.02, 5.02), 0.015, fe, None, 6); bandera_grupo(g, (x, y, 3.95)); tubo((x, y + 0.02, 5.02), (x, y + 0.02, 5.7), 0.008, fe, None, 5)
    control(6.9, Y1 - 1.75); oficiales([(-6.45, 2.3, 0, 1.1, False), (6.45, 2.3, 0, -1.1, False)])
    # luz: sol de tarde que entra por los ventanales de la izquierda, y las campanas
    luz("sol", "SUN", (0, 0, 5), 11.0, (1.0, 0.68, 0.36), math.radians(0.8), a=(9.4, 2.6, 0.6)); luz("cielo_t", "AREA", (0, 1.5, 4.9), 150, (0.95, 0.95, 1.0), 9.0, a=(0, 1.5, 0)); luz("frente", "AREA", (0, -7.2, 3.8), 110, (1.0, 0.93, 0.85), 5.0, a=(0, 2.0, 1.0)); luz("fondo", "AREA", (0, 6.6, 4.6), 130, (1.0, 0.92, 0.82), 5.0, a=(0, Y1, 2.4))
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(2), OCHO)], pano((0.018, 0.150, 0.070), madera("marco_club", (0.10, 0.048, 0.02), (0.20, 0.10, 0.044), (0.31, 0.17, 0.08), (5, 5, 1), 0.4, 0.3, 9)), None, (60, 24), alto=3.3)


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
    o = cartel(2.9, 0.56, (0, -0.98, 2.78), [(nombre, 0.5, 0.46, 0.95, (255, 255, 255))], NOCHE, emis=0.9, borde=DOR); o.parent = g; malla("fondo_p", [(-1.55, 1.25, 0), (1.55, 1.25, 0), (1.55, 1.25, 3.0), (-1.55, 1.25, 3.0)], [(0, 1, 2, 3)], to[1], False, g); luz("l_puesto", "AREA", (0, 0.1, 2.5), 45, (1.0, 0.68, 0.36), 0.8, a=(0, 0.2, 0), padre=g)


def arbol(x, y, alto, rng, hj, tr):
    tubo((x, y, 0), (x + 0.15, y, alto * 0.55), 0.17, tr, 0.11, 10)
    cs = [(x + rng.normal(0, alto * 0.13), y + rng.normal(0, alto * 0.13), alto * (0.62 + 0.10 * k)) for k in range(4)]
    for c in cs: tubo((x + 0.1, y, alto * 0.45), c, 0.07, tr, 0.03, 6)
    return cs, [alto * 0.24, alto * 0.25, alto * 0.21, alto * 0.16]


def plaza():
    rng = np.random.default_rng(9); sd = lugares.cielo("noche", -0.46, dict(alto=0.40, halo=[(0.0, (0, 0, 0)), (0.93, (0, 0, 0)), (0.995, (0.020, 0.028, 0.045)), (0.99962, (0.06, 0.075, 0.10)), (0.99968, (0.95, 0.94, 0.84))])); bpy.context.scene.world.node_tree.nodes["Background"].inputs[1].default_value = 1.6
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
    tr = []; po = [(10.9 * math.cos(math.radians(11.25 + 22.5 * k)), 3.4 + 10.4 * math.sin(math.radians(11.25 + 22.5 * k))) for k in range(16)]
    for k, (x, y) in enumerate(po):
        tubo((x, y, 0), (x, y, 4.15), 0.05, hi, 0.04, 10); torno("base_p", [(0.16, 0), (0.15, 0.10), (0.06, 0.18)], hi, n=16).location = (x, y, 0); tr.append(((0, 4.05, 6.9), (x, y, 4.1), 0.85)); a, c = po[k], po[(k + 1) % 16]
        if k != 11: tr.append(((*a, 4.1), (*c, 4.1), 0.45))
    lamparitas(tr, rng); al_ = [(k, g) for k, g in ((9, "A"), (7, "B"), (0, "C"), (14, "D"))]
    for k, g in al_: x, y = po[k]; tubo((x - 0.5, y - 0.06, 3.95), (x + 0.5, y - 0.06, 3.95), 0.014, hi, None, 6); bandera_grupo(g, (x, y - 0.09, 2.88), emis=0.35)
    # arco de entrada, alfombra, cordón, control y fiscales
    for s in (-1, 1): caja("pilar", (0.42, 0.42, 4.75), (s * 3.9, 13.6, 2.37), mat("pilar_az", (0.010, 0.026, 0.10), 0.6), 0.02); caja("tapa_p", (0.52, 0.52, 0.10), (s * 3.9, 13.6, 4.78), fo, 0.02)
    caja("viga", (7.9, 0.30, 1.05), (0, 13.6, 4.05), mat("viga_az", (0.010, 0.026, 0.10), 0.6), 0.02); cartel(7.6, 0.98, (0, 13.43, 4.05), [("MUNDIAL DE TRUCO", 0.5, 0.46, 0.98, DOR)], NOCHE, emis=1.1, borde=DOR, emb=[(0.075, 0.5, 0.36, DOR), (0.925, 0.5, 0.36, DOR)]); cartel(2.3, 0.62, (0, 13.42, 3.15), [("FECHA 3", 0.5, 0.46, 0.95, (255, 255, 255))], NOCHE, emis=0.9, borde=DOR)
    alfombra(-0.5, 0.5, -8.5, 1.62); alfombra(-0.5, 0.5, 5.18, 13.6); El = lambda a, q: (8.35 * q * math.cos(math.radians(a)), 3.4 + 7.95 * q * math.sin(math.radians(a))); an = np.linspace(-60, 82, 14); cordon([(El(an[i], 1), El(an[i + 1], 1)) for i in range(13)] + [(El(180 - an[i], 1), El(180 - an[i + 1], 1)) for i in range(13)], paso=2.4)
    control(4.35, 8.75); oficiales([(-2.75, 3.4, 0, 1.2, False), (2.75, 3.4, 0, -1.2, False)])
    pts = [(*El(a, 1.075 + 0.075 * f), 0.0) for f in range(3) for a in np.arange(-58 + 2 * (f % 2), 239, 4.0) if not 82 < a < 98]; publico(pts, (0, 3.4), rng, parado=True, brillo=1.05, lleno=0.97)
    # puestos, árboles, iglesia y casas
    for a, n, c in ((14, "EMPANADAS", (0.10, 0.36, 0.70)), (38, "CHORIPÁN", (0.62, 0.07, 0.05)), (61, "LIMONADA", (0.70, 0.46, 0.05)), (119, "TORTAS FRITAS", (0.10, 0.36, 0.70)), (142, "CHOCLOS", (0.12, 0.40, 0.16)), (166, "CHORIPÁN", (0.62, 0.07, 0.05))): x, y = 13.4 * math.cos(math.radians(a)), 3.4 + 12.4 * math.sin(math.radians(a)); puesto(x, y, math.atan2(-(x * 0.55), 0 + (y + 8)) , n, c, rng)
    hj = mat_hoja("hoja_pl", (0.030, 0.075, 0.020), (0.085, 0.14, 0.035), 0.45); tro = madera("tronco_pl", (0.08, 0.06, 0.045), (0.16, 0.12, 0.09), (0.26, 0.2, 0.15), (3, 3, 0.5), 0.95, 0, 6); cs, rs = [], []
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
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(3), RONDA)], pano((0.012, 0.055, 0.210), madera("marco_pl", (0.22, 0.13, 0.06), (0.36, 0.23, 0.12), (0.50, 0.35, 0.20), (5, 5, 1), 0.45, 0.2, 9)), None, (58, 24), color=(1.0, 0.84, 0.64), alto=3.5)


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
    for a, e in ((x - 2.6, 260), (x + 2.6, 260), (tx, 330)): luz("l_ig", "AREA", (a, y - 3.0, 0.5), e, (1.0, 0.68, 0.36), 1.0, a=(a, y + 0.4, 7.0))


SEDES = {"club": club, "plaza": plaza}
# posición, a dónde mira, lente. "general", "cerca" (una mesa) y "camino" (entre dos mesas)
CAMS = {
    "club": {"general": ((0.0, -7.9, 3.15), (0.0, 3.2, 1.35), 22), "cerca": ((1.62, 1.15, 1.72), (1.60, 4.4, 1.10), 33), "camino": ((-3.35, -2.75, 1.85), (-0.7, 3.4, 1.10), 24), "copa": ((1.05, 10.55, 2.75), (-0.75, 2.0, 1.15), 21)},
    "plaza": {"general": ((0.0, -8.3, 4.0), (0.0, 5.0, 2.05), 21), "cerca": ((-2.10, -3.75, 1.80), (-1.85, -0.30, 1.16), 32), "camino": ((-4.7, -2.7, 1.85), (1.2, 4.6, 1.35), 23)},
}
EXPO = {"club": 0.15, "plaza": 0.35}
# recorrido de 10 segundos: (segundo, posición, mira, lente). Dos claves iguales seguidas = la cámara está parada en esa mesa.
PASEO = {
    "club": [(0, (0.0, -7.9, 3.15), (0.0, 3.4, 1.55), 22), (2.6, (0.0, -4.7, 2.15), (-0.7, 1.8, 1.25), 23), (4.4, (-1.05, -2.85, 1.80), (-1.55, 0.2, 1.10), 26), (6.2, (-1.15, -2.72, 1.76), (-1.58, 0.1, 1.09), 27), (7.7, (0.0, -0.7, 1.80), (1.0, 3.9, 1.16), 25), (9.2, (1.32, 1.42, 1.76), (1.60, 4.4, 1.14), 27), (10, (1.36, 1.48, 1.75), (1.60, 4.4, 1.14), 27)],
    "plaza": [(0, (0.0, -9.6, 7.6), (0.0, 4.2, 1.3), 20), (1.5, (0.0, -9.3, 7.0), (0.0, 4.2, 1.5), 20), (4.0, (-1.9, -4.7, 2.15), (-1.3, 1.6, 1.35), 23), (5.0, (-2.4, -3.35, 1.85), (-1.75, 0.0, 1.16), 26), (6.4, (-2.5, -3.25, 1.82), (-1.80, 0.0, 1.15), 27), (8.0, (-5.2, -1.9, 1.85), (-3.0, 2.2, 1.20), 25), (9.4, (-6.55, -0.95, 1.80), (-4.1, 2.2, 1.18), 25), (10, (-6.62, -0.88, 1.80), (-4.1, 2.25, 1.18), 25)],
}
FPSV = 60


def recorrido(sede, t):
    """Curva suave por las claves del paseo, sin pasarse en las frenadas."""
    K = PASEO[sede]; T_ = [k[0] for k in K]; V = np.array([[*k[1], *k[2], k[3]] for k in K], float); n = len(K); D = np.diff(V, axis=0) / np.diff(T_)[:, None]; M = np.zeros_like(V)
    for i in range(1, n - 1): a, b = D[i - 1], D[i]; ok = a * b > 0; M[i][ok] = 2 * a[ok] * b[ok] / (a[ok] + b[ok])
    i = min(n - 2, max(0, int(np.searchsorted(T_, t, "right")) - 1)); h = T_[i + 1] - T_[i]; u = min(1, max(0, (t - T_[i]) / h)); v = (2 * u ** 3 - 3 * u * u + 1) * V[i] + (u ** 3 - 2 * u * u + u) * h * M[i] + (3 * u * u - 2 * u ** 3) * V[i + 1] + (u ** 3 - u * u) * h * M[i + 1]; return tuple(v[:3]), tuple(v[3:6]), float(v[6])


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
    if sede == "plaza":
        u = 0.02 + 0.98 * sua(1.25, 1.55); v = 0.05 + 0.95 * sua(1.25, 1.75)
        _prender("foquito", u); [_prender(k, v) for k in ("carpa", "borde", "l_mesa", "l_cara", "copa_l", "frente", "l_puesto")]


def preparar(sede):
    bpy.ops.wm.read_factory_settings(use_empty=True); SEDES[sede](); sc = bpy.context.scene; r = sc.render; r.engine = "CYCLES"; W = int(os.environ.get("ANCHO", 1280)); r.resolution_x, r.resolution_y = W, W * 9 // 16
    c = sc.cycles; c.samples = int(os.environ.get("MUESTRAS", 14)); c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.max_bounces = 5; c.transparent_max_bounces = 16; c.seed = 7; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.04; c.caustics_reflective = c.caustics_refractive = False; r.use_persistent_data = True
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
            posar(float(t), p); momento(sede, 5.0); poner_cam(p, a, l, 5.6 if cam == "cerca" else None); bpy.context.scene.render.filepath = os.path.abspath(sal); t1 = time.time(); bpy.ops.render.render(write_still=True); print(cam, "render", round(time.time() - t1, 1), flush=True)

    elif modo == "paseo":
        sal = os.path.abspath(sys.argv[3]); os.makedirs(sal, exist_ok=True); i, n = map(int, sys.argv[4].split("/")); salto = int(os.environ.get("SALTO", 1)); F = list(range(0, int(PASEO[sede][-1][0] * FPSV), salto)); F = F[i * len(F) // n:(i + 1) * len(F) // n]; t1 = time.time()
        for f in F: t = f / FPSV; p, a, l = recorrido(sede, t); posar(t, p); momento(sede, t); poner_cam(p, a, l); bpy.context.scene.render.filepath = f"{sal}/{f:05d}.jpg"; bpy.ops.render.render(write_still=True)
        print(len(F), "cuadros,", round((time.time() - t1) / max(1, len(F)), 2), "s por cuadro", flush=True)


if __name__ == "__main__": main()
