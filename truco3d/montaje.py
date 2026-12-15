"""Montaje de los videos de truco 3D (1080x1920) — montaje v3: menos cosas en pantalla y todo dentro de la zona segura.

Uso: python3 montaje.py salida.mp4 [carpeta_voces]  (lo llama hacer.py; ver truco3d/README.md)
"""
import json, math, os, random, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance

SALIDA = sys.argv[1]
VOCES = sys.argv[2] if len(sys.argv) > 2 else None
B = os.environ.get("TRABAJO", "/home/claude/truco3d_trabajo")
R = os.environ.get("RENDERS", f"{B}/renders")
G = json.load(open(os.environ["GUION"]))
CARTAS = os.environ.get("CARTAS", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cartas"))
W, H, FPS, SR = 1080, 1920, 30, 48000
random.seed(11)
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_ARCH = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
COL = {"claude": (232, 110, 60), "gpt": (30, 170, 120)}
NOMBRE = {"claude": "CLAUDE", "gpt": "CHATGPT"}
AMARILLO = (255, 214, 10)

def fuente(p, s, peso=None):
    f = ImageFont.truetype(p, s)
    if peso:
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
    return f

FC = {}
MINIMAL = G.get("estilo", "") == "minimal"     # como el largo del patio: Montserrat sola, sin contornos gruesos, anotador de papel
def fz(p, s, peso=None):
    if MINIMAL and p in (F_ANTON, F_ARCH):      # una sola familia: Montserrat (800 títulos, 700 rótulos)
        p, s, peso = F_MONT, int(s * (0.78 if p == F_ANTON else 0.92)), (800 if p == F_ANTON else 700)
    k = (p, s, peso)
    if k not in FC:
        FC[k] = fuente(p, s, peso)
    return FC[k]

_texto_orig = ImageDraw.ImageDraw.text
if MINIMAL:
    # nada de contornos negros gruesos: sombra corrida y apenas un filo
    def _texto_min(self, xy, text, fill=None, font=None, *a, stroke_width=0, stroke_fill=None, **kw):
        if stroke_width and isinstance(xy, tuple):
            al = fill[3] if isinstance(fill, tuple) and len(fill) == 4 else 255
            off = max(2, round(stroke_width * 0.4))
            _texto_orig(self, (xy[0] + off * 0.5, xy[1] + off), text, fill=(0, 0, 0, int(al * 0.5)), font=font, **kw)
            return _texto_orig(self, xy, text, fill=fill, font=font, stroke_width=1 if stroke_width >= 4 else 0,
                               stroke_fill=(0, 0, 0, int(al * 0.35)), **kw)
        return _texto_orig(self, xy, text, fill=fill, font=font, *a, **kw)
    ImageDraw.ImageDraw.text = _texto_min

# ------------------------------------------------------------------ voces
tiempos = json.load(open(f"{VOCES}/tiempos.json")) if VOCES else {}
def dur_voz(i, texto):
    if str(i) in tiempos:
        return tiempos[str(i)]["dur"]
    return 0.35 + 0.3 * len(texto.split()) + 0.15 * texto.count(",")

def envolvente(i):
    if not VOCES:
        return None
    with wave.open(f"{VOCES}/{i:02d}.wav") as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    paso = sr // FPS
    n = len(a) // paso
    rms = np.sqrt(np.mean(a[:n * paso].reshape(n, paso) ** 2, axis=1))
    return rms / (rms.max() + 1e-6)

def pose_key(p):
    return "_".join(f"{k}{v}" for k, v in sorted(p.items())) or "n"

# ------------------------------------------------------------------ línea de tiempo
EV = G["eventos"]
orden = [e["carta"] for e in EV if e.get("accion") == "tirar"]
plan, t, est = [], 0.0, 0
puntos = dict(G["puntos_inicio"])
prob = dict(G["probabilidad"])

def prob_en(i):
    ks = [k for k in prob if k <= i]
    return prob[max(ks)] if ks else 50

# cold open: el vale cuatro, antes de todo
co = G.get("cold_open")
if co is not None:
    eco = EV[co]
    dco = dur_voz(co, eco["texto"])
    plan.append({"tipo": "cold", "i": co, "quien": eco["quien"], "texto": eco["texto"], "t0": 0.0, "voz0": 0.3,
                 "t1": dco + 0.65, "est": sum(1 for e in EV[:co] if e.get("accion") == "tirar"), "pose": eco.get("pose", {}),
                 "canto": eco.get("canto"), "env": envolvente(co), "puntos": dict(puntos), "prob": 50, "tension": 1})
    t = dco + 0.65
    plan.append({"tipo": "rebobina", "t0": t, "t1": t + 0.9, "est": 0, "puntos": dict(puntos), "prob": 50})
    t += 0.9
for i, e in enumerate(EV):
    if e.get("tipo") == "titulo":
        plan.append({"tipo": "titulo", "t0": t, "t1": t + G.get("dur_titulo", 1.6), "est": 0, "puntos": dict(puntos), "prob": prob_en(0)})
        t += G.get("dur_titulo", 1.6)
        continue
    if e.get("tipo") == "cierre":
        plan.append({"tipo": "cierre", "t0": t, "t1": t + 2.6, "est": 6, "puntos": dict(puntos), "prob": 100})
        t += 2.6
        continue
    q = e["quien"]
    pr = prob_en(i)
    if e.get("pensamiento_antes"):
        dp = tiempos[str(300 + i)]["dur"] + 0.55 if str(300 + i) in tiempos else 1.7     # con voz si la hay (estilo patio)
        plan.append({"tipo": "pensamiento", "quien": q, "texto": e["pensamiento_antes"], "t0": t, "t1": t + dp, "i": 300 + i,
                     "voz0": t + 0.25, "est": est, "pose": dict(e.get("pose", {}), mirada=1), "puntos": dict(puntos), "prob": pr})
        t += dp
    d = dur_voz(i, e["texto"])
    p = {"tipo": "linea", "i": i, "quien": q, "texto": e["texto"], "t0": t, "voz0": t + 0.05, "est": est,
         "pose": e.get("pose", {}), "canto": e.get("canto"), "puntos": dict(puntos), "env": envolvente(i), "prob": pr,
         "tension": e.get("tension", 0)}
    largo = d + 0.18
    if e.get("accion") == "tirar":
        p["tira"] = e["carta"]
        p["lenta"] = e.get("lenta", 0)
        p["t_tiro"] = t + max(0.45, d * (0.25 if p["lenta"] else 0.35))
        vuelo = 2.2 if p["lenta"] else 0.7
        p["dur_vuelo"] = vuelo
        largo = max(largo, (p["t_tiro"] - t) + vuelo + (0.9 if p["lenta"] else 0.45))
        est += 1
        p["est_post"] = est
    if e.get("canto"):
        largo = max(largo, 1.35)
    if e.get("tension"):
        largo += 0.5              # corte a la reacción del otro
    if e.get("accion") == "mostrar":
        largo = max(largo, d + 2.6)
        p["mostrar"] = True
    p["t1"] = t + largo
    plan.append(p)
    t += largo
    if e.get("puntos"):
        for k, v in e["puntos"].items():
            puntos[k] = min(G.get("a_cuantos", 30), puntos[k] + v)
        p["puntos_nuevos"] = dict(puntos)
    if e.get("pensamiento"):
        plan.append({"tipo": "pensamiento", "quien": q, "texto": e["pensamiento"], "t0": t, "t1": t + 1.8,
                     "est": est, "pose": dict(e.get("pose", {}), mirada=1), "puntos": dict(puntos), "prob": prob_en(i + 1) if i + 1 in prob else pr})
        t += 1.8
    if e.get("sena"):
        plan.append({"tipo": "sena", "quien": q, "texto": e["sena"], "t0": t, "t1": t + 2.0, "est": est,
                     "puntos": dict(puntos), "prob": pr})
        t += 2.0
    if e.get("accion") == "repartir":
        plan.append({"tipo": "reparto", "t0": t, "t1": t + 1.5, "est": 0, "puntos": dict(puntos), "prob": pr})
        t += 1.5
TOTAL = t
print(f"duración: {TOTAL:.1f} s")

# ------------------------------------------------------------------ imágenes
cache = {}
def img(nombre):
    if nombre not in cache:
        p = f"{R}/{nombre}.png"
        cache[nombre] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
        if len(cache) > 80:
            cache.pop(next(iter(cache)))
    return cache[nombre]

DISP = {}
for f in os.listdir(R):
    m = re.match(r"cu_(claude|gpt)_J(\d)_(.+)_([01])\.png$", f)
    if m:
        DISP.setdefault(m.group(1), set()).add((int(m.group(2)), m.group(3), int(m.group(4))))

def cu(q, est, pose, boca):
    k = pose_key(pose)
    cands = [c for c in DISP[q] if c[1] == k and c[2] == boca] or [c for c in DISP[q] if c[1] == k] or list(DISP[q])
    best = min(cands, key=lambda c: (abs(c[0] - est) * 2 + (c[0] > est), c[2] != boca))
    return img(f"cu_{q}_J{best[0]}_{best[1]}_{best[2]}")

def zoom(im, z, cx=0.5, cy=0.5, dx=0, dy=0):
    if z <= 1.0001 and not dx and not dy:
        return im
    z = max(z, 1.0001)
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2 + dx, 0), W - cw)
    y0 = min(max(cy * H - ch / 2 + dy, 0), H - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)

