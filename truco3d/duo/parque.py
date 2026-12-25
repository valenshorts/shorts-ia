"""El parque (25/12): plaza de ciudad en primavera, con jacarandás en flor, camino de polvo de ladrillo, laguito con puente
blanco, bancos, farolas de globo y edificios atrás. Mismas ayudas y mismas reglas que lugares.py: todo con semilla fija, y la
cámara siempre del lado de -Y."""
import math
from base import *
import lugares as L_
from lugares import copias, hojas_copa, luz, madera, mat_hoja, mata, ruido2, tubo

LAGO = (2.5, 21.5, 13.5, 0.62)         # centro x, centro y, radio, achatado
CIELO = {"dorada": dict(rampa=[(0.0, (0.74, 0.66, 0.56)), (0.05, (0.62, 0.66, 0.70)), (0.16, (0.34, 0.52, 0.74)), (0.40, (0.13, 0.31, 0.62)), (0.80, (0.05, 0.16, 0.45))],
                        halo=[(0.0, (0, 0, 0)), (0.80, (0, 0, 0)), (0.97, (0.22, 0.17, 0.10)), (1.0, (0.75, 0.62, 0.42))], nube=(1.05, 0.98, 0.90), alto=0.45),
         "ocaso": dict(rampa=[(0.0, (0.95, 0.46, 0.24)), (0.06, (0.90, 0.42, 0.30)), (0.15, (0.62, 0.34, 0.42)), (0.34, (0.25, 0.23, 0.46)), (0.80, (0.08, 0.11, 0.32))],
                       halo=[(0.0, (0, 0, 0)), (0.75, (0, 0, 0)), (0.97, (0.35, 0.14, 0.05)), (1.0, (0.90, 0.42, 0.16))], nube=(1.25, 0.48, 0.38), alto=0.05),
         "noche": dict(rampa=[(0.0, (0.110, 0.095, 0.120)), (0.07, (0.060, 0.070, 0.125)), (0.22, (0.022, 0.038, 0.095)), (0.75, (0.008, 0.015, 0.050))])}


def lago(x, y):
    return np.hypot(x - LAGO[0], (y - LAGO[1]) / LAGO[3]) / LAGO[2]


def camino(x, y):
    """Distancia al borde del polvo de ladrillo (negativa = adentro): sendero que cruza atrás y un claro bajo la mesa."""
    s = np.abs(y - 4.1 - 0.75 * np.sin(x * 0.30 + 0.4)) - 0.95
    c = np.hypot(x / 1.95, y / 1.55) * 1.6 - 1.6
    e = np.abs(x - 0.2) * 1.0 - 1.0 + 9.0 * ((y < 0) | (y > 4))
    return np.minimum(np.minimum(s, c), e) + 0.05 * ruido2(x * 2.2, y * 2.2, 4)


def altura(x, y):
    d = lago(x, y); h = 0.30 * (np.clip((d - 0.93) / 0.10, 0, 1) ** 1.3 - 1)
    lejos = np.clip((np.hypot(x, y) - 3.0) / 6.0, 0, 1)
    return h + lejos * (0.13 * ruido2(x * 0.22, y * 0.22, 3) + 0.05) * np.clip(d - 1.05, 0, 0.5) * 3 - 0.022 * (camino(x, y) < 0)


def z_(x, y): return float(altura(np.array(float(x)), np.array(float(y))))


