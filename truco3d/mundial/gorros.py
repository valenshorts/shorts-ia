"""Accesorios de los personajes del mundial (mismo disco, ojos, boca y cuerpo de siempre: solo cambian color, nombre y accesorio).
Los siete que ya salieron en videos llevan el suyo; los nueve nuevos, uno propio. Los llama personajes.Personaje._cara()."""
import math
from base import *
R = math.radians


def gpt(s, bola, cubo, P):              # gorra roja y bigote
    G = mat("gorra_r", (0.78, 0.05, 0.05), 0.55); B = mat("bigote", (0.05, 0.04, 0.03), 0.7)
    bola(0.25, (0, 0.40, 0), (1.15, 0.62, 1.0), G); P(s._cil(0.2, 0.015, (0, 0.42, 0.2), G, 48, (R(82), 0, 0), (1.1, 0.75, 1)))
    for x in (-1, 1): bola(0.07, (x * 0.065, -0.045, 0.05), (1.3, 0.45, 0.35), B).rotation_euler = (0, 0, R(-14 * x))


def deepseek(s, bola, cubo, P):         # visera verde de contador
    V = mat("visera", (0.05, 0.55, 0.18), 0.2, trans=0.35, emis=((0.1, 0.6, 0.2), 0.12)); B = mat("banda", (0.03, 0.2, 0.08), 0.6)
    cubo((0, 0.33, 0.045), (0.33, 0.03, 0.012), B); P(s._cil(0.24, 0.012, (0, 0.38, 0.16), V, 64, (R(68), 0, 0), (1.25, 0.72, 1)))


def qwen(s, bola, cubo, P):             # rodete negro, flequillo y palito
    N = mat("pelo_n", (0.03, 0.025, 0.03), 0.5)
    for l, e in (((0, 0.47, -0.04), (0.17, 0.15, 0.15)), ((0, 0.33, 0.035), (0.36, 0.09, 0.045)), ((0, -0.05, -0.06), (0.56, 0.6, 0.06))): bola(1, l, e, N)
    P(s._cil(0.012, 0.36, (0, 0.5, -0.02), mat("palito", (0.85, 0.2, 0.25), 0.4), 10, (0, R(90), R(20))))


def mistral(s, bola, cubo, P):          # bufanda al viento y jopo
    B = mat("bufanda", (0.72, 0.07, 0.08), 0.8); W = mat("raya", (0.95, 0.93, 0.9), 0.8); J = mat("jopo", (0.25, 0.13, 0.05), 0.55)
    o = s._a(s._toro(0.138, 0.046, (0, 0.005, 0.985), B, n=48), s.torso, (0, -0.03, -0.55)); o.scale = (1.18, 1.05, 1); o.rotation_euler = (R(4), 0, 0)          # va con el cuerpo, no con la cabeza: si no, al agacharse los hombros la atravesaban (1/1)
    l = 1 if s.raiz.rotation_euler.z < 0 else -1          # la punta vuela para atrás, del lado de la cámara
    for y, z, a, ln, e in ((0.130, 0.982, -4, 0.080, 0.014), (0.228, 0.966, -16, 0.058, 0.011)):
        c = s._a(s._cubo((l * 0.158, y, z), (e, ln, 0.032 + e), B, 0), s.torso, (0, -0.03, -0.55)); c.rotation_euler = (R(a), 0, 0)
    c = s._a(s._cubo((l * 0.158, 0.256, 0.958), (0.0135, 0.010, 0.0445), W, 0), s.torso, (0, -0.03, -0.55)); c.rotation_euler = (R(-16), 0, 0)
    for th, ln, a in ((150, 0.24, 8), (125, 0.3, 14), (100, 0.34, 18), (75, 0.32, 22), (52, 0.26, 26)):
        x, y = 0.4 * math.cos(R(th)), 0.4 * math.sin(R(th)); dx, dy = math.cos(R(a)), math.sin(R(a)); cono(P, 0.07, ln, (x + dx * ln / 2, y + dy * ln / 2, -0.015), (0, R(90), R(a)), J)