# humo: textura grande de ruido suave que se desplaza
rng_h = np.random.default_rng(5)
hum = Image.fromarray((rng_h.random((90, 60)) * 255).astype(np.uint8)).resize((W + 400, H + 400), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
hum = ImageEnhance.Contrast(hum).enhance(2.2)
HUMO_A = hum.point(lambda v: int(max(0, v - 120) * 0.35))
HUMO_C = Image.new("RGB", HUMO_A.size, (225, 205, 180))

# ------------------------------------------------------------------ gráficos (montaje v3)
# Zona segura: arriba tapan las pestañas hasta y≈210; botones a la derecha en x>930, y 820-1560; abajo texto desde y≈1520.
# Regla: encima de la imagen, como máximo 2 cosas a la vez (HUD + subtítulo / canto / globo / carta).
CARTA_IM = {n: Image.open(f"{CARTAS}/{n}.png").convert("RGBA") for n in sum(G["manos"].values(), [])}
CARTA_CH = {n: c.resize((96, 148), Image.LANCZOS) for n, c in CARTA_IM.items()}
CARTA_DET = {n: c.resize((420, 647), Image.LANCZOS) for n, c in CARTA_IM.items()}
GAN = G.get("ganador", "claude")
SUB_CX, SUB_W = 520, 800          # subtítulo centrado a la izquierda de los botones (x<930)

def caja(lz, xy, fill, r=24, outline=None, w=0):
    ImageDraw.Draw(lz).rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)

