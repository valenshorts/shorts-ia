"""La cancha de la final en rojo y blanco (31/12, pedido de Valentín): hinchada, banderas, bombos, bengalas, papelitos y el escudo propio del Mundial.
El escudo es original: una ficha de seis lados con el ancho de espada parado y los seis tantos de anotar. Nada de clubes: ni bandas diagonales, ni siglas, ni nombres de equipos o estadios.
  python3 hinchada.py escudo.png      dibuja el escudo solo"""
import math, os
import numpy as np
ROJO, BLANCO, AZUL, ORO = (196, 22, 30), (244, 240, 232), (10, 20, 48), (255, 206, 84)
R3, B3, RO3 = (0.55, 0.012, 0.016), (0.80, 0.78, 0.74), (0.30, 0.008, 0.012)


def escudo(d, cx, cy, R):
    """El escudo, centrado en (cx, cy) y de radio R."""
    H = lambda r: [(cx + r * math.cos(math.radians(60 * k - 90)), cy + r * math.sin(math.radians(60 * k - 90))) for k in range(6)]
    for r, c in ((1.0, AZUL), (0.95, ORO), (0.89, AZUL), (0.80, ROJO)): d.polygon(H(R * r), fill=c)
    P = lambda *q: [(cx + x * R, cy + y * R) for x, y in q]
    # tantos: tres cuadraditos de cada lado, cada uno con su diagonal
    a = max(2, int(R * 0.022))
    for s in (-1, 1):
        for y in (-0.36, -0.10, 0.16):
            x0, y0, e = cx + s * 0.43 * R, cy + y * R, 0.095 * R; q = [(x0 - e, y0 - e), (x0 + e, y0 - e), (x0 + e, y0 + e), (x0 - e, y0 + e)]
            for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (0, 2) if s < 0 else (1, 3)): d.line((*q[i], *q[j]), fill=ORO, width=a)
            for v in q: d.ellipse((v[0] - a / 2, v[1] - a / 2, v[0] + a / 2, v[1] + a / 2), fill=ORO)
    # el ancho de espada, parado y con la punta para arriba
    d.polygon(P((0, -0.74), (0.085, -0.60), (0.085, 0.28), (-0.085, 0.28), (-0.085, -0.60)), fill=BLANCO); d.polygon(P((0, -0.74), (0.085, -0.60), (0.085, 0.28), (0, 0.28)), fill=(206, 208, 214)); d.line(P((0, -0.62), (0, 0.24)), fill=(150, 156, 168), width=max(2, int(R * 0.018)))
    d.rounded_rectangle((*P((-0.27, 0.27))[0], *P((0.27, 0.36))[0]), int(R * 0.045), fill=ORO); [d.ellipse((cx + (x - 0.065) * R, cy + 0.25 * R, cx + (x + 0.065) * R, cy + 0.38 * R), fill=ORO) for x in (-0.27, 0.27)]
    d.rounded_rectangle((*P((-0.055, 0.35))[0], *P((0.055, 0.60))[0]), int(R * 0.03), fill=AZUL); [d.line(P((-0.055, y), (0.055, y - 0.03)), fill=ORO, width=a) for y in (0.42, 0.48, 0.54)]
    d.ellipse((cx - 0.085 * R, cy + 0.565 * R, cx + 0.085 * R, cy + 0.735 * R), fill=ORO)