def grok(s, bola, cubo, P):             # anteojos de sol y un ají en la oreja
    L = mat("lente", (0.02, 0.02, 0.03), 0.08, metal=0.5); O = mat("oro", (0.9, 0.7, 0.2), 0.25, metal=1.0); A = mat("aji", (0.85, 0.05, 0.02), 0.3); T = mat("tallo", (0.1, 0.45, 0.1), 0.5)
    for x in (-0.13, 0.13): P(s._cil(0.1, 0.012, (x, 0.075, 0.085), L, 40, esc=(1.15, 0.8, 1))); o = P(s._toro(0.1, 0.008, (x, 0.075, 0.090), O, n=48)); o.scale = (1.15, 0.8, 1)
    cubo((0, 0.1, 0.085), (0.03, 0.008, 0.006), O); cono(P, 0.052, 0.30, (0.345, 0.255, 0.062), (R(-90), 0, R(-140)), A); bola(0.052, (0.252, 0.374, 0.062), (1, 1, 1), A); P(s._cil(0.013, 0.08, (0.215, 0.421, 0.062), T, 10, (R(90), 0, R(38))))


def meta(s, bola, cubo, P):             # la Chusma: anteojos de gata, aros enormes y batido rubio
    H = mat("rubio", (0.80, 0.52, 0.14), 0.55); M = mat("carey", (0.10, 0.02, 0.05), 0.25); O = mat("aros", (0.95, 0.72, 0.18), 0.2, metal=1.0)
    for l, e in (((0, 0.40, -0.05), (0.42, 0.25, 0.12)), ((-0.40, 0.12, -0.05), (0.14, 0.32, 0.07)), ((0.40, 0.12, -0.05), (0.14, 0.32, 0.07)), ((-0.14, 0.36, 0.035), (0.21, 0.085, 0.045)), ((0.17, 0.37, 0.03), (0.20, 0.075, 0.045))): bola(1, l, e, H)
    for x in (-1, 1):
        o = P(s._toro(0.105, 0.015, (x * 0.13, 0.08, 0.078), M, n=48)); o.scale = (1.12, 0.92, 1); cono(P, 0.030, 0.11, (x * 0.262, 0.168, 0.078), (R(-90), 0, R(-52 * x)), M)
        P(s._toro(0.085, 0.013, (x * 0.475, -0.20, 0.02), O, n=48))
    cubo((0, 0.1, 0.078), (0.022, 0.009, 0.008), M)


def copilot(s, bola, cubo, P):          # el Comandante: gorra de piloto con insignia
    B = mat("gorra_b", (0.90, 0.90, 0.88), 0.55); N = mat("gorra_n", (0.015, 0.018, 0.03), 0.35); O = mat("insignia", (0.95, 0.70, 0.16), 0.22, metal=1.0)
    bola(1, (0, 0.50, -0.01), (0.40, 0.125, 0.30), B); P(s._cil(0.315, 0.10, (0, 0.405, 0), N, 64, (R(90), 0, 0), (1, 0.95, 1))); P(s._cil(0.24, 0.016, (0, 0.375, 0.19), N, 64, (R(66), 0, 0), (1.15, 0.68, 1)))
    P(s._cil(0.045, 0.02, (0, 0.43, 0.305), O, 32))
    for x in (-1, 1):
        for i in range(3): cubo((x * (0.095 + 0.004 * i), 0.446 - 0.020 * i, 0.298), (0.062 - 0.013 * i, 0.007, 0.006), O, R(6 * x))
    cubo((0, 0.366, 0.312), (0.21, 0.007, 0.004), O)


def perplexity(s, bola, cubo, P):       # el Preguntón: gorra de detective y lupa
    T = mat("tweed", (0.34, 0.22, 0.11), 0.9, bump=(90, 0.8)); C = mat("cinta_d", (0.11, 0.065, 0.03), 0.8); O = mat("laton", (0.80, 0.55, 0.20), 0.25, metal=1.0); V = mat("lupa", (0.75, 0.92, 1.0), 0.03, trans=1.0, alfa=0.22); W = mat("mango", (0.20, 0.07, 0.03), 0.4)
    bola(0.3, (0, 0.40, 0), (1.12, 0.66, 0.98), T); P(s._cil(0.312, 0.055, (0, 0.365, 0), C, 64, (R(90), 0, 0))); P(s._cil(0.2, 0.02, (0, 0.35, 0.24), T, 48, (R(74), 0, 0), (1.1, 0.80, 1))); bola(0.036, (0, 0.61, 0), (1.3, 0.8, 1), C)
    for x in (-1, 1): bola(1, (x * 0.31, 0.42, 0.03), (0.075, 0.16, 0.14), T)
    P(s._toro(0.125, 0.017, (0.13, 0.08, 0.120), O, n=56)); P(s._cil(0.118, 0.006, (0.13, 0.08, 0.120), V, 48)); P(s._cil(0.020, 0.21, (0.288, -0.118, 0.120), W, 16, (R(90), 0, R(38.5))))