def texto_c(d, x, y, txt, f, fill, sw=0, sf=(0, 0, 0)):
    tw = d.textlength(txt, font=f)
    d.text((x - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=sf)

def palitos(d, x, y, n, col, s=22, g=9):
    """Anotador de truco: cuadraditos de 5 fósforos (4 lados + diagonal)."""
    for k in range(math.ceil(n / 5)):
        m = min(5, n - 5 * k)
        bx = x + k * (s + g)
        lados = [(bx, y, bx + s, y), (bx + s, y, bx + s, y + s), (bx + s, y + s, bx, y + s), (bx, y + s, bx, y), (bx, y, bx + s, y + s)]
        for j in range(m):
            d.line(lados[j], fill=col, width=4)

PROB_ACT = [50.0]
def hud(lz, p, t):
    """Un solo HUD fino (y 232-300): CLAUDE 27 · 27 GPT, el relleno de la barra es la probabilidad."""
    PROB_ACT[0] += (p.get("prob", 50) - PROB_ACT[0]) * 0.12
    v = PROB_ACT[0] / 100
    d = ImageDraw.Draw(lz)
    x0, x1, y0, y1 = 80, 1000, 240, 292
    pts, nuevos = dict(p["puntos"]), p.get("puntos_nuevos")
    pop = {}
    if nuevos and t > p["t1"] - 1.3:
        k = min((t - (p["t1"] - 1.3)) / 0.3, 1)
        for q in pts:
            if nuevos[q] != p["puntos"][q]:
                pop[q] = k
                if k >= 0.5:
                    pts[q] = nuevos[q]
    caja(lz, (x0 - 4, y0 - 4, x1 + 4, y1 + 4), (0, 0, 0, 170), r=30)
    xm = x0 + (x1 - x0) * v
    if xm > x0 + 6:
        caja(lz, (x0, y0, xm, y1), COL["claude"] + (240,), r=26)
    if xm < x1 - 6:
        caja(lz, (xm, y0, x1, y1), COL["gpt"] + (240,), r=26)
    f, fn = fz(F_ARCH, 30), fz(F_ANTON, 44)
    for q, lado in (("claude", -1), ("gpt", 1)):
        esc = 1 + 0.45 * math.sin(math.pi * pop[q]) if q in pop else 1.0
        fp = fz(F_ANTON, int(44 * esc))
        num, nom = str(pts[q]), ("CLAUDE" if q == "claude" else "GPT")
        if lado < 0:
            d.text((x0 + 24, y0 + 9), nom, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
            xn = x0 + 36 + d.textlength(nom, font=f)
            d.text((xn, y0 + 26 - 32 * esc), num, font=fp, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
        else:
            tw = d.textlength(nom, font=f)
            d.text((x1 - 24 - tw, y0 + 9), nom, font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
            tn = d.textlength(num, font=fp)
            d.text((x1 - 36 - tw - tn, y0 + 26 - 32 * esc), num, font=fp, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    texto_c(d, (x0 + x1) / 2, y0 + 12, f"A {G.get('a_cuantos', 30)}", fz(F_ARCH, 24), (255, 255, 255, 200), 3)
    # palitos: solo cuando cambian los puntos (aparecen, suman, se van)
    for q, k in pop.items():
        a = int(255 * min(1, k * 3))
        n = pts[q]
        ancho = math.ceil(n / 5) * 31
        bx = x0 + 20 if q == "claude" else x1 - 20 - ancho
        caja(lz, (bx - 14, y1 + 14, bx + ancho + 8, y1 + 60), (0, 0, 0, int(a * 0.7)), r=16)
        palitos(d, bx, y1 + 26, n, (240, 230, 210, a))
        if k > 0.3:
            tx = f"+{nuevos[q] - p['puntos'][q]}"
            fx = fz(F_ANTON, 60)
            xx = bx + ancho + 24 if q == "claude" else bx - 24 - d.textlength(tx, font=fx)
            d.text((xx, y1 + 6), tx, font=fx, fill=COL[q], stroke_width=4, stroke_fill=(0, 0, 0))

PAPEL = None
def papel(w, h):
    """Hojita de anotador: papel crema con renglones finos (igual que en el largo, montaje_h.py)."""
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=(246, 240, 224, 245))
    a = np.asarray(im).astype(np.int16)
    a[..., :3] = np.clip(a[..., :3] + np.random.default_rng(3).normal(0, 4, (h, w, 1)).astype(np.int16), 0, 255)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for y in range(58, h - 8, 26):
        d.line((12, y, w - 12, y), fill=(150, 175, 205, 70), width=1)
    d.line((w // 2, 14, w // 2, h - 14), fill=(60, 60, 70, 150), width=2)
    d.line((14, 50, w - 14, 50), fill=(60, 60, 70, 150), width=2)
    return im

def _fosforo(d, a, b, k, rnd):
    (x0, y0), (x1, y1) = a, b
    x1, y1 = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    j = rnd.uniform(-1.2, 1.2)
    d.line((x0, y0 + j, x1, y1 - j), fill=(120, 88, 48, 255), width=8)
    d.line((x0, y0 + j, x1, y1 - j), fill=(214, 178, 120, 255), width=5)
    if k >= 1:
        d.ellipse((x1 - 6, y1 - j - 6, x1 + 6, y1 - j + 6), fill=(178, 44, 32, 255))

def fosforos(d, x, y, n, nuevo_k=1.0, nuevos=0, s=40, g=14):
    """Cuadraditos de 5 fósforos (4 lados + diagonal), de a dos por fila; los últimos `nuevos` se dibujan con nuevo_k."""
    rnd = random.Random(int(x) * 7 + 3)
    for i in range(n):
        k_, j = divmod(i, 5)
        bx, by = x + (k_ % 2) * (s + g), y + (k_ // 2) * (s + g)
        lados = [((bx, by), (bx + s, by)), ((bx + s, by), (bx + s, by + s)), ((bx + s, by + s), (bx, by + s)),
                 ((bx, by + s), (bx, by)), ((bx, by), (bx + s, by + s))]
        kk = nuevo_k if i >= n - nuevos else 1.0
        if kk > 0:
            _fosforo(d, *lados[j], kk, rnd)

def anotador_papel(lz, p, t):
    """Vertical: la hojita con fósforos centrada arriba, entre las cartas de cada uno (reemplaza al HUD con barra)."""
    global PAPEL
    pts, nuevos = dict(p["puntos"]), p.get("puntos_nuevos")
    x0, y0, w, h = 400, 236, 280, 176
    if PAPEL is None:
        PAPEL = papel(w, h)
    sombra = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((15, 19, w + 15, h + 19), radius=12, fill=(0, 0, 0, 90))
    lz.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(7)), (x0 - 15, y0 - 15))
    lz.alpha_composite(PAPEL, (x0, y0))
    d = ImageDraw.Draw(lz)
    for q, cx in (("claude", x0 + w * 0.25), ("gpt", x0 + w * 0.75)):
        tx = "CLAUDE" if q == "claude" else "CHATGPT"
        f = fz(F_MONT, 22, 700)
        _texto_orig(d, (cx - d.textlength(tx, font=f) / 2, y0 + 15), tx, fill=COL[q], font=f)
    k_dib, add = 1.0, {}
    if nuevos and t > p["t1"] - 1.3:
        k_dib = min((t - (p["t1"] - 1.3)) / 0.7, 1)
        add = {q: nuevos[q] - p["puntos"][q] for q in pts if nuevos[q] != p["puntos"][q]}
        for q in add:
            pts[q] = nuevos[q]
    for q, cx in (("claude", x0 + w * 0.25), ("gpt", x0 + w * 0.75)):
        n = pts[q]
        fosforos(d, cx - 54, y0 + 64, n, k_dib, add.get(q, 0))
        tx, fn = str(n), fz(F_MONT, 20, 600)
        _texto_orig(d, (cx + 66 - d.textlength(tx, font=fn), y0 + h - 30), tx, fill=(40, 42, 52, 170), font=fn)
    fa = fz(F_MONT, 20, 600); tx = f"A {G.get('a_cuantos', 15)}"
    _texto_orig(d, (x0 + w / 2 - d.textlength(tx, font=fa) / 2, y0 + h + 8), tx, fill=(255, 255, 255, 210), font=fa)
    for q, v in add.items():         # el +N, al costado de la hoja (entre la hoja y las cartas): nunca sobre las caras
        al = int(255 * min(1, k_dib * 3) * (1 if k_dib < 1 else max(0, 1 - (t - (p["t1"] - 0.6)) / 0.6)))
        tx, fx = f"+{v}", fz(F_MONT, 56, 800)
        tw = d.textlength(tx, font=fx)
        xx = (296 + x0) / 2 - tw / 2 if q == "claude" else (x0 + w + 782) / 2 - tw / 2
        _texto_orig(d, (xx, y0 + 30), tx, fill=COL[q] + (max(0, al),), font=fx)

def pildora(lz, txt, y=246, col=(220, 35, 35)):
    d = ImageDraw.Draw(lz)
    f = fz(F_ARCH, 30)
    tw = d.textlength(txt, font=f)
    caja(lz, (540 - tw / 2 - 28, y - 6, 540 + tw / 2 + 28, y + 46), col + (240,), r=26)
    d.text((540 - tw / 2, y + 2), txt, font=f, fill=(255, 255, 255))

def cortar_lineas(d, pal, f, ancho):
    lineas, act = [], []
    for k, w in enumerate(pal):
        if act and d.textlength(" ".join(pal[j] for j in act + [k]), font=f) > ancho:
            lineas.append(act); act = [k]
        else:
            act.append(k)
    if act:
        lineas.append(act)
    return lineas

def subtitulo(lz, p, t):
    """Chicos y sin caja: Montserrat 900 46 px, máx. 2 líneas, borde + sombra, karaoke amarillo, color = quién habla."""
    q = p["quien"]
    texto = p["texto"]
    for k, v in G.get("censura", {}).items():
        texto = re.sub(k, v, texto, flags=re.I)
    pal = texto.split()
    tl = t - p["voz0"]
    if str(p["i"]) in tiempos:
        ws = tiempos[str(p["i"])]["palabras"]
        activa = max([k for k, (a, b, w) in enumerate(ws) if a <= tl + 0.04] or [-1])
        if ws and tl > ws[min(activa, len(ws) - 1)][1] + 0.25:
            activa = -2 if activa == len(ws) - 1 else activa   # terminó la última: ninguna en amarillo
    else:
        activa = int(max(0, tl) / 0.3)
    activa = min(activa, len(pal) - 1) if activa != -2 else -2
    dichas = len(pal) if activa == -2 else max(1, activa + 1)
    d = ImageDraw.Draw(lz)
    f = fz(F_MONT, 46, 900)
    lineas = cortar_lineas(d, pal, f, SUB_W)
    # máximo 2 líneas: ventana que sigue a la palabra activa
    ref = len(pal) - 1 if activa == -2 else max(0, activa)
    li_act = next(i for i, ln in enumerate(lineas) if ref in ln)
    ini = min(max(0, li_act - (li_act % 2)), max(0, len(lineas) - 2))
    vis = lineas[ini:ini + 2]
    y0 = 1420 - len(vis) * 60
    sombra = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    for li, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = SUB_CX - d.textlength(frase, font=f) / 2
        ds.text((x + 4, li * 60 + 6), frase, font=f, fill=(0, 0, 0, 170))
    lz.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(5)), (0, int(y0)))
    for li, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = SUB_CX - d.textlength(frase, font=f) / 2
        for k in ln:
            if k == activa:
                col = AMARILLO
            elif k < dichas:
                col = tuple(min(255, int(c * 0.35 + 255 * 0.65)) for c in COL[q])
            else:
                col = COL[q] + (110,)
            d.text((x, y0 + li * 60), pal[k], font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
            x += d.textlength(pal[k] + " ", font=f)

def canto(lz, p, t, desde_ya=False):
    """Más chico (≈150 px), sin rotar; golpe de zoom al entrar. Va donde va el subtítulo (lo reemplaza)."""
    c = p.get("canto")
    if not c:
        return
    k = 1.0 if desde_ya else min(max((t - p["t0"]) / 0.18, 0), 1)
    if k <= 0:
        return
    e = 1 - (1 - k) ** 3
    base = 150 if len(c) < 9 else 128 if len(c) < 13 else 112
    fs = int(base * (1.5 - 0.5 * e))
    txt = f"¡{c}!"
    d = ImageDraw.Draw(lz)
    f = fz(F_ANTON, fs)
    while d.textlength(txt, font=f) > SUB_W + 40 and fs > 60:
        fs -= 6; f = fz(F_ANTON, fs)
    tw = d.textlength(txt, font=f)
    y = 1360 - fs * 0.62
    d.text((SUB_CX - tw / 2, y), txt, font=f, fill=COL[p["quien"]] + (int(255 * min(1, k * 2)),), stroke_width=10, stroke_fill=(0, 0, 0))

def burbuja(lz, texto, t0, t, dur, col, quien):
    """Globo de pensamiento arriba de la cara (y 360-…), se escribe en el 60 % del tiempo."""
    k = min((t - t0) / 0.2, 1)
    d = ImageDraw.Draw(lz)
    x0, x1, y0 = 110, 900, 1150          # debajo de la cara (arriba tapaba los ojos)
    texto = texto[:1].upper() + texto[1:]
    f = fz(F_MONT, 40, 700)
    lineas, act = [], ""
    for w in texto.split(" "):
        if d.textlength((act + " " + w).strip(), font=f) > x1 - x0 - 100:
            lineas.append(act); act = w
        else:
            act = (act + " " + w).strip()
    lineas.append(act)
    y1 = y0 + 92 + len(lineas) * 50
    for cx, cy, r in ((560, y0 - 38, 22), (600, y0 - 82, 13)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 245, 245, int(235 * k)))
    caja(lz, (x0, y0, x1, y1), (245, 245, 245, int(238 * k)), r=60)
    d.text((x0 + 50, y0 + 22), ("CLAUDE" if quien == "claude" else "CHATGPT") + " piensa…", font=fz(F_ARCH, 26), fill=col + (int(255 * k),))
    vel = max(0.012, (dur * 0.6 - 0.15) / max(1, len(texto)))
    n = int(max(0, t - t0 - 0.15) / vel)
    cuenta = 0
    for i, ln in enumerate(lineas):
        resto = max(0, min(len(ln), n - cuenta)); cuenta += len(ln) + 1
        d.text((x0 + 50, y0 + 72 + i * 50), ln[:resto], font=f, fill=(30, 30, 35, int(255 * k)))

def boca(p, t):
    if p.get("env") is not None:
        fi = int((t - p["voz0"]) * FPS)
        if 0 <= fi < len(p["env"]):
            return 1 if p["env"][fi] > 0.18 else 0
        return 0
    tl = t - p["voz0"]
    return int(tl * 8) % 2 if 0 <= tl < p["t1"] - p["t0"] - 0.4 else 0

# viñeta para la tensión (en vez del filtro rojo)
_yy, _xx = np.mgrid[0:H, 0:W]
_r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H * 0.45) / (H * 0.6)) ** 2)
VIN = np.clip((_r - 0.55) / 0.6, 0, 1)[..., None].astype(np.float32)
del _yy, _xx, _r