def luces(hora):
    sd = L_.cielo(hora, -0.5, CIELO[hora])
    if hora == "ocaso":
        luz("sol", "SUN", (0, 0, 5), 1.9, (1.0, 0.50, 0.26), math.radians(5), a=(0.62, -0.72, 4.78))
        luz("relleno", "AREA", (-0.6, -3.4, 2.7), 92, (1.0, 0.84, 0.80), 2.6, a=(0, 0, 1.0))
        luz("relleno2", "AREA", (2.6, -2.2, 1.9), 22, (0.80, 0.80, 1.0), 1.6, a=(0, 0, 1.1))
        return sd
    if hora == "noche":           # luna de atrás y farolas cálidas; las caras, con un relleno casi neutro
        luz("luna", "SUN", (0, 0, 5), 0.45, (0.60, 0.72, 1.0), math.radians(1.5), a=(-0.70, -0.78, 4.45))
        luz("relleno", "AREA", (-0.6, -3.4, 2.7), 62, (0.88, 0.88, 1.0), 2.6, a=(0, 0, 1.0))
        luz("farola_mesa", "AREA", (-2.3, 2.4, 2.5), 60, (1.0, 0.70, 0.40), 0.5, a=(0.2, 0, 0.9))
        luz("calida", "AREA", (1.5, -1.2, 2.5), 34, (1.0, 0.72, 0.46), 0.8, a=(-0.3, 0, 1.0))
        return sd
    luz("sol", "SUN", (0, 0, 5), 6.8, (1.0, 0.80, 0.54), math.radians(2.2), a=(0.62, -0.72, 4.42))
    luz("relleno", "AREA", (-0.6, -3.4, 2.7), 105, (1.0, 0.95, 0.90), 2.6, a=(0, 0, 1.0))
    luz("relleno2", "AREA", (2.6, -2.2, 1.9), 30, (0.94, 0.96, 1.0), 1.6, a=(0, 0, 1.1))
    return sd