def siri(s, bola, cubo, P):             # la Distraída: auriculares enormes y pelo violeta despeinado
    H = mat("pelo_v", (0.36, 0.10, 0.62), 0.5); A = mat("auri", (0.96, 0.96, 0.97), 0.25); G = mat("almohadilla", (0.60, 0.62, 0.68), 0.7)
    for l, e, z in (((0, 0.03, -0.065), (0.53, 0.56, 0.055), 0), ((-0.17, 0.35, 0.03), (0.21, 0.085, 0.05), 28), ((0.13, 0.37, 0.03), (0.24, 0.08, 0.05), -20), ((0.05, 0.53, -0.02), (0.11, 0.045, 0.04), 55), ((-0.09, 0.52, -0.02), (0.10, 0.04, 0.04), 118)): bola(1, l, e, H).rotation_euler = (0, 0, R(z))
    P(s._toro(0.475, 0.032, (0, 0.03, 0.01), A, lambda y: y > 0.02, 96))
    for x in (-1, 1): P(s._cil(0.125, 0.085, (x * 0.475, 0.0, 0.01), A, 48, (0, R(90), 0))); P(s._cil(0.110, 0.05, (x * 0.420, 0.0, 0.03), G, 48, (0, R(90), 0)))


def alexa(s, bola, cubo, P):            # ruleros
    H = mat("pelo_c", (0.17, 0.06, 0.03), 0.6); C = mat("rulero", (0.10, 0.72, 0.78), 0.45); D = mat("rulero2", (0.98, 0.78, 0.12), 0.45); W = mat("pinche", (0.95, 0.95, 0.95), 0.3)
    bola(1, (0, 0.02, -0.065), (0.52, 0.54, 0.055), H)
    for i, th in enumerate((158, 128, 90, 52, 22)):
        x, y = 0.455 * math.cos(R(th)), 0.03 + 0.455 * math.sin(R(th)); m = (C, D)[i % 2]; P(s._cil(0.078, 0.20, (x, y, 0.015), m, 40, (R(90), 0, R(th))))
        for e in (-1, 1): o = P(s._toro(0.078, 0.013, (x - e * 0.10 * math.sin(R(th)), y + e * 0.10 * math.cos(R(th)), 0.015), m, n=40)); o.rotation_euler = (R(90), 0, R(th))
        P(s._cil(0.007, 0.21, (x, y, 0.096), W, 8, (R(90), 0, R(th))))
    bola(1, (0, 0.345, 0.03), (0.30, 0.055, 0.035), H)