def grado(im, tension=0.0, brillo=1.0, t=0.0):
    if tension <= 0 and abs(brillo - 1) < 1e-3:
        return im
    a = np.asarray(im).astype(np.float32)
    if tension > 0:
        lat = 0.5 + 0.5 * max(0.0, math.sin(t * 2 * math.pi * 1.4)) ** 6     # latido de luz
        a = a * (1 - 0.75 * tension * VIN) * (1 + 0.10 * tension * lat)
        a = (a - 128) * (1 + 0.12 * tension) + 128                          # más contraste
    a *= brillo
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

MOS = G.get("mostrar", {})
def mostrar_envido(lz, p, t):
    tl = t - p["t0"] - (p["t1"] - p["t0"] - 2.6) + 0.2
    if tl <= 0 or not MOS:
        return False
    if G.get("mesa_mostrar"):                                # las cartas están en la mesa: solo un cartel chico
        d = ImageDraw.Draw(lz)
        a = int(255 * min(1, tl / 0.25))
        f = fz(F_ARCH, 40); tx = MOS["cuenta"]
        tw = d.textlength(tx, font=f)
        d.rounded_rectangle((520 - tw / 2 - 26, 1180, 520 + tw / 2 + 26, 1246), radius=30, fill=(15, 15, 18, int(a * 0.85)))
        d.text((520 - tw / 2, 1190), tx, font=f, fill=(255, 255, 255, a))
        if tl > 0.9 and MOS.get("sello"):
            col = tuple(MOS.get("sello_col", (230, 40, 40)))
            f2 = fz(F_ANTON, 64); s2 = MOS["sello"]; tw2 = d.textlength(s2, font=f2)
            d.rounded_rectangle((520 - tw2 / 2 - 24, 1080, 520 + tw2 / 2 + 24, 1166), radius=14, fill=col + (int(a * 0.95),))
            d.text((520 - tw2 / 2, 1084), s2, font=f2, fill=(255, 255, 255, a))
        return False
    d = ImageDraw.Draw(lz)
    lz.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(150 * min(1, tl / 0.3)))))
    cs = MOS["cartas"]
    for j, n in enumerate(cs):
        k = min(max((tl - j * 0.25) / 0.35, 0), 1)
        if k <= 0:
            continue
        esc = 0.6 + 0.4 * (1 - (1 - k) ** 3)
        c = CARTA_IM[n].resize((int(300 * esc), int(462 * esc)), Image.LANCZOS).rotate(-8 + 16 * j, expand=True, resample=Image.BICUBIC)
        cx = 520 + (j - (len(cs) - 1) / 2) * 330
        lz.alpha_composite(c, (int(cx - c.width / 2), int(560 + 231 - c.height / 2)))
    if tl > 0.7:
        texto_c(d, 520, 1060, MOS["cuenta"], fz(F_ANTON, 100), (255, 255, 255), 8)
    if tl > 1.2 and MOS.get("sello"):
        k = min((tl - 1.2) / 0.25, 1)
        col = tuple(MOS.get("sello_col", (230, 40, 40)))
        capa = Image.new("RGBA", (900, 240), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rounded_rectangle((20, 20, 880, 220), radius=30, outline=col, width=14)
        f = fz(F_ANTON, 140)
        tw = dc.textlength(MOS["sello"], font=f)
        dc.text((450 - tw / 2, 28), MOS["sello"], font=f, fill=col)
        esc = 0.8 * (1.8 - 0.8 * k)
        capa = capa.resize((int(900 * esc), int(240 * esc))).rotate(-10, expand=True, resample=Image.BICUBIC)
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * k)))
        lz.alpha_composite(capa, (int(520 - capa.width / 2), int(820 - capa.height / 2)))
    return True