# ---------------------------------------------------------------- piezas
def jacaranda(xy, alto, rng, n, mt):
    x, y = xy; z = z_(x, y); co, flor, verde = mt; k = alto / 5.0
    pz = [capsula((0, 0, -0.1), (0.10 * k, 0.05, 1.55 * k), 0.20 * k, 0.135 * k, 14)]
    pz += [capsula((0, 0, 0.12), (0.42 * math.cos(a), 0.42 * math.sin(a), -0.08), 0.13 * k, 0.05, 8) for a in rng.uniform(0, 6.28, 5)]
    cs, rs = [], []
    for i in range(6):
        a = i * 1.047 + rng.normal(0, 0.2); r = rng.uniform(1.1, 1.75) * k; h = rng.uniform(3.0, 3.7) * k
        p = Vector((0.10 * k, 0.05, 1.45 * k)); q = Vector((math.cos(a) * r, math.sin(a) * r, h)); m = p.lerp(q, 0.5) + Vector((math.cos(a) * 0.18, math.sin(a) * 0.18, -0.12)) * k
        pz += [capsula(p, m, 0.095 * k, 0.065 * k, 9), capsula(m, q, 0.065 * k, 0.025 * k, 9)]
        cs += [(x + q.x, y + q.y, z + q.z + 0.15 * k), (x + q.x * 1.5, y + q.y * 1.5, z + q.z + 0.02 * k)]; rs += [0.85 * k, 0.72 * k]
    cs += [(x, y, z + 4.3 * k), (x + 0.6 * k, y - 0.3, z + 4.0 * k)]; rs += [1.05 * k, 0.9 * k]
    fundir("jac", pz, co, 0.035, 5).location = (x, y, z)
    hojas_copa("flores_jac", cs, rs, flor, n, 0.085 * k ** 0.5 * (1.7 if y > 25 else 1), rng); hojas_copa("hojas_jac", cs, [r * 0.9 for r in rs], verde, n // 7, 0.09 * k ** 0.5, rng)


def farola(xy, hora, alto, hi, vid):
    x, y = xy; z = z_(x, y)
    torno("pie", [(0.11, 0), (0.11, 0.05), (0.075, 0.09), (0.060, 0.32), (0.040, 0.38), (0.030, 0.45), (0.026, alto - 0.20), (0.050, alto - 0.18), (0.055, alto - 0.15), (0.075, alto - 0.12), (0.075, alto - 0.10)], hi, n=20).location = (x, y, z)
    esfera("globo", 0.135, (x, y, z + alto + 0.02), vid, nu=28, nv=18).visible_shadow = False       # si no, tapa su propia luz
    torno("copete", [(0.050, 0), (0.030, 0.03), (0.010, 0.07)], hi, n=16).location = (x, y, z + alto + 0.145)
    e = dict(dorada=0, ocaso=110, noche=180)[hora]
    if e:
        l = luz("luz_farola", "POINT", (x, y - 0.02, z + alto + 0.02), e, (1.0, 0.74, 0.44), 0.13)
        l.visible_camera = False


def banco(xy, giro, hi, md):
    g = vacio("banco", (*xy, z_(*xy))); g.rotation_euler = (0, 0, giro)
    for x in (-0.70, 0.70):
        curva("pata", [(x, -0.26, 0), (x, -0.22, 0.24), (x, -0.25, 0.43), (x, 0.12, 0.42), (x, 0.24, 0.90)], [0.020] * 5, hi, g, 2)
        curva("pata2", [(x, 0.28, 0), (x, 0.16, 0.22), (x, 0.12, 0.42)], [0.020] * 3, hi, g, 2)
        curva("brazo", [(x, 0.16, 0.64), (x, -0.10, 0.68), (x, -0.27, 0.62), (x, -0.25, 0.43)], [0.016] * 4, hi, g, 2)
    for i in range(5): tabla((0, -0.22 + 0.085 * i, 0.452), (1.62, 0.066, 0.028), 0, md, g)
    for i in range(4): tabla((0, 0.150 + 0.030 * i, 0.55 + 0.105 * i), (1.62, 0.024, 0.078), -0.28, md, g)


def tabla(c, t, inc, m, padre=None):
    a, b, h = [q / 2 for q in t]
    o = malla("tabla_b", [(sx * a, sy * b, sz * h) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m, False, padre)
    o.location = c; o.rotation_euler = (inc, 0, 0); v = o.modifiers.new("b", "BEVEL"); v.width = 0.006; v.segments = 2
    return o


def puente(x0, x1, y, m):
    """Puentecito blanco arqueado, de costado a la cámara."""
    n = 26; xs = np.linspace(x0, x1, n); f = lambda x: 0.15 + 1.15 * math.sin(math.pi * (x - x0) / (x1 - x0)) ** 0.9 if x0 < x < x1 else 0.15
    for a, b in zip(xs, xs[1:]):
        o = tabla(((a + b) / 2, y, (f(a) + f(b)) / 2), (math.hypot(b - a, f(b) - f(a)) * 1.02, 1.5, 0.12), 0, m); o.rotation_euler = (0, -math.atan2(f(b) - f(a), b - a), 0)
    for s in (-0.72, 0.72):
        for h, r in ((0.95, 0.050), (0.52, 0.026)): curva("baranda", [(x, y + s, f(x) + h) for x in xs], [r] * n, m, None, 2)
        for x in xs[::2]: tubo((x, y + s, f(x)), (x, y + s, f(x) + 1.02), 0.040, m, None, 8)
        for a, b in zip(xs[::2], xs[2::2]):
            tubo((a, y + s, f(a) + 0.08), (b, y + s, f(b) + 0.92), 0.018, m, None, 5); tubo((a, y + s, f(a) + 0.92), (b, y + s, f(b) + 0.08), 0.018, m, None, 5)


def ciudad(hora, rng, x0=-125.0, x1=125, giro=0, lejos=0):
    """Edificios atrás de los árboles. Cada ventana es un vidrio aparte; al caer el sol se prenden algunas."""
    col = [(0.66, 0.58, 0.48), (0.76, 0.69, 0.58), (0.55, 0.50, 0.46), (0.66, 0.46, 0.35), (0.80, 0.77, 0.70)]
    pared = [mat(f"pared{i}", c, 0.9, bump=(0.6, 0.3)) for i, c in enumerate(col)]
    vidrio = mat("vidrio_v", (0.07, 0.10, 0.14), 0.15); p = dict(dorada=0.0, ocaso=0.30, noche=0.42)[hora]; f = dict(dorada=0, ocaso=0.75, noche=0.65)[hora]
    luzv = [mat(f"ventana{i}", (0, 0, 0), emis=(c, f)) for i, c in enumerate(((1.0, 0.50, 0.16), (1.0, 0.66, 0.32), (0.70, 0.82, 1.0)))]
    V = {i: ([], []) for i in range(4)}; bal = ([], [])
    antes = set(bpy.data.objects); x = x0
    while x < x1:
        w = rng.uniform(8, 15); y = rng.uniform(92, 128) - lejos; h = rng.uniform(9, 19) * (1.7 if rng.random() < 0.2 else 1); c = x + w / 2
        tabla((c, y + 6, h / 2), (w, 12, h), 0, pared[rng.integers(5)]); tabla((c + rng.uniform(-2, 2), y + 6, h + 1.2), (3.2, 4, 2.6), 0, pared[rng.integers(5)])
        k = int(w // 2.5); a = w / k
        for j in range(int(h // 3.0)):
            for i in range(k):
                q = 0 if rng.random() > p else rng.integers(1, 4); vs, fs = V[int(q)]; X = x + (i + 0.5) * a; Z = 1.1 + j * 3.0; i0 = len(vs)
                vs += [(X - a * 0.29, y - 0.03, Z), (X + a * 0.29, y - 0.03, Z), (X + a * 0.29, y - 0.03, Z + 1.7), (X - a * 0.29, y - 0.03, Z + 1.7)]; fs.append((i0, i0 + 1, i0 + 2, i0 + 3))
        x += w + (rng.uniform(1, 8) if rng.random() < 0.35 else 0.05)
    for i, (vs, fs) in V.items():
        if fs: malla("ventanas", vs, fs, vidrio if i == 0 else luzv[i - 1], False)
    if giro:
        g = vacio("cuadra")
        for o in set(bpy.data.objects) - antes - {g}: o.parent = g
        g.rotation_euler = (0, 0, giro)


def pato(x, y, giro, bl, na):
    g = vacio("pato", (x, y, -0.09)); g.rotation_euler = (0, 0, giro)
    esfera("cuerpo", 0.17, (0, 0, 0.06), bl, (1.45, 0.85, 0.72), g); esfera("cola", 0.07, (-0.23, 0, 0.13), bl, (1.4, 0.7, 0.7), g)
    curva("cuello", [(0.15, 0, 0.08), (0.24, 0, 0.18), (0.20, 0, 0.30), (0.24, 0, 0.36)], [0.055, 0.042, 0.038, 0.04], bl, g, 3)
    esfera("cabeza", 0.062, (0.24, 0, 0.375), bl, (1.15, 0.9, 0.95), g); esfera("pico", 0.034, (0.325, 0, 0.36), na, (1.5, 0.8, 0.45), g)


# ---------------------------------------------------------------- EL PARQUE
def parque(hora, detalle=1.0):
    rng = np.random.default_rng(23); sd = luces(hora)
    # ---- suelo: césped y polvo de ladrillo en la misma malla, con el borde pintado por vértice
    m = bpy.data.materials.new("suelo"); nt = m.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    tc = N("ShaderNodeTexCoord"); at = N("ShaderNodeAttribute"); at.attribute_name = "camino"
    n1 = N("ShaderNodeTexNoise"); ent(n1, "Scale").default_value = 1.3; ent(n1, "Detail").default_value = 11; L(tc.outputs["Object"], ent(n1, "Vector"))
    lad = rampa(nt, [(0.30, (0.30, 0.105, 0.050)), (0.52, (0.44, 0.175, 0.085)), (0.70, (0.56, 0.27, 0.15))]); L(n1.outputs[0], lad.inputs[0])
    pas = rampa(nt, [(0.30, (0.035, 0.060, 0.014)), (0.70, (0.085, 0.120, 0.030))]); L(n1.outputs[0], pas.inputs[0])
    mx = N("ShaderNodeMix"); mx.data_type = "RGBA"; L(at.outputs["Fac"], ent(mx, "Factor_Float")); L(pas.outputs[0], ent(mx, "A_Color")); L(lad.outputs[0], ent(mx, "B_Color"))
    L([s for s in mx.outputs if s.identifier == "Result_Color"][0], ent(b, "Base Color")); ent(b, "Roughness").default_value = 0.95
    n2 = N("ShaderNodeTexNoise"); ent(n2, "Scale").default_value = 75; ent(n2, "Detail").default_value = 8; L(tc.outputs["Object"], ent(n2, "Vector"))
    bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.7; ent(bu, "Distance").default_value = 0.010; L(n2.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal"))
    ux = np.concatenate([np.linspace(-130, -12.2, 50), np.linspace(-12, 12, 320), np.linspace(12.2, 130, 50)]); uy = np.concatenate([np.linspace(-40, -6.2, 20), np.linspace(-6, 8, 190), np.linspace(8.15, 40, 120), np.linspace(41, 180, 40)])
    X, Y = np.meshgrid(ux, uy); nx = len(ux)
    o = malla("suelo", np.stack([X.ravel(), Y.ravel(), altura(X, Y).ravel()], 1), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(len(uy) - 1) for i in range(nx - 1)], m)
    a = o.data.attributes.new("camino", "FLOAT", "POINT"); a.data.foreach_set("value", np.clip(0.5 - camino(X, Y).ravel() / 0.10, 0, 1))
    # ---- laguito
    ag = bpy.data.materials.new("agua"); nt = ag.node_tree; b = nt.nodes["Principled BSDF"]; N, L = nt.nodes.new, nt.links.new
    ent(b, "Base Color").default_value = (0.014, 0.034, 0.028, 1); ent(b, "Roughness").default_value = 0.05; ent(b, "Specular IOR Level").default_value = 0.9
    tc = N("ShaderNodeTexCoord"); mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.8, 2.6, 1); L(tc.outputs["Object"], mp.inputs[0])
    on = N("ShaderNodeTexNoise"); on.noise_dimensions = "4D"; on.name = "olas"; ent(on, "Scale").default_value = 2.4; ent(on, "Detail").default_value = 4; L(mp.outputs[0], ent(on, "Vector"))
    bu = N("ShaderNodeBump"); ent(bu, "Strength").default_value = 0.16; ent(bu, "Distance").default_value = 0.05; L(on.outputs[0], ent(bu, "Height")); L(bu.outputs[0], ent(b, "Normal"))
    malla("agua", [(-14, 12, -0.07), (19, 12, -0.07), (19, 30, -0.07), (-14, 30, -0.07)], [(0, 1, 2, 3)], ag, False)
    # ---- césped cortado: miles de copias de pocas matas
    c1 = mat_hoja("cesped", (0.075, 0.150, 0.022), (0.17, 0.27, 0.050)); c2 = mat_hoja("cesped2", (0.12, 0.19, 0.035), (0.25, 0.31, 0.075))
    def sembrar(nom, n, x0, x1, y0, y1, objs, e0, e1, fil, acostado=0.10):
        x, y = rng.uniform(x0, x1, n), rng.uniform(y0, y1, n); ok = fil(x, y); x, y = x[ok], y[ok]; k = len(x)
        g = np.stack([rng.normal(0, acostado, k), rng.normal(0, acostado, k), rng.uniform(0, 6.28, k)], 1)
        return copias(nom, np.stack([x, y, altura(x, y) - 0.004], 1), g, rng.uniform(e0, e1, k) * (1 + 0.22 * ruido2(x * 0.9, y * 0.9, 8)), objs, rng.integers(0, len(objs), k))
    seco = lambda x, y: (camino(x, y) > 0.02) & (lago(x, y) > 1.06)
    cort = [mata(f"c{i}", c1 if i % 3 else c2, 40, 0.075, 0.0024, 0.075, rng) for i in range(5)]
    sembrar("cesped_cerca", int(95000 * detalle), -9, 9, -1.6, 9, cort, 0.7, 1.25, seco)
    med = [mata(f"d{i}", c1 if i % 3 else c2, 46, 0.13, 0.007, 0.24, rng) for i in range(4)]
    sembrar("cesped_medio", int(75000 * detalle), -36, 36, -9, 44, med, 0.7, 1.25, lambda x, y: seco(x, y) & ((y > 8.6) | (np.abs(x) > 8.6) & (y > -9)))
    # ---- jacarandás y su alfombra de flores
    co = madera("corteza_j", (0.075, 0.060, 0.050), (0.17, 0.140, 0.115), (0.28, 0.24, 0.20), (3, 3, 0.7), 0.95, 0, 7)
    flor = mat_hoja("flor_jac", (0.27, 0.10, 0.50), (0.54, 0.30, 0.80), 0.55, 0.5); hoj = mat_hoja("hoja_jac", (0.07, 0.13, 0.03), (0.16, 0.24, 0.06), 0.45)
    arb = [((-4.5, 5.9), 5.2, 15000), ((4.9, 6.6), 5.6, 15000), ((-8.6, 2.6), 5.0, 12000), ((8.8, 2.9), 5.2, 12000), ((-6.3, 12.6), 4.7, 13000), ((8.6, 12.9), 4.6, 12000),
           ((-10.5, 33.5), 6.6, 9000), ((-2.0, 34.0), 5.6, 9000), ((9.5, 33.0), 6.2, 9000), ((17.5, 34), 7.0, 8000), ((-17, 9.5), 6.2, 8000)]
    for xy, alto, n in arb: jacaranda(xy, alto, rng, int(n * detalle), (co, flor, hoj))
    pet = []
    for k in range(3):
        t = [(0, 0, 0.002), (0.018, 0.015, 0.008), (0.044, 0, 0.004), (0.018, -0.015, 0.009)]; pet.append(malla(f"petalo{k}", [(a * (1 + 0.15 * k), b_ * (1.2 - 0.1 * k), c) for a, b_, c in t], [(0, 1, 2, 3)], flor))
    xs, ys = [], []
    for (x0, y0), alto, n in arb[:6]:
        k = int(4200 * detalle); r = np.abs(rng.normal(0, 2.0, k)); an = rng.uniform(0, 6.28, k); xs.append(x0 + r * np.cos(an)); ys.append(y0 + r * np.sin(an))
    x, y = np.concatenate(xs), np.concatenate(ys); ok = lago(x, y) > 1.05; x, y = x[ok], y[ok]; k = len(x)      # una sola tanda: copias() se queda con los modelos
    copias("petalos", np.stack([x, y, altura(x, y) + np.where(camino(x, y) > 0, 0.062, 0.004)], 1), np.stack([rng.normal(0, 0.35, k), rng.normal(0, 0.35, k), rng.uniform(0, 6.28, k)], 1), rng.uniform(0.7, 1.2, k), pet, rng.integers(0, 3, k))
    # ---- rosales a la orilla
    ros = mat_hoja("hoja_rosal", (0.040, 0.085, 0.020), (0.10, 0.17, 0.040), 0.35)
    for i, c in enumerate(((0.62, 0.03, 0.05), (0.80, 0.22, 0.32), (0.85, 0.78, 0.70))):
        cs = [(x, y, z_(x, y) + 0.30) for x, y in zip(rng.uniform(-9, 13, 13), rng.uniform(9.3, 11.2, 13)) if lago(x, y) > 1.06]; rs = [0.42] * len(cs)
        hojas_copa(f"rosal{i}", cs, rs, ros, int(5500 * detalle), 0.055, rng)
        r3 = np.array(cs)[rng.integers(0, len(cs), 420)]; v = rng.normal(size=(420, 3)); v /= np.linalg.norm(v, axis=1)[:, None]; v[:, 2] = np.abs(v[:, 2])
        copias(f"rosas{i}", r3 + v * np.array([0.44, 0.44, 0.36]), rng.uniform(0, 6.28, (420, 3)), rng.uniform(0.7, 1.3, 420), [esfera(f"rosa{i}", 0.040, (0, 0, 0), mat(f"petalo_r{i}", c, 0.6, tela=0.4), (1, 1, 0.8), nu=9, nv=6)])
    # ---- bancos, farolas, puente y patos
    hi = mat("hierro_v", (0.018, 0.050, 0.030), 0.40, metal=0.35, capa=0.3); md = madera("liston", (0.12, 0.055, 0.022), (0.24, 0.12, 0.05), (0.36, 0.20, 0.09), (0.6, 6, 6), 0.5, 0.25, 9)
    for xy, g in (((-0.1, 5.75), 0.06), ((-6.7, 3.9), -0.5), ((6.9, 5.4), 0.5)): banco(xy, g, hi, md)
    vid = mat("globo", (0.92, 0.90, 0.84), 0.25, emis=((1.0, 0.78, 0.48), dict(dorada=0.10, ocaso=2.2, noche=3.0)[hora]))
    for xy in ((-2.55, 3.05), (2.75, 5.55), (-7.4, 6.4), (8.2, 7.2), (-3.4, 11.0), (6.4, 10.6)): farola(xy, hora, 2.15 if xy[1] < 4 else 2.7, hi, vid)
    puente(-1.6, 5.4, 22.0, mat("blanco_p", (0.80, 0.79, 0.75), 0.55, bump=(9, 0.2)))
    bl, na = mat("pluma_p", (0.86, 0.85, 0.81), 0.7, tela=0.4), mat("pico", (0.85, 0.33, 0.04), 0.4)
    for x, y, g in ((-1.7, 15.9, 0.3), (-0.6, 16.5, 0.1), (2.2, 15.6, 2.8)): pato(x, y, g, bl, na)
    # ---- arboleda del fondo y ciudad
    tr = mat("tronco_f", (0.13, 0.095, 0.070), 0.9); cs, rs = [], []
    for x in np.concatenate([np.linspace(-62, -9, 17), np.linspace(-6, 11, 5), np.linspace(14, 64, 16)]):
        x += rng.normal(0, 0.9); y = 45 + rng.normal(0, 4); al = rng.uniform(4.5, 8.0) * (0.62 if -7 < x < 12 else 1); tubo((x, y, 0), (x, y, al * 0.8), 0.22, tr, 0.10, 6)
        for _ in range(5): cs.append((x + rng.normal(0, 1.3), y + rng.normal(0, 1.0), al * rng.uniform(0.45, 0.9))); rs.append(rng.uniform(1.4, 2.3) * al / 7)
    for s in (-1, 1):
        for y in np.linspace(-9, 40, 13):
            x = s * (34 + rng.normal(0, 2.5)); y += rng.normal(0, 0.8); al = rng.uniform(4.5, 7.5); tubo((x, y, 0), (x, y, al * 0.8), 0.22, tr, 0.10, 6)
            for _ in range(5): cs.append((x + rng.normal(0, 1.0), y + rng.normal(0, 1.3), al * rng.uniform(0.45, 0.9))); rs.append(rng.uniform(1.4, 2.3) * al / 7)
    hojas_copa("arboleda", cs, rs, mat_hoja("hoja_f", (0.040, 0.085, 0.022), (0.12, 0.19, 0.045), 0.4), int(62000 * detalle), 0.36, rng)
    ciudad(hora, rng)
    ciudad(hora, rng, -25, 85, math.pi / 2, 14); ciudad(hora, rng, -85, 25, -math.pi / 2, 14)      # las cuadras de los costados
    L_.bruma(hora, dict(dorada=((0.86, 0.85, 0.86), 0.75, 0.45), ocaso=((0.85, 0.48, 0.44), 0.45, 0.6), noche=((0.16, 0.17, 0.27), 0.25, 0.6))[hora])
    return sd
