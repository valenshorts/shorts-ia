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
def cartel(w, h, loc, lineas, fondo=(8, 16, 44), giro=0.0, emis=0.0, borde=None, incl=0.0, ppm=None, rug=0.6):
    """Un plano con texto. lineas = [(texto, x 0-1, y 0-1, alto en fracción de h, color[, ancla])]. Mira hacia -Y con giro 0."""
    from PIL import Image, ImageDraw, ImageFont
    _n[0] += 1; ppm = ppm or min(700, 2200 / w); W, H = int(w * ppm), int(h * ppm); im = Image.new("RGB", (W, H), fondo); d = ImageDraw.Draw(im)
    if borde: g = max(3, int(min(W, H) * 0.022)); d.rectangle((g * 2, g * 2, W - g * 2, H - g * 2), outline=borde, width=g)
    for ln in lineas:
        t, x, y, a, c = ln[:5]; an = ln[5] if len(ln) > 5 else "mm"; s = max(16, int(a * H)); f = ImageFont.truetype(LETRA, s)
        while d.textlength(t, font=f) > W * (0.92 if an == "mm" else 0.98 - x) and s > 12: s -= 2; f = ImageFont.truetype(LETRA, s)
        d.text((x * W, y * H), t, font=f, fill=c, anchor=an, stroke_width=max(1, s // 42), stroke_fill=c)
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
        pz = [(*_rev([(0.03, 0), (0.17, 0.0), (0.19, 0.28 + h), (0.15, 0.42 + h), (0.04, 0.47 + h)], 10), 0), (*_rev([(0.24, -0.03), (0.255, 0), (0.24, 0.03)], 18, al), 1)]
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
    rng = np.random.default_rng(semilla); Z = S0.fichas(); S0.GENTE.clear(); lento, Z.Personaje._cil = Z.Personaje._cil, S0.cil_rapido; T._mat.clear()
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
    cartel(EW - 0.3, 0.78, (0, Y1 - 2.135, EH + 0.45), [("MUNDIAL DE TRUCO", 0.5, 0.46, 1.02, (255, 214, 90))], (16, 58, 40), emis=0.25, borde=(255, 214, 90)); antes = set(bpy.data.objects); S0.copa(0, Y1 - 1.35)
    for o in set(bpy.data.objects) - antes:
        if o.parent is None: o.location.z = 0.75
    for x in (-2.35, 2.35): cartel(1.15, 1.75, (x, Y1 - 0.75, 1.95), [("FECHA", 0.5, 0.27, 0.27, (255, 255, 255)), ("2", 0.5, 0.66, 0.72, (255, 214, 90))], (18, 92, 168), emis=0.15, borde=(255, 255, 255))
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
    for i, y in enumerate((-4.6, -1.7, 1.3, 4.2, 7.0)): banderines((-X, y, 4.85), (X, y + 0.3, 4.85), 44, 0.55, bm)
    es = mat("campana", (0.02, 0.16, 0.10), 0.25, capa=0.6, metal=0.2); la = mat("lampara", (1, 1, 1), emis=((1.0, 0.86, 0.62), 14.0))
    for x, y in OCHO: tubo((x, y + 0.2, 3.62), (x, y + 0.2, 5.6), 0.010, fe, None, 6); torno("campana", [(0.05, 0.30), (0.09, 0.24), (0.30, 0.04), (0.33, 0.0), (0.30, 0.02), (0.05, 0.22)], es, n=32, tapas=False).location = (x, y + 0.2, 3.35); torno("foco", [(0.004, 0), (0.075, 0.01), (0.06, 0.10)], la, n=20).location = (x, y + 0.2, 3.39)
    # tablones a los dos costados
    pts = []
    for f in range(3):
        z = 0.42 * (f + 1)
        for s in (-1, 1):
            x = s * (7.55 + 0.68 * f); caja("tablon", (0.36, 11.4, 0.055), (x, 2.4, z), mad, 0.006); caja("contra", (0.03, 11.4, 0.20), (x + s * 0.26, 2.4, z - 0.16), mad, 0.006)
            for y in np.arange(-2.9, 8.0, 0.60): pts.append((x, y, z + 0.02))
            for y in np.arange(-3.0, 8.2, 2.25): caja("caballete", (0.08, 0.08, z), (x, y, z / 2), hi, 0.006)
    publico(pts, lambda p: (p[0] * 0.2, p[1] + (2.2 - p[1]) * 0.35), rng, brillo=1.15)
    pts = [(-8.0 + 0.62 * i, Y1 - 2.35 - 0.1 * (i % 2), 0) for i in range(4)]; publico(pts, (-6.9, Y1), rng, parado=True, brillo=1.1, lleno=1.0, nombre="cola")
    # luz: sol de tarde que entra por los ventanales de la izquierda, y las campanas
    luz("sol", "SUN", (0, 0, 5), 5.0, (1.0, 0.72, 0.42), math.radians(1.2), a=(5.6, 1.6, 0.0)); luz("cielo_t", "AREA", (0, 1.5, 4.9), 260, (0.95, 0.95, 1.0), 9.0, a=(0, 1.5, 0)); luz("frente", "AREA", (0, -7.2, 3.8), 160, (1.0, 0.93, 0.85), 5.0, a=(0, 2.0, 1.0)); luz("fondo", "AREA", (0, 6.6, 4.6), 130, (1.0, 0.92, 0.82), 5.0, a=(0, Y1, 2.4))
    sentar([(a, b_, xy) for (a, b_), xy in zip(fecha(2), OCHO)], pano((0.018, 0.150, 0.070), madera("marco_club", (0.10, 0.048, 0.02), (0.20, 0.10, 0.044), (0.31, 0.17, 0.08), (5, 5, 1), 0.4, 0.3, 9)), None, (60, 24), alto=3.3)


SEDES = {"club": club}
# posición, a dónde mira, lente. "general", "cerca" (una mesa) y "camino" (entre dos mesas)
CAMS = {
    "club": {"general": ((0.0, -7.9, 3.15), (0.0, 3.2, 1.35), 22), "cerca": ((1.62, 1.15, 1.72), (1.60, 4.4, 1.10), 33), "camino": ((-3.35, -2.75, 1.85), (-0.7, 3.4, 1.10), 24)},
}
EXPO = {"club": 0.15}
# recorrido: [(segundos, posición, mira, lente)], con frenada en cada mesa
PASEO = {}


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
            S0.posar_gente(float(t), 40); poner_cam(p, a, l, 5.6 if cam == "cerca" else None); bpy.context.scene.render.filepath = os.path.abspath(sal); t1 = time.time(); bpy.ops.render.render(write_still=True); print(cam, "render", round(time.time() - t1, 1), flush=True)


if __name__ == "__main__": main()