def mano_chica(lz, q, sin, t_rel):
    """La mano solo del que juega, chiquita y abajo del disco, el último segundo antes de tirar."""
    quedan = [n for n in G["manos"][q] if n not in sin]
    if not quedan:
        return
    k = min(max(t_rel / 0.2, 0), 1)
    n = len(quedan)
    for i, c in enumerate(quedan):
        im = CARTA_CH[c].rotate((i - (n - 1) / 2) * -9, expand=True, resample=Image.BICUBIC)
        if k < 1:
            im.putalpha(im.getchannel("A").point(lambda v: int(v * k)))
        x = SUB_CX - 60 + (i - (n - 1) / 2) * 84
        lz.alpha_composite(im, (int(x), int(1120 + abs(i - (n - 1) / 2) * 8 + (1 - k) * 30)))

def carta_detalle(lz, n, k):
    """Plano detalle de la carta tirada (0,5 s): la carta real, grande y nítida."""
    lz.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(130 * min(1, k * 4)))))
    e = 1 - (1 - min(1, k * 3)) ** 3
    c = CARTA_DET[n]
    esc = 0.85 + 0.15 * e
    c = c.resize((int(c.width * esc), int(c.height * esc)), Image.LANCZOS).rotate(-4, expand=True, resample=Image.BICUBIC)
    lz.alpha_composite(c, (int(520 - c.width / 2), int(820 - c.height / 2)))

CARTA_MINI = {n: c.resize((62, 95), Image.LANCZOS) for n, c in CARTA_IM.items()}
def panel_manos(lz, vistas):
    """Las cartas de cada uno, chiquitas, debajo del marcador: el espectador ve todo (como en la tele)."""
    d = ImageDraw.Draw(lz)
    for q, x0 in (("claude", 84), ("gpt", 1000 - 3 * 68 - 4)):
        d.rounded_rectangle((x0 - 10, 312, x0 + 3 * 68 + 4, 440), radius=16, fill=(0, 0, 0, 150))
        d.text((x0, 316), "CLAUDE" if q == "claude" else "GPT", font=fz(F_ARCH, 18), fill=COL[q])
        for i, n in enumerate(G["manos"][q]):
            c = CARTA_MINI[n]
            if n in vistas:
                c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * 0.28)))
            lz.alpha_composite(c, (x0 + i * 68, 340))

def jug_vis(est):
    return orden[:est]

if co is not None:
    T_COLD = next(x["t0"] for x in plan if x.get("tipo") == "linea" and x.get("i") == co)
    SEG_ANTES = int(round((T_COLD - plan[2]["t0"]) / 5.0) * 5) or 10