def kimi(s, bola, cubo, P):             # el Lunático: gorro de dormir con luna y estrellas
    G = mat("dormir", (0.20, 0.22, 0.72), 0.85); W = mat("piel_g", (0.94, 0.94, 0.90), 0.9, bump=(150, 0.9)); Y = mat("luna", (1.0, 0.82, 0.22), 0.4, emis=((1.0, 0.75, 0.15), 0.35))
    pts = [(0.0, 0.36, 0.0, 0.325), (0.01, 0.46, 0.0, 0.285), (0.05, 0.56, 0.0, 0.225), (0.13, 0.635, 0.01, 0.165), (0.24, 0.655, 0.02, 0.120), (0.345, 0.60, 0.03, 0.085), (0.42, 0.50, 0.04, 0.055), (0.45, 0.40, 0.05, 0.030)]
    n = 40; vs, fs = [], []
    for i, (x, y, z, r) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; d = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); u = Vector((-d.y, d.x, 0))
        vs += [Vector((x, y, z)) + u * (r * math.cos(2 * math.pi * k / n)) + Vector((0, 0, 0.92)) * (r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pts) - 1) for k in range(n)]; o = P(malla("gorro_d", vs, fs, G)); o.modifiers.new("s", "SUBSURF").levels = 1
    o = P(s._toro(0.315, 0.050, (0, 0.345, 0), W, n=72)); o.rotation_euler = (R(90), 0, 0); bola(0.062, (0.455, 0.355, 0.055), (1, 1, 1), W)
    k = 24; an = [R(50 + 260 * i / (k - 1)) for i in range(k)]; a2 = [R(72 + 216 * i / (k - 1)) for i in range(k)]
    out = [(0.072 * math.cos(a), 0.072 * math.sin(a)) for a in an]; inn = [(0.030 + 0.060 * math.cos(a), 0.060 * math.sin(a)) for a in a2]; v = [(*p, 0.012) for p in out] + [(*p, 0.012) for p in inn]
    P(malla("luna", v, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], Y, False)).location = (-0.03, 0.475, 0.268)
    for x, y, z in ((-0.17, 0.455, 0.235), (0.12, 0.51, 0.215)): bola(0.016, (x, y, z), (1, 1, 0.4), Y)


def latam(s, bola, cubo, P):            # el Vecino: gorro andino con orejeras y pompón
    C = [mat("lana%d" % i, c, 0.95, bump=(130, 0.9)) for i, c in enumerate(((0.05, 0.20, 0.55), (0.95, 0.75, 0.12), (0.92, 0.90, 0.85), (0.02, 0.42, 0.22)))]
    n = 56; perf = [(0.36, 0.300), (0.352, 0.345), (0.340, 0.385), (0.318, 0.425), (0.285, 0.475), (0.235, 0.525), (0.165, 0.565), (0.08, 0.592), (0.01, 0.600)]; col = (0, 1, 2, 3, 0, 1, 0, 0)
    for i in range(len(perf) - 1):
        v = [(r * math.cos(2 * math.pi * k / n), y, 0.93 * r * math.sin(2 * math.pi * k / n)) for r, y in perf[i:i + 2] for k in range(n)]; P(malla("chullo", v, [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], C[col[i]]))
    for x in (-1, 1): bola(1, (x * 0.395, 0.16, 0.0), (0.075, 0.20, 0.085), C[0]); bola(1, (x * 0.400, 0.15, 0.03), (0.050, 0.13, 0.075), C[1]); P(s._cil(0.013, 0.20, (x * 0.415, -0.12, 0.01), C[2], 10, (R(90), 0, 0))); bola(0.040, (x * 0.415, -0.235, 0.01), (1, 1, 1), C[1])
    bola(0.066, (0, 0.635, 0), (1, 1, 1), C[1])


def falcon(s, bola, cubo, P):           # el Halcón: pico, plumas y antiparras en la frente
    N = mat("plumas", (0.16, 0.075, 0.03), 0.7); B = mat("plumas_b", (0.88, 0.82, 0.70), 0.8); K = mat("pico", (0.95, 0.60, 0.06), 0.3); X = mat("pico_n", (0.03, 0.03, 0.035), 0.3); L = mat("cuero", (0.10, 0.045, 0.02), 0.5); V = mat("anti", (0.95, 0.55, 0.10), 0.05, metal=0.6)
    bola(1, (0, 0.020, 0.080), (0.085, 0.058, 0.060), K); bola(1, (0, -0.022, 0.120), (0.060, 0.066, 0.046), K); bola(1, (0, -0.078, 0.132), (0.030, 0.040, 0.022), X)
    for i, (th, ln) in enumerate(((150, 0.17), (130, 0.22), (110, 0.27), (90, 0.31), (70, 0.27), (50, 0.22), (30, 0.17))): o = bola(1, (0.44 * math.cos(R(th)), 0.44 * math.sin(R(th)), -0.02 - 0.004 * (i % 2)), (ln * 0.62, 0.062, 0.030), N if i % 2 == 0 else B); o.rotation_euler = (0, 0, R(90 + (th - 90) * 0.8))
    P(s._cil(0.30, 0.055, (0, 0.315, -0.03), L, 56, (R(90), 0, 0), (1.05, 0.42, 1)))
    for x in (-1, 1): P(s._toro(0.088, 0.020, (x * 0.100, 0.312, 0.085), L, n=44)); P(s._cil(0.082, 0.02, (x * 0.100, 0.312, 0.085), V, 40))