def tela(tipo, w=900, h=600):
    """Banderas: roja, blanca, mitad y mitad (nunca en diagonal) y con el escudo."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (w, h), ROJO if tipo in ("roja", "mitad", "cuadros") else BLANCO); d = ImageDraw.Draw(im)
    if tipo == "mitad": d.rectangle((0, h / 2, w, h), fill=BLANCO)
    if tipo == "cuadros": [d.rectangle((i * w / 4, j * h / 3, (i + 1) * w / 4, (j + 1) * h / 3), fill=BLANCO) for i in range(4) for j in range(3) if (i + j) % 2]
    if tipo in ("roja_e", "blanca_e"):
        if tipo == "roja_e": d.rectangle((0, 0, w, h), fill=ROJO)
        escudo(d, w / 2, h / 2, h * 0.42)
    if tipo == "telon":          # la bandera grande: franjas rectas a los lados y el escudo en el medio
        for i in range(12): d.rectangle((i * w / 12, 0, (i + 1) * w / 12, h), fill=ROJO if i % 2 else BLANCO)
        d.rectangle((w / 6, 0, w * 5 / 6, h), fill=ROJO); escudo(d, w / 2, h / 2, h * 0.46)
    r = f"/tmp/tela_{os.getpid()}_{tipo}.png"; im.save(r); return r


MOV = {}


def armar(borde, Zp):
    """Todo lo de la hinchada. borde(d) = contorno de la tribuna a d metros del campo (sedes.cancha)."""
    import bpy
    from mathutils import Vector
    import sedes as S
    MOV.clear(); rng = np.random.default_rng(77); hi = S.mat("asta", (0.55, 0.52, 0.46), 0.6)
    ms = {t: S.T.mat_imagen("tela", tela(t), 0.8, 0.10) for t in ("roja", "blanca", "mitad", "cuadros", "roja_e", "blanca_e")}; NX, NY = 14, 7

    def bandera(x, y, z, giro, tipo, w, h, asta):
        g = S.vacio("asta_g", (x, y, z)); g.rotation_euler = (0, 0, giro); S.tubo((0, 0, 0), (0, 0, asta), 0.07, hi, None, 6, g)
        o = S.malla("bandera", [(w * i / NX, 0, asta - h + h * j / NY) for j in range(NY + 1) for i in range(NX + 1)], [(j * (NX + 1) + i, j * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i + 1, (j + 1) * (NX + 1) + i) for j in range(NY) for i in range(NX)], ms[tipo], True, g); uv = o.data.uv_layers.new(name="u")
        for l in o.data.loops: v = l.vertex_index; uv.data[l.index].uv = ((v % (NX + 1)) / NX, (v // (NX + 1)) / NY)
        MOV.setdefault("banderas", []).append((g, o, giro, rng.uniform(0, 6.28), w, h, asta))

    # banderas de palo, repartidas en las dos bandejas; las grandes, con el escudo
    tipos = ("roja", "blanca", "mitad", "roja_e", "blanca", "roja", "cuadros", "blanca_e", "mitad")
    for d, z, paso, esc in ((3.4, 3.4, 11.5, 1.0), (28.0, 20.7, 15.0, 1.45)):
        P = borde(d); P.append(P[0]); acc = 5.0; n = 0
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            l = math.hypot(x1 - x0, y1 - y0); s = acc
            while s < l:
                x, y = x0 + (x1 - x0) * s / l, y0 + (y1 - y0) * s / l
                if y > -20 and not (d > 20 and abs(x) < 21): bandera(x, y, z, math.atan2(-x, y) + rng.uniform(-0.25, 0.25), tipos[n % 9], 4.2 * esc, 2.7 * esc, 6.0 * esc)
                n += 1; s += paso
            acc = s - l
    # la bandera grande, colgada en la bandeja alta: franjas rectas y el escudo
    for s in (-1, 1): S.imagen(tela("telon", 1500, 900), 26, 15.6, (0, s * (42 + 27.0), 21.9), 0 if s > 0 else math.pi, 0.22, incl=-math.radians(38)).name = "telon_h"
    # bombos en las primeras filas, con sus palos
    cu, pa, ar = S.mat("bombo_c", R3, 0.4, emis=(R3, 0.25)), S.mat("bombo_p", (0.82, 0.80, 0.74), 0.7, emis=((0.82, 0.76, 0.68), 0.12)), S.mat("bombo_a", (0.80, 0.52, 0.14), 0.35, metal=0.8); b = S.vacio("bombo_m", (0, 0, -70))
    o = S.torno("caja_b", [(0.95, -0.42), (0.95, 0.42)], cu, padre=b, n=28, tapas=False); o.rotation_euler = (math.pi / 2, 0, 0); o = S.torno("parche", [(0.93, 0.40), (0.004, 0.405)], pa, padre=b, n=28, tapas=False); o.rotation_euler = (math.pi / 2, 0, 0); [setattr(S.torno("aro_b", [(0.99, z), (0.99, z + 0.09)], ar, padre=b, n=28, tapas=False), "rotation_euler", (math.pi / 2, 0, 0)) for z in (-0.44, 0.35)]; o = S.torno("ficha_b", [(0.52, 0.415), (0.004, 0.418)], cu, padre=b, n=6, tapas=False); o.rotation_euler = (math.pi / 2, 0, 0)
    for x in (-33, -29.5, -26, -13.5, -10, -6.5, 6.5, 10, 13.5, 26, 29.5, 33): q = S.clonar(b); q.location = (x, 42.9, 2.55); q.rotation_euler = (math.radians(-6), 0, 0); MOV.setdefault("bombos", []).append((q, rng.uniform(0, 0.25)))
    # bengalas: la llama, su resplandor y un humo rojo que no llega a la mesa ni tapa caras
    fu = S.mat("bengala", (0, 0, 0), emis=((1.0, 0.10, 0.05), 90.0))
    for k, (x, d, z) in enumerate(((-38, 6.0, 7.0), (-19, 9.0, 8.9), (21, 8.0, 8.2), (40, 6.5, 7.3), (-30, 27, 21.2), (31, 27, 21.2), (-52, 6.0, 7.0), (53, 6.0, 7.0))):
        y = 42 + d if abs(x) < 45 else 30 + d; S.tubo((x, y, z - 0.9), (x, y, z), 0.06, hi, None, 6); S.esfera("bengala", 0.26, (x, y, z + 0.2), fu, (1, 1, 1.5), nu=10, nv=8); p = math.atan2(-x, y); nubes = []
        for r, dz, f in ((3.2, 0.8, 0.75), (5.0, 3.0, 0.30), (6.5, 6.2, 0.17)):
            m = bpy.data.materials.new("humo"); nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; em = N("ShaderNodeEmission"); em.name = "humo"; em.inputs[0].default_value = (1.0, 0.06, 0.035, 1); em.inputs[1].default_value = 1.1; tr = N("ShaderNodeBsdfTransparent"); mx = N("ShaderNodeMixShader"); tc = N("ShaderNodeTexCoord"); gd = N("ShaderNodeTexGradient"); gd.gradient_type = "SPHERICAL"; mp = N("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / r,) * 3; L(tc.outputs["Object"], mp.inputs[0]); L(mp.outputs[0], gd.inputs[0]); no = N("ShaderNodeTexNoise"); S.ent(no, "Scale").default_value = 0.55; S.ent(no, "Detail").default_value = 4; L(tc.outputs["Object"], S.ent(no, "Vector")); mu = N("ShaderNodeMath"); mu.operation = "MULTIPLY"; L(gd.outputs[1], mu.inputs[0]); L(no.outputs[0], mu.inputs[1]); mf = N("ShaderNodeMath"); mf.operation = "MULTIPLY"; mf.inputs[1].default_value = f * 1.5; mf.use_clamp = True; L(mu.outputs[0], mf.inputs[0]); L(mf.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
            q = S.torno("humo", [(0.01, 0), (r, 0)], m, n=28, tapas=False); q.location = (x + 0.25 * dz, y - 0.4 - 0.02 * r, z + dz); q.rotation_euler = (math.pi / 2, 0, p); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; nubes.append(q)
        S.luz(f"bengala_l{k}", "POINT", (x, y - 1.2, z + 1.0), 2600, (1.0, 0.10, 0.06), 0.5); MOV.setdefault("bengalas", []).append((nubes, f"bengala_l{k}", k * 1.7))
    # papelitos: una lluvia atrás y alrededor de la mesa, nunca entre la cámara y las caras, y los que ya cayeron al pasto
    pr, pb = S.mat("papel_r", (0.75, 0.03, 0.03), 0.7), S.mat("papel_b", (0.92, 0.90, 0.86), 0.7); mo = [S.malla("papelito", [(-0.032, -0.020, 0), (0.032, -0.020, 0.004), (0.032, 0.020, 0), (-0.032, 0.020, 0.004)], [(0, 1, 2, 3)], m, False) for m in (pr, pb)]
    n = 2600; a = rng.uniform(0, 2 * math.pi, n); r = np.sqrt(rng.uniform(1.9 ** 2, 11.5 ** 2, n)); P = np.stack([r * np.cos(a), r * np.sin(a) + 1.2, rng.uniform(0, 11, n)], 1); P = P[(P[:, 1] > 0.9) | (np.abs(P[:, 0]) > 4.5)]; n = len(P)
    MOV["lluvia"] = (S.copias("lluvia", P, np.zeros((n, 3)), rng.uniform(0.8, 1.35, n), mo, rng.integers(0, 2, n)), P, rng.uniform(0.75, 1.25, n), rng.uniform(0, 6.28, (n, 3)), rng.uniform(1.5, 5.0, (n, 3)))
    n = 5200; a = rng.uniform(0, 2 * math.pi, n); r = 4.3 + 14 * rng.random(n) ** 1.6; mo2 = [S.clonar(m) for m in mo]; g = np.zeros((n, 3)); g[:, 2] = rng.uniform(0, 6.28, n); g[:, 0] = rng.normal(0, 0.2, n); S.copias("papel_piso", np.stack([r * np.cos(a), r * np.sin(a), np.full(n, Zp + 0.03)], 1), g, rng.uniform(0.9, 1.4, n), mo2, rng.integers(0, 2, n))
    mover(0.0, 1.0)


def mover(t, lluvia=1.0):
    """Un instante: banderas al viento, bombos, humo y papelitos cayendo. lluvia = cuántos hay en el aire (0 a 1)."""
    if not MOV: return
    NX, NY = 14, 7
    for g, o, giro, f, w, h, asta in MOV["banderas"]:
        g.rotation_euler = (0.05 * math.sin(1.1 * t + f), 0.20 * math.sin(1.7 * t + f), giro); u = np.tile(np.arange(NX + 1) / NX, NY + 1); v = np.repeat(np.arange(NY + 1) / NY, NX + 1); co = np.stack([w * u * 0.97, 0.13 * w * u ** 0.8 * np.sin(6.5 * u - 5.2 * t + f + 0.8 * v), asta - h + h * v - 0.10 * h * u ** 2 + 0.04 * h * np.sin(5 * u - 4.4 * t + f)], 1); o.data.vertices.foreach_set("co", co.ravel()); o.data.update()
    for q, f in MOV["bombos"]: e = max(0.0, math.sin(2 * math.pi * (1.9 * t + f))) ** 8; q.scale = (1 + 0.05 * e,) * 3
    import bpy
    for nubes, l, f in MOV["bengalas"]:
        for k, q in enumerate(nubes): q.scale = (1 + 0.10 * math.sin(0.9 * t + f + k),) * 3
        bpy.data.lights[l].energy = 2600 * (1 + 0.18 * math.sin(17 * t + f) + 0.12 * math.sin(29 * t + 2 * f))
    o, P, vel, fa, gi = MOV["lluvia"]; n = len(P); z = (P[:, 2] - vel * t) % 11.0; co = np.stack([P[:, 0] + 0.22 * np.sin(1.6 * t * vel + fa[:, 0]), P[:, 1] + 0.18 * np.sin(1.3 * t * vel + fa[:, 1]), z - 0.40], 1); o.data.vertices.foreach_set("co", co.ravel()); o.data.attributes["giro"].data.foreach_set("vector", (fa + gi * t).ravel())
    e = o.data.attributes["esc"].data; b = MOV.setdefault("esc", np.array([x.value for x in e])); e.foreach_set("value", np.where(np.arange(n) / n < lluvia, b, 0.0)); o.data.update()


def despejar(cam):
    """Papelitos que cruzarían un cartel: se achican de a poco al acercarse, así ninguno arma una tilde ni tapa una letra. Llamar después de mover la cámara."""
    if not MOV: return
    import bpy
    from bpy_extras.object_utils import world_to_camera_view as wc; from mathutils import Vector
    sc = bpy.context.scene; bpy.context.view_layer.update(); pos = cam.matrix_world.translation; R = []
    for o in bpy.data.objects:
        if not o.get("texto") or (pos - o.matrix_world.translation).dot(o.matrix_world.to_3x3() @ Vector((0, -1, 0))) <= 0: continue
        c = [wc(sc, cam, o.matrix_world @ v.co) for v in o.data.vertices]
        if min(q.z for q in c) > 0: R.append((min(q.x for q in c), max(q.x for q in c), min(q.y for q in c), max(q.y for q in c)))
    o = MOV["lluvia"][0]; e = o.data.attributes["esc"].data; C = [wc(sc, cam, o.matrix_world @ v.co) for v in o.data.vertices]; k = 0
    for i, c in enumerate(C):
        if c.z <= 0 or not e[i].value or not (-0.1 < c.x < 1.1 and -0.1 < c.y < 1.1): continue
        r = 0.05 * 40 / max(c.z, 0.5) / 1000          # lo que ocupa el papelito en pantalla
        d = min((max(max(a - c.x, c.x - b, 0) * 1.78, max(g - c.y, c.y - q, 0)) for a, b, g, q in R), default=1.0); f = min(1.0, max(0.0, (d - 0.004 - 2 * r) / 0.022))
        if f < 1: e[i].value *= f; k += 1
    o.data.update(); return k


if __name__ == "__main__":
    import sys
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1600, 800), (60, 64, 70)); d = ImageDraw.Draw(im); escudo(d, 400, 400, 380); im.paste(Image.open(tela("telon")).resize((720, 480)), (830, 40)); im.paste(Image.open(tela("mitad")).resize((230, 150)), (830, 560)); im.paste(Image.open(tela("blanca_e")).resize((230, 150)), (1075, 560)); im.paste(Image.open(tela("cuadros")).resize((230, 150)), (1320, 560)); im.save(sys.argv[1])