def cuadro(n):
    tt = n / FPS
    p = next((x for x in plan if x["t0"] <= tt < x["t1"]), plan[-1])
    tl = tt - p["t0"]
    dur = p["t1"] - p["t0"]
    est = p["est"]
    shake, tension, brillo = 0, 0.0, 1.0
    tipo = p["tipo"]
    detalle = None
    portada = tipo == "cold" and tl < 0.45
    if tipo in ("cold", "linea"):
        q = p["quien"]
        if p.get("tension"):
            tension = 1.0
        if portada:
            base = zoom(img("wide_cold"), 1.12 - 0.04 * tl / 0.45, 0.5, 0.45)
        elif "tira" in p and tt >= p["t_tiro"]:
            ft = (tt - p["t_tiro"]) / p["dur_vuelo"]
            if ft < 1:
                nfr = 24 if p.get("lenta") else 9
                base = img(f"vuelo_{p['tira']}_{min(nfr - 1, int(ft * nfr))}")
                if p.get("lenta"):
                    base = zoom(base, 1.0 + 0.08 * ft)
            else:
                ex = (tt - p["t_tiro"] - p["dur_vuelo"])
                nombre = f"baja_J{p['est_post']}" if p.get("lenta") else f"mesa_J{p['est_post']}"
                base = zoom(img(nombre), 1.0 + 0.05 * min(1, ex))
                if ex < 0.25:
                    shake = (22 if p.get("lenta") else 10) * (1 - ex / 0.25)
                if G.get("detalle_carta") and 0.05 <= ex < 0.55:   # Valentín (08/12): sin la carta grande, solo la mesa
                    detalle = (p["tira"], (ex - 0.05) / 0.5)
        elif p.get("mostrar") and G.get("mesa_mostrar") and tl > dur - 2.6 + 0.2:
            base = zoom(img("mostrar"), 1.04 + 0.06 * min(1, (tl - (dur - 2.4)) / 2.4))
        elif p.get("tension") and tt > p["t1"] - 0.5 and tipo == "linea":
            otro = "gpt" if q == "claude" else "claude"
            base = zoom(cu(otro, est, {"sudor": 1, "mirada": 1}, 0), 1.08 + 0.05 * (tt - (p["t1"] - 0.5)))
        else:
            z = 1.03 + 0.05 * tl / max(0.5, dur)
            if p.get("canto"):
                z += 0.12 * max(0, 1 - tl / 0.25) + 0.05       # golpe de zoom en el canto
                brillo = 1.6 if n - int(p["t0"] * FPS) < 2 else 1.0   # flash de 2 cuadros
            lado = 0.5 + (0.03 if (p.get("i", 0) % 2) else -0.03) * tl / max(0.5, dur)
            base = zoom(cu(q, est, p["pose"], boca(p, tt)), z, lado, 0.5)
        if p.get("canto") and tl < 0.3 and not portada:
            shake = max(shake, 16 * (1 - tl / 0.3))
    elif tipo == "rebobina":
        k = tl / dur
        f = max(0, int((1 - k) * 8))
        base = img(f"vuelo_{orden[0]}_{f}") if orden else zoom(img("wide_D0"), 1.0 + 0.1 * (1 - k))
        base = ImageChops.offset(base, int(random.uniform(-30, 30)), 0)
        a = np.asarray(base).astype(np.float32)
        a = a.mean(axis=2, keepdims=True).repeat(3, 2) * 0.8 + np.array([10, 20, 40])
        base = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    elif tipo == "titulo":
        base = zoom(img("wide_pre"), 1.15 - 0.1 * (tl / dur), 0.5, 0.42)
    elif tipo == "reparto":
        base = zoom(img(f"reparto_{min(13, int(tl / dur * 14))}"), 1.12, 0.5, 0.45)
    elif tipo == "pensamiento":
        base = zoom(cu(p["quien"], est, p["pose"], 0), 1.06 + 0.05 * tl / dur)
    elif tipo == "sena":
        base = zoom(cu(p["quien"], est, {"ceja": -1, "sonrisa": 1}, 0), 1.08 + 0.04 * tl / dur, 0.5, 0.5)
    elif tipo == "cierre":
        salto = int(tl * 4) % 2 == 0 and tl < 2.0
        base = zoom(img("wide_final" if salto else "wide_final2"), 1.05 + 0.1 * tl / dur, 0.5, 0.45)
    if shake:
        base = zoom(base, 1.04, dx=random.uniform(-shake, shake), dy=random.uniform(-shake, shake))
    base = grado(base, tension, brillo, tt)
    lz = base.convert("RGBA")
    # humo suave
    ox, oy = int(150 + 120 * math.sin(tt * 0.11)), int((tt * 14) % 400)
    a = HUMO_A.crop((ox, oy, ox + W, oy + H)).point(lambda v: int(v * 0.7))
    lz.alpha_composite(Image.merge("RGBA", (*HUMO_C.crop((0, 0, W, H)).split(), a)))
    # degradé suave arriba (HUD) y abajo (subtítulo); el tercio de abajo ya no es piso vacío
    g = Image.linear_gradient("L").resize((W, 420)).point(lambda v: int((255 - v) * 0.45))
    capa = Image.new("RGBA", (W, 420), (0, 0, 0, 255)); capa.putalpha(g)
    lz.alpha_composite(capa, (0, 0))
    g = Image.linear_gradient("L").resize((W, 640)).point(lambda v: int(v * 0.55))
    capa = Image.new("RGBA", (W, 640), (0, 0, 0, 255)); capa.putalpha(g)
    lz.alpha_composite(capa, (0, H - 640))
    d = ImageDraw.Draw(lz)
    # 1) arriba: HUD (o la píldora EN VIVO en el cold open)
    if tipo == "cold":
        pildora(lz, G.get("etiqueta_cold", "EN VIVO"))
    elif tipo not in ("titulo", "rebobina", "cierre"):
        (anotador_papel if MINIMAL else hud)(lz, p, tt)
        vis_p = jug_vis(p.get("est_post", est) if ("tira" in p and tt >= p.get("t_tiro", 1e9)) else est)
        panel_manos(lz, vis_p)
    # 2) un solo elemento más
    if tipo in ("cold", "linea"):
        if detalle:
            carta_detalle(lz, *detalle)
        elif p.get("mostrar") and mostrar_envido(lz, p, tt):
            pass
        elif p.get("canto") and (tl < 1.1 or portada):
            canto(lz, p, tt, desde_ya=(tipo == "cold"))
        elif not portada:
            subtitulo(lz, p, tt)
    elif tipo == "pensamiento":
        burbuja(lz, p["texto"], p["t0"], tt, dur, COL[p["quien"]], p["quien"])
    elif tipo == "sena":
        k = min(tl / 0.25, 1)
        t1 = "SEÑA: " + p["texto"].upper()
        f1 = fz(F_ARCH, 38)
        w1 = d.textlength(t1, font=f1)
        caja(lz, (520 - w1 / 2 - 28, 400, 520 + w1 / 2 + 28, 466), AMARILLO + (int(255 * k),), r=32)
        d.text((520 - w1 / 2, 410), t1, font=f1, fill=(15, 15, 15, int(255 * k)))
        for ex in (-1, 1):   # flechitas a las cejas, sin tapar el disco
            x = 520 + ex * 120
            d.polygon([(x - 16, 480), (x + 16, 480), (x, 520)], fill=AMARILLO)
    elif tipo == "rebobina":
        f = fz(F_ANTON, 110)
        if MINIMAL:          # Montserrat no tiene ◀: las flechitas se dibujan
            tx = f"{SEG_ANTES} SEGUNDOS"
            tw = d.textlength(tx, font=f)
            x = 520 - (tw + 110) / 2
            for k_ in (0, 44):
                d.polygon([(x + k_, 760 + 50), (x + k_ + 46, 760 + 20), (x + k_ + 46, 760 + 80)], fill=(255, 255, 255))
            d.text((x + 110, 760), tx, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
        else:
            texto_c(d, 520, 760, f"◀◀ {SEG_ANTES} SEGUNDOS", f, (255, 255, 255), 8)
        texto_c(d, 520, 890, "ANTES…", f, (255, 255, 255), 8)
    elif tipo == "titulo":
        k = min(tl / 0.3, 1)
        if G.get("titulo_mano"):
            texto_c(d, 520, 640 + (1 - k) * 60, G["titulo_mano"], fz(F_ANTON, 190), (255, 255, 255, int(255 * k)), 12)
            pi = G["puntos_inicio"]
            texto_c(d, 520, 880, f"CLAUDE {pi['claude']}  ·  {pi['gpt']} GPT", fz(F_ANTON, 90), AMARILLO + (int(255 * k),), 8)
            if G.get("subtitulo"):
                texto_c(d, 520, 1010, G["subtitulo"], fz(F_ARCH, 44), (255, 255, 255, int(255 * k)), 5)
            return lz.convert("RGB")
        for txt, y, f, c in (("CLAUDE", 600, fz(F_ANTON, 150), COL["claude"]), ("VS", 750, fz(F_ANTON, 110), (255, 255, 255)),
                             ("CHATGPT", 860, fz(F_ANTON, 150), COL["gpt"])):
            texto_c(d, 520, y + (1 - k) * 60, txt, f, c + (int(255 * k),), 10)
        texto_c(d, 520, 1060, G.get("subtitulo", "TRUCO"), fz(F_ARCH, 50), AMARILLO, 5)
    elif tipo == "cierre":
        k = min(tl / 0.3, 1)
        ci = G.get("cierre", {})
        texto_c(d, 520, 560, ci.get("linea1", "GANÓ " + NOMBRE[GAN]), fz(F_ANTON, 140), COL[GAN] + (int(255 * k),), 10)
        texto_c(d, 520, 720, ci.get("linea2", ""), fz(F_ANTON, 120), (255, 255, 255, int(255 * k)), 10)
        if tl > 0.5 and ci.get("pregunta"):
            txt = ci["pregunta"]
            fs = 42
            while d.textlength(txt, font=fz(F_ARCH, fs)) > 780:
                fs -= 2
            f = fz(F_ARCH, fs)
            tw = d.textlength(txt, font=f)
            caja(lz, (520 - tw / 2 - 26, 940, 520 + tw / 2 + 26, 940 + fs + 34), AMARILLO + (255,), r=34)
            d.text((520 - tw / 2, 952), txt, font=f, fill=(15, 15, 15))
        for j, txt in enumerate(["Diálogos escritos para el video · cartas al azar",
                                 "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"]):
            f = fz(F_MONT, 24, 600)
            tw = d.textlength(txt, font=f)
            caja(lz, (520 - tw / 2 - 16, 1110 + j * 48, 520 + tw / 2 + 16, 1148 + j * 48), (0, 0, 0, 190), r=18)
            d.text((520 - tw / 2, 1115 + j * 48), txt, font=f, fill=(225, 225, 230))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
N = int(TOTAL * SR) + SR
pista = np.zeros(N, np.float32)
voz = np.zeros(N, np.float32)
musica = np.zeros(N, np.float32)
rng = np.random.default_rng(4)
te = np.arange(N) / SR
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def mezclar(dst, s, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s)); dst[i0:i1] += s[:i1 - i0] * vol
def ruido(d, k): return pb(rng.normal(0, 1, int(d * SR)).astype(np.float32), k)
def golpe_carta():
    n = int(0.12 * SR); tt = np.arange(n) / SR
    s = rng.normal(0, 1, n) * np.exp(-tt * 60) + np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40) * 0.6
    return (s / np.abs(s).max()).astype(np.float32)