def luzia(s, bola, cubo, P):            # la Tía: rodete canoso, flor colorada y anteojitos
    H = mat("canas", (0.72, 0.72, 0.76), 0.6); F = mat("petalo", (0.90, 0.04, 0.08), 0.6); Y = mat("centro", (1.0, 0.80, 0.10), 0.5); M = mat("alambre", (0.85, 0.65, 0.25), 0.2, metal=1.0)
    for l, e in (((0, 0.49, -0.04), (0.19, 0.155, 0.16)), ((0, 0.02, -0.065), (0.52, 0.54, 0.055)), ((-0.17, 0.345, 0.03), (0.22, 0.085, 0.05)), ((0.17, 0.345, 0.03), (0.22, 0.085, 0.05))): bola(1, l, e, H)
    for i in range(6): a = R(60 * i + 10); bola(1, (-0.315 + 0.060 * math.cos(a), 0.335 + 0.060 * math.sin(a), 0.085), (0.050, 0.034, 0.020), F).rotation_euler = (0, 0, a)
    bola(0.032, (-0.315, 0.335, 0.100), (1, 1, 0.6), Y)
    for x in (-0.105, 0.105): o = P(s._toro(0.066, 0.008, (x, -0.010, 0.098), M, n=40)); o.scale = (1, 0.72, 1)
    cubo((0, 0.0, 0.100), (0.036, 0.005, 0.004), M)


def cono(P, r, h, loc, rot, m):
    """Cono con la punta para +Z local, como el de Blender."""
    n = 24; v = [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n), -h / 2) for k in range(n)] + [(0, 0, h / 2)]
    o = P(malla("cono", v, [(k, (k + 1) % n, n) for k in range(n)] + [tuple(range(n - 1, -1, -1))], m)); o.location = loc; o.rotation_euler = rot; return o


FICHAS = {     # color del disco, aro, tamaño del nombre
    "claude": ((0.74, 0.17, 0.035), (0.98, 0.85, 0.75), 0.085, "paja"), "gpt": ((0.02, 0.42, 0.28), (0.85, 1.0, 0.9), 0.074, "gpt"), "gemini": ((0.16, 0.30, 0.85), (0.82, 0.88, 1.0), 0.08, "memoriosa"),
    "deepseek": ((0.0, 0.5, 0.62), (0.8, 0.97, 1.0), 0.066, "deepseek"), "grok": ((0.035, 0.035, 0.042), (0.86, 0.88, 0.92), 0.10, "grok"), "meta": ((0.80, 0.07, 0.42), (1.0, 0.86, 0.94), 0.082, "meta"),
    "copilot": ((0.24, 0.34, 0.46), (0.85, 0.92, 1.0), 0.078, "copilot"), "mistral": ((0.9, 0.66, 0.06), (1.0, 0.95, 0.8), 0.078, "mistral"), "qwen": ((0.45, 0.18, 0.75), (0.92, 0.85, 1.0), 0.1, "qwen"),
    "perplexity": ((0.33, 0.12, 0.05), (1.0, 0.90, 0.78), 0.058, "perplexity"), "siri": ((0.62, 0.62, 0.72), (1.0, 1.0, 1.0), 0.10, "siri"), "alexa": ((0.95, 0.33, 0.25), (1.0, 0.90, 0.86), 0.094, "alexa"),
    "kimi": ((0.045, 0.04, 0.24), (0.80, 0.82, 1.0), 0.10, "kimi"), "latam": ((0.62, 0.02, 0.03), (1.0, 0.88, 0.84), 0.066, "latam"), "falcon": ((0.70, 0.46, 0.22), (1.0, 0.95, 0.84), 0.088, "falcon"), "luzia": ((0.33, 0.58, 0.05), (0.94, 1.0, 0.82), 0.092, "luzia"),
}