def whoosh(d=0.35):
    s = ruido(d, 8) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
    return s / (np.abs(s).max() + 1e-6)
def boom(f=45):
    n = int(0.9 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f + 80 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 4) + rng.normal(0, 1, n) * np.exp(-tt * 25) * 0.4
    return (s / np.abs(s).max()).astype(np.float32)
def tecleo(d):
    s = np.zeros(int(d * SR), np.float32)
    for k in range(int(d / 0.055)):
        i = int(k * 0.055 * SR + rng.integers(0, 600)); m = 400
        seg = s[i:i + m]; seg += (rng.normal(0, 1, m) * np.exp(-np.arange(m) / 60)).astype(np.float32)[:len(seg)]
    return s / (np.abs(s).max() + 1e-6)
def ding(f=1320):
    n = int(0.8 * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tt)) * np.exp(-tt * 5)
    return (s / np.abs(s).max()).astype(np.float32)
def uuuh(d=1.6):
    """'uuuh' de la gente del bar: ruido filtrado en la formante de la u, que sube y baja."""
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.zeros(n, np.float32)
    for v in range(14):
        f0 = rng.uniform(140, 260)
        ph = np.cumsum(2 * np.pi * f0 * (1 + 0.04 * np.sin(2 * np.pi * rng.uniform(3, 6) * tt)) / SR)
        s += (np.sin(ph) + 0.3 * np.sin(2 * ph)).astype(np.float32) * rng.uniform(0.5, 1)
    s = pb(s, 30) * np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 1.5
    return s / (np.abs(s).max() + 1e-6)
def rebobinado(d=1.1):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 1800 - 1500 * tt / d
    s = np.sin(np.cumsum(2 * np.pi * f / SR)) * 0.4 + ruido(d, 3)[:n] * 0.3
    return (s * np.sin(np.pi * tt / d)).astype(np.float32)
def latido():
    n = int(0.5 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 18)
    s[int(0.18 * SR):] += (np.sin(2 * np.pi * 50 * tt[:n - int(0.18 * SR)]) * np.exp(-tt[:n - int(0.18 * SR)] * 18) * 0.7)
    return s.astype(np.float32)

# música tensa: bajo en corcheas (La menor) + colchón, que crece con la tensión
bpm, intens = 104, np.full(N, 0.35, np.float32)
for p in plan:
    i0, i1 = int(p["t0"] * SR), int(p["t1"] * SR)
    if p.get("canto"):
        intens[i0:i1] = np.maximum(intens[i0:i1], 0.75)
    if p.get("tension"):
        intens[i0:i1] = 1.0
    if p["tipo"] in ("titulo", "pensamiento", "sena"):
        intens[i0:i1] = np.minimum(intens[i0:i1], 0.3)
intens = pb(intens, int(0.3 * SR))
notas = [110, 110, 130.8, 110, 98, 98, 123.5, 98]
paso = 60 / bpm / 2
for k in range(int(TOTAL / paso)):
    f = notas[k % len(notas)]
    n = int(paso * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 9)
    mezclar(musica, s.astype(np.float32), k * paso, 0.5)
pad = sum(np.sin(2 * np.pi * f * te + 0.3 * np.sin(2 * np.pi * 0.2 * te)) for f in (220, 261.6, 329.6)).astype(np.float32) * 0.12
musica += pad
musica *= intens
# silencio musical en la cámara lenta (solo latidos), y acorde de victoria al final
for p in plan:
    if p.get("lenta"):
        a, b = int(p["t_tiro"] * SR), int((p["t_tiro"] + p["dur_vuelo"]) * SR)
        musica[a:b] *= 0.1
        for k in range(3):
            mezclar(pista, latido() * 0.9, p["t_tiro"] + k * 0.7)
        mezclar(pista, boom(38) * 0.95, p["t_tiro"] + p["dur_vuelo"])
        mezclar(pista, uuuh(1.8) * 0.45, p["t_tiro"] + p["dur_vuelo"] + 0.1)
    if p["tipo"] == "cierre":
        n = int(2.5 * SR); tt = np.arange(n) / SR
        acorde = sum(np.sin(2 * np.pi * f * tt) for f in (261.6, 329.6, 392, 523.2)) * np.exp(-tt * 2.0)
        mezclar(pista, (acorde / 4).astype(np.float32), p["t0"], 0.6)
amb = ruido(TOTAL + 1, 60) + ruido(TOTAL + 1, 12) * 0.3
amb = amb[:N] if len(amb) >= N else np.pad(amb, (0, N - len(amb)))
pista += amb / (np.abs(amb).max() + 1e-6) * 0.08
for _ in range(10):
    mezclar(pista, ding() * 0.07, rng.uniform(1, TOTAL - 1))
for p in plan:
    if p["tipo"] == "titulo":
        mezclar(pista, boom() * 0.8, p["t0"])
    if p["tipo"] == "rebobina":
        mezclar(pista, rebobinado() * 0.6, p["t0"])
    if p["tipo"] == "reparto":
        for k in range(6):
            mezclar(pista, whoosh(0.18) * 0.35, p["t0"] + k * 0.2)
            mezclar(pista, golpe_carta() * 0.3, p["t0"] + k * 0.2 + 0.15)
    if p["tipo"] == "pensamiento":
        ruta = f"{VOCES}/{p.get('i', -1):02d}.wav" if VOCES else ""
        if ruta and os.path.exists(ruta):
            with wave.open(ruta) as w:
                v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            v = pb(v, 3) * 0.75 + v * 0.25
            mezclar(voz, v * 0.9, p["voz0"], 10 ** (2.5 / 20))
        else:
            mezclar(pista, tecleo(1.8) * 0.22, p["t0"] + 0.25)
    if p["tipo"] == "sena":
        mezclar(pista, ding(1760) * 0.4, p["t0"] + 0.1)
    if p["tipo"] == "cierre":
        mezclar(pista, boom() * 0.7, p["t0"])
        mezclar(pista, uuuh(2.0) * 0.4, p["t0"] + 0.1)
    if p["tipo"] in ("linea", "cold"):
        if p.get("canto"):
            mezclar(pista, boom() * 0.75, p["t0"])
        if p.get("canto") in ("VALE CUATRO", "FALTA ENVIDO"):
            mezclar(pista, uuuh() * 0.4, p["t0"] + 0.3)
        if "tira" in p:
            mezclar(pista, whoosh() * 0.5, p["t_tiro"])
            mezclar(pista, golpe_carta() * 0.9, p["t_tiro"] + p["dur_vuelo"] - 0.03)
        if p.get("mostrar"):
            mezclar(pista, boom(60) * 0.8, p["t1"] - 2.6 + 1.0)
        if p.get("puntos_nuevos"):
            mezclar(pista, ding() * 0.5, p["t1"] - 0.8)
        if VOCES:
            with wave.open(f"{VOCES}/{p['i']:02d}.wav") as w:
                v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            mezclar(voz, v, p["voz0"], 10 ** (2.5 / 20))   # voces 2,5 dB arriba
# ducking: la música baja cuando hablan
env_v = pb(np.abs(voz), int(0.08 * SR))
env_v = env_v / (np.percentile(env_v[env_v > 1e-4], 95) + 1e-6) if (env_v > 1e-4).any() else env_v
duck = 1 - 0.6 * np.clip(env_v * 1.5, 0, 1)
duck = pb(pb(duck, int(0.12 * SR)), int(0.12 * SR))
pista += voz + musica * 0.22 * duck
# limitador: ganancia que baja rápido y se recupera lento, techo -1 dBFS

techo = 10 ** (-1 / 20)
pista = pista / (np.percentile(np.abs(pista), 99.7) + 1e-6) * techo * 0.9
blo = 480
g = np.ones(N, np.float32); act = 1.0
for i in range(0, N, blo):
    m = np.abs(pista[i:i + blo]).max() if i < N else 0
    obj = min(1.0, techo / (m + 1e-9))
    act = obj if obj < act else act + (obj - act) * 0.02
    g[i:i + blo] = act
pista = np.clip(pista * pb(g, blo), -techo, techo)
wav = f"{B}/_audio_rev.wav"
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((pista * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ video
PRESET = os.environ.get("PRESET", "slow")
CRF = os.environ.get("CRF", "16")
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", PRESET, "-crf", CRF, "-pix_fmt", "yuv420p",
                       "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", SALIDA], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait()
PROB_ACT[0] = 50.0
os.makedirs(f"{B}/control", exist_ok=True)
for k, p in enumerate(plan):
    cuadro(int((p["t0"] + (p["t1"] - p["t0"]) * 0.65) * FPS)).save(f"{B}/control/{k:02d}.jpg", quality=80)
print("LISTO", f"{TOTAL:.1f}s")
