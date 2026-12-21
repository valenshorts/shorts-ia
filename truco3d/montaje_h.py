"""Montaje HORIZONTAL (1920x1080) de los videos de truco 3D, estilo "truco en el patio" (referencia: Santi Fiorino).

Comparte con montaje.py las voces, las imágenes, los sonidos y la música (copiados acá).
Uso: python3 montaje_h.py salida.mp4 [carpeta_voces]  (lo llama hacer.py cuando el guion tiene "formato": "h")
Diferencias con el vertical:
  - Paneles a los costados con las 3 cartas de cada uno (las jugadas, apagadas) y el anotador con palitos arriba.
  - Pensamientos CON VOZ: plano punto de vista (el rival enfrente y las cartas propias en primer plano) + globo.
  - Relator (quien="narrador") con planos del patio y rótulos de presentación (m00).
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
W, H, FPS, SR = 1920, 1080, 30, 48000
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
MINIMAL = G.get("estilo", "") == "minimal"
def fz(p, s, peso=None):
    if MINIMAL and p in (F_ANTON, F_ARCH):      # una sola familia: Montserrat (800 títulos, 700 rótulos)
        p, s, peso = F_MONT, int(s * (0.78 if p == F_ANTON else 0.92)), (800 if p == F_ANTON else 700)
    k = (p, s, peso)
    if k not in FC:
        FC[k] = fuente(p, s, peso)
    return FC[k]

if MINIMAL:
    # nada de contornos negros gruesos: sombra corrida y apenas un filo
    _texto_orig = ImageDraw.ImageDraw.text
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

def pensar(q, texto, clave, est_, pose, pr):
    """Pensamiento con voz: dura lo que dura la voz (más un respiro)."""
    global t
    d = dur_voz(clave, texto) if str(clave) in tiempos else 0.5 + 0.32 * len(texto.split())
    item = {"tipo": "pensamiento", "quien": q, "texto": texto, "i": clave, "t0": t, "voz0": t + 0.25, "t1": t + d + 0.55,
            "est": est_, "pose": dict(pose, mirada=1), "puntos": dict(puntos), "prob": pr}
    plan.append(item)
    t = item["t1"]

for i, e in enumerate(EV):
    if e.get("tipo") == "titulo":
        plan.append({"tipo": "titulo", "t0": t, "t1": t + G.get("dur_titulo", 1.4), "est": 0, "puntos": dict(puntos), "prob": prob_en(0)})
        t += G.get("dur_titulo", 1.4)
        continue
    if e.get("tipo") == "cierre":
        plan.append({"tipo": "cierre", "t0": t, "t1": t + 3.2, "est": 6, "puntos": dict(puntos), "prob": 100})
        t += 3.2
        continue
    q = e["quien"]
    pr = prob_en(i)
    if q == "narrador":
        d = dur_voz(i, e["texto"])
        plan.append({"tipo": "narra", "i": i, "quien": q, "texto": e["texto"], "t0": t, "voz0": t + 0.15, "t1": t + d + 0.45,
                     "est": 0, "plano": e.get("plano", "wide_pre"), "rotulo": e.get("rotulo"), "puntos": dict(puntos), "prob": 50})
        t += d + 0.45
        continue
    if e.get("pensamiento_antes"):
        pensar(q, e["pensamiento_antes"], 300 + i, est, e.get("pose", {}), pr)
    d = dur_voz(i, e["texto"])
    p = {"tipo": "linea", "i": i, "quien": q, "texto": e["texto"], "t0": t, "voz0": t + 0.05, "est": est,
         "pose": e.get("pose", {}), "canto": e.get("canto"), "puntos": dict(puntos), "env": envolvente(i), "prob": pr,
         "tension": e.get("tension", 0)}
    largo = d + 0.22
    if e.get("accion") == "tirar":
        p["tira"] = e["carta"]
        p["lenta"] = e.get("lenta", 0)
        p["t_tiro"] = t + max(0.45, d * (0.25 if p["lenta"] else 0.35))
        vuelo = 2.2 if p["lenta"] else 0.7
        p["dur_vuelo"] = vuelo
        largo = max(largo, (p["t_tiro"] - t) + vuelo + (0.9 if p["lenta"] else 0.5))
        est += 1
        p["est_post"] = est
    if e.get("canto"):
        largo = max(largo, 1.4)
    if e.get("tension"):
        largo += 0.5
    p["t1"] = t + largo
    plan.append(p)
    t += largo
    if e.get("puntos"):
        for k, v in e["puntos"].items():
            puntos[k] = min(G.get("a_cuantos", 30), puntos[k] + v)
        p["puntos_nuevos"] = dict(puntos)
    if e.get("pensamiento"):
        pensar(q, e["pensamiento"], 600 + i, est, e.get("pose", {}), pr)
    if e.get("accion") == "repartir":
        plan.append({"tipo": "reparto", "t0": t, "t1": t + 1.5, "est": 0, "puntos": dict(puntos), "prob": pr})
        t += 1.5
if G.get("intro"):
    plan.append({"tipo": "portada", "t0": t, "t1": t + 2.6, "est": 0, "puntos": dict(puntos), "prob": 50})
    t += 2.6
TOTAL = t
# Valentín 15/12: las cartas de cada uno se muestran en pantalla recién cuando terminó el reparto (las 3 a cada uno).
# Ventana sin cartas: desde el título de la mano hasta el final del plano de reparto (el cold open no cuenta).
_tit = next((p["t0"] for p in plan if p["tipo"] == "titulo"), 0.0)
_rep = next((p["t1"] for p in plan if p["tipo"] == "reparto"), None)
T_SIN_CARTAS = (_tit, _rep) if _rep is not None else (0.0, 0.0)
def alfa_cartas(tt):
    """0 = todavía se está repartiendo (no se muestran), 1 = ya las tienen; aparecen con un fundido corto."""
    a, b = T_SIN_CARTAS
    if a <= tt < b:
        return 0.0
    return min(1.0, max(0.0, (tt - b) / 0.3)) if tt >= b and b > 0 else 1.0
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
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BICUBIC if MINIMAL else Image.BILINEAR)


# ------------------------------------------------------------------ gráficos (horizontal)
CARTA_IM = {n: Image.open(f"{CARTAS}/{n}.png").convert("RGBA") for n in sum(G["manos"].values(), [])}
CARTA_MINI = {n: c.resize((74, 114), Image.LANCZOS) for n, c in CARTA_IM.items()}
CARTA_POV = {n: c.resize((250, 385), Image.LANCZOS) for n, c in CARTA_IM.items()}
GAN = G.get("ganador", "claude")
SUB_CX, SUB_W = 960, 1380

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


def palitos(d, x, y, n, col, s=26, g=12, w=5):
    """Anotador de truco: cuadraditos de 5 fósforos (4 lados + diagonal)."""
    for k in range(math.ceil(n / 5)):
        m = min(5, n - 5 * k)
        bx = x + (k % 2) * (s + g)
        by = y + (k // 2) * (s + g)
        lados = [(bx, by, bx + s, by), (bx + s, by, bx + s, by + s), (bx + s, by + s, bx, by + s), (bx, by + s, bx, by), (bx, by, bx + s, by + s)]
        for j in range(m):
            d.line(lados[j], fill=col, width=w)

def anotador(lz, p, t):
    """Pizarrita arriba al centro: CLAUDE | GPT con palitos (como se anota en la mesa) y el número chiquito."""
    d = ImageDraw.Draw(lz)
    pts, nuevos = dict(p["puntos"]), p.get("puntos_nuevos")
    pop = {}
    if nuevos and t > p["t1"] - 1.3:
        k = min((t - (p["t1"] - 1.3)) / 0.3, 1)
        for q in pts:
            if nuevos[q] != p["puntos"][q]:
                pop[q] = k
                if k >= 0.5:
                    pts[q] = nuevos[q]
    x0, y0, x1, y1 = 800, 22, 1120, 196
    caja(lz, (x0, y0, x1, y1), (22, 30, 26, 225), r=18, outline=(150, 110, 70, 255), w=5)
    d.line((960, y0 + 14, 960, y1 - 14), fill=(235, 235, 225, 200), width=3)
    d.line((x0 + 16, y0 + 50, x1 - 16, y0 + 50), fill=(235, 235, 225, 200), width=3)
    texto_c(d, 880, y0 + 10, "CLAUDE", fz(F_ARCH, 24), COL["claude"])
    texto_c(d, 1040, y0 + 10, "GPT", fz(F_ARCH, 24), COL["gpt"])
    for q, cx in (("claude", 880), ("gpt", 1040)):
        n = pts[q]
        cols = min(2, math.ceil(n / 5)) or 1
        ancho = cols * 26 + (cols - 1) * 12
        palitos(d, cx - ancho / 2 - 18, y0 + 64, n, (240, 236, 220))
        esc = 1 + 0.6 * math.sin(math.pi * pop[q]) if q in pop else 1.0
        fn = fz(F_ANTON, int(34 * esc))
        tx = str(n)
        d.text((cx + 34 - d.textlength(tx, font=fn) / 2, y0 + 70 - 10 * (esc - 1)), tx, font=fn, fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    texto_c(d, 960, y1 + 6, f"A {G.get('a_cuantos', 15)}", fz(F_ARCH, 20), (255, 255, 255, 210), 3)
    for q, k in pop.items():
        if k > 0.3:
            tx = f"+{nuevos[q] - p['puntos'][q]}"
            fx = fz(F_ANTON, 80)
            xx = x0 - 30 - d.textlength(tx, font=fx) if q == "claude" else x1 + 30
            d.text((xx, y0 + 40), tx, font=fx, fill=COL[q] + (int(255 * min(1, (k - 0.3) * 4)),), stroke_width=5, stroke_fill=(0, 0, 0))

PAPEL = None
def papel(w, h):
    """Hojita de anotador: papel crema con renglones finos y un borde apenas más oscuro."""
    rnd = random.Random(7)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=(246, 240, 224, 245))
    a = np.asarray(im).astype(np.int16)
    ruido = np.random.default_rng(3).normal(0, 4, (h, w, 1)).astype(np.int16)
    a[..., :3] = np.clip(a[..., :3] + ruido, 0, 255)
    im = Image.fromarray(a.astype(np.uint8), "RGBA")
    d = ImageDraw.Draw(im)
    for y in range(58, h - 8, 26):
        d.line((12, y, w - 12, y), fill=(150, 175, 205, 70), width=1)
    d.line((w // 2, 14, w // 2, h - 14), fill=(60, 60, 70, 150), width=2)
    d.line((14, 50, w - 14, 50), fill=(60, 60, 70, 150), width=2)
    return im

def _fosforo(d, a, b, k, rnd, tinta):
    """Un fósforo dibujado: palito de madera con la cabeza roja; k (0-1) = cuánto ya se dibujó."""
    (x0, y0), (x1, y1) = a, b
    x1, y1 = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    j = rnd.uniform(-1.2, 1.2)
    d.line((x0, y0 + j, x1, y1 - j), fill=(120, 88, 48, 255), width=8)
    d.line((x0, y0 + j, x1, y1 - j), fill=(214, 178, 120, 255), width=5)
    if k >= 1:
        d.ellipse((x1 - 6, y1 - j - 6, x1 + 6, y1 - j + 6), fill=(178, 44, 32, 255))

def fosforos(d, x, y, n, nuevo_k=1.0, nuevos=0, s=40, g=14):
    """Cuadraditos de 5 (4 lados + la diagonal), de a dos por fila, como en la mesa. Los últimos `nuevos`
    palitos se van dibujando con nuevo_k."""
    rnd = random.Random(int(x) * 7 + 3)
    for i in range(n):
        k_, j = divmod(i, 5)
        bx = x + (k_ % 2) * (s + g)
        by = y + (k_ // 2) * (s + g)
        lados = [((bx, by), (bx + s, by)), ((bx + s, by), (bx + s, by + s)), ((bx + s, by + s), (bx, by + s)),
                 ((bx, by + s), (bx, by)), ((bx, by), (bx + s, by + s))]
        kk = nuevo_k if i >= n - nuevos else 1.0
        if kk > 0:
            _fosforo(d, *lados[j], kk, rnd, None)

def anotador_papel(lz, p, t):
    global PAPEL
    pts, nuevos = dict(p["puntos"]), p.get("puntos_nuevos")
    x0, y0, w, h = 800, 18, 320, 196
    if PAPEL is None:
        PAPEL = papel(w, h)
    sombra = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0))
    ImageDraw.Draw(sombra).rounded_rectangle((15, 19, w + 15, h + 19), radius=12, fill=(0, 0, 0, 90))
    lz.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(7)), (x0 - 15, y0 - 15))
    lz.alpha_composite(PAPEL, (x0, y0))
    d = ImageDraw.Draw(lz)
    tinta = (40, 42, 52)
    f = fz(F_MONT, 22, 700)
    for q, cx in (("claude", x0 + w * 0.25), ("gpt", x0 + w * 0.75)):
        nom = "CLAUDE" if q == "claude" else "CHATGPT"
        _texto_c_simple(d, cx, y0 + 15, nom, f, COL[q])
    k_dib, add = 1.0, {}
    if nuevos and t > p["t1"] - 1.3:
        k_dib = min((t - (p["t1"] - 1.3)) / 0.7, 1)
        add = {q: nuevos[q] - p["puntos"][q] for q in pts if nuevos[q] != p["puntos"][q]}
        for q in add:
            pts[q] = nuevos[q]
    for q, cx in (("claude", x0 + w * 0.25), ("gpt", x0 + w * 0.75)):
        n = pts[q]
        fosforos(d, cx - 54, y0 + 64, n, k_dib, add.get(q, 0))
        tx = str(n)
        fn = fz(F_MONT, 20, 600)
        d.text((cx + 66 - d.textlength(tx, font=fn), y0 + h - 30), tx, font=fn, fill=tinta + (170,))
    fa = fz(F_MONT, 18, 600)
    _texto_c_simple(d, x0 + w / 2, y0 + h + 8, f"A {G.get('a_cuantos', 15)}", fa, (255, 255, 255, 200))
    for q, v in add.items():
        al = int(255 * min(1, k_dib * 3) * (1 if k_dib < 1 else max(0, 1 - (t - (p["t1"] - 0.6)) / 0.6)))
        tx = f"+{v}"
        fx = fz(F_MONT, 54, 800)
        xx = x0 - 24 - d.textlength(tx, font=fx) if q == "claude" else x0 + w + 24
        _texto_orig_o_normal(d, (xx, y0 + 56), tx, fx, COL[q] + (max(0, al),))

def _texto_c_simple(d, x, y, txt, f, fill):
    tw = d.textlength(txt, font=f)
    _texto_orig_o_normal(d, (x - tw / 2, y), txt, f, fill)

def _texto_orig_o_normal(d, xy, txt, f, fill):
    (_texto_orig if MINIMAL else ImageDraw.ImageDraw.text)(d, xy, txt, fill=fill, font=f)

def paneles(lz, vistas, quien_habla=None, alfa=1.0):
    """A cada costado: el nombre y las 3 cartas de cada uno (las tiradas, apagadas). El espectador ve todo.
    alfa 0 = todavía se reparte: el recuadro va vacío (las cartas aparecen cuando las tienen los dos)."""
    d = ImageDraw.Draw(lz)
    for q, x0 in (("claude", 34), ("gpt", 1920 - 34 - 3 * 84 - 12)):
        x1 = x0 + 3 * 84 + 12
        borde = COL[q] + (255,) if q == quien_habla else (255, 255, 255, 60)
        if MINIMAL:
            caja(lz, (x0, 22, x1, 196), (10, 10, 12, 110), r=16, outline=borde if q == quien_habla else (255, 255, 255, 35),
                 w=3 if q == quien_habla else 1)
        else:
            caja(lz, (x0, 22, x1, 196), (10, 10, 12, 175), r=18, outline=borde, w=4 if q == quien_habla else 2)
        nom = "CLAUDE" if q == "claude" else "CHATGPT"
        d.text((x0 + 16, 30), nom, font=fz(F_ARCH, 26), fill=COL[q], stroke_width=2, stroke_fill=(0, 0, 0))
        if G.get("mano") == q:
            f = fz(F_ARCH, 16); tw = d.textlength("MANO", font=f)
            caja(lz, (x1 - tw - 30, 34, x1 - 12, 58), AMARILLO + (255,), r=10)
            d.text((x1 - tw - 21, 36), "MANO", font=f, fill=(15, 15, 15))
        if alfa <= 0:
            continue
        for i, n in enumerate(G["manos"][q]):
            c = CARTA_MINI[n]
            k = (0.28 if n in vistas else 1.0) * alfa
            if k < 1:
                c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v, k=k: int(v * k)))
            lz.alpha_composite(c, (x0 + 12 + i * 84, 72))

def subtitulo(lz, p, t, col_txt=None):
    """Montserrat 900, máx. 2 líneas abajo al centro, karaoke amarillo, color = quién habla."""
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
            activa = -2 if activa == len(ws) - 1 else activa
    else:
        activa = int(max(0, tl) / 0.3)
    activa = min(activa, len(pal) - 1) if activa != -2 else -2
    dichas = len(pal) if activa == -2 else max(1, activa + 1)
    d = ImageDraw.Draw(lz)
    f = fz(F_MONT, 52, 900)
    lineas = cortar_lineas(d, pal, f, SUB_W)
    ref = len(pal) - 1 if activa == -2 else max(0, activa)
    li_act = next(i for i, ln in enumerate(lineas) if ref in ln)
    ini = min(max(0, li_act - (li_act % 2)), max(0, len(lineas) - 2))
    vis = lineas[ini:ini + 2]
    y0 = 1024 - len(vis) * 66
    base_col = col_txt or COL.get(q, (255, 255, 255))
    for li, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = SUB_CX - d.textlength(frase, font=f) / 2
        for k in ln:
            if k == activa:
                col = AMARILLO
            elif k < dichas:
                col = tuple(min(255, int(c * 0.35 + 255 * 0.65)) for c in base_col)
            else:
                col = base_col + (110,)
            d.text((x, y0 + li * 66), pal[k], font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
            x += d.textlength(pal[k] + " ", font=f)

def canto(lz, p, t):
    c = p.get("canto")
    if not c:
        return
    k = min(max((t - p["t0"]) / 0.18, 0), 1)
    if k <= 0:
        return
    e = 1 - (1 - k) ** 3
    base = 190 if len(c) < 9 else 160 if len(c) < 13 else 140
    fs = int(base * (1.5 - 0.5 * e))
    txt = f"¡{c}!"
    d = ImageDraw.Draw(lz)
    f = fz(F_ANTON, fs)
    while d.textlength(txt, font=f) > 1500 and fs > 70:
        fs -= 6; f = fz(F_ANTON, fs)
    tw = d.textlength(txt, font=f)
    d.text((960 - tw / 2, 900 - fs * 0.9), txt, font=f, fill=COL[p["quien"]] + (int(255 * min(1, k * 2)),), stroke_width=12, stroke_fill=(0, 0, 0))

def globo(lz, p, t):
    """Globo de pensamiento del lado del que piensa (sin tapar la cara del rival); el texto aparece al ritmo de la voz."""
    q, texto = p["quien"], p["texto"]
    texto = texto[0].upper() + texto[1:]
    k = min((t - p["t0"]) / 0.2, 1)
    d = ImageDraw.Draw(lz)
    f = fz(F_MONT, 40, 700)
    pal = texto.split()
    x0, x1 = (60, 740) if q == "claude" else (1180, 1860)
    lineas = cortar_lineas(d, pal, f, x1 - x0 - 80)
    y0 = 250
    y1 = y0 + 78 + len(lineas) * 52
    cxp = x1 - 120 if q == "claude" else x0 + 120
    for cx, cy, r in ((cxp, y1 + 32, 20), (cxp + (40 if q == "claude" else -40), y1 + 74, 12)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(250, 250, 248, int(235 * k)))
    caja(lz, (x0, y0, x1, y1), (250, 250, 248, int(238 * k)), r=50, outline=COL[q] + (int(255 * k),), w=4)
    d.text((x0 + 40, y0 + 18), ("CLAUDE" if q == "claude" else "CHATGPT") + " piensa…", font=fz(F_ARCH, 26), fill=COL[q] + (int(255 * k),))
    tl = t - p["voz0"]
    if str(p["i"]) in tiempos:
        ws = tiempos[str(p["i"])]["palabras"]
        n = len([1 for a, b, w in ws if a <= tl + 0.05])
    else:
        n = int(max(0, tl) / 0.28) + 1
    for li, ln in enumerate(lineas):
        x = x0 + 40
        for j in ln:
            a = 255 if j < n else 70
            d.text((x, y0 + 64 + li * 52), pal[j], font=f, fill=(30, 30, 35, int(a * k)))
            x += d.textlength(pal[j] + " ", font=f)

def mano_pov(lz, q, sin, t_rel):
    """Las cartas del que piensa, en primer plano abajo, como si las tuviera en la mano."""
    quedan = [n for n in G["manos"][q] if n not in sin]
    if not quedan:
        return
    k = min(max(t_rel / 0.25, 0), 1)
    e = 1 - (1 - k) ** 3
    n = len(quedan)
    for i, c in enumerate(quedan):
        rel = i - (n - 1) / 2
        im = CARTA_POV[c].rotate(-rel * 11, expand=True, resample=Image.BICUBIC)
        x = 960 + rel * 190 - im.width / 2
        y = 690 + abs(rel) * 26 + (1 - e) * 260 + 6 * math.sin(t_rel * 1.7 + i)
        lz.alpha_composite(im, (int(x), int(y)))

def rotulo(lz, r, tl):
    """Zócalo de presentación (abajo a la izquierda o a la derecha según el jugador)."""
    k = min(max(tl / 0.35, 0), 1)
    e = 1 - (1 - k) ** 3
    d = ImageDraw.Draw(lz)
    q = r["q"]
    f1, f2 = fz(F_ANTON, 110), fz(F_MONT, 40, 800)
    w = max(d.textlength(r["l1"], font=f1), d.textlength(r["l2"], font=f2)) + 80
    x0 = 1920 - 90 - w if q == "claude" else 90          # del lado contrario a la cara
    x0 += (1 if q == "claude" else -1) * (1 - e) * 500
    caja(lz, (x0, 640, x0 + w, 840), (12, 12, 14, int(215 * k)), r=22)
    caja(lz, (x0, 640, x0 + 16, 840), COL[q] + (int(255 * k),), r=6)
    d.text((x0 + 44, 640), r["l1"], font=f1, fill=COL[q] + (int(255 * k),))
    d.text((x0 + 44, 776), r["l2"], font=f2, fill=(255, 255, 255, int(255 * k)))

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


def jug_vis(est):
    return orden[:est]

def cuadro(n):
    tt = n / FPS
    p = next((x for x in plan if x["t0"] <= tt < x["t1"]), plan[-1])
    tl = tt - p["t0"]
    dur = p["t1"] - p["t0"]
    est = p["est"]
    shake, tension, brillo = 0, 0.0, 1.0
    tipo = p["tipo"]
    if tipo == "linea":
        q = p["quien"]
        if p.get("tension"):
            tension = 1.0
        if "tira" in p and tt >= p["t_tiro"]:
            ft = (tt - p["t_tiro"]) / p["dur_vuelo"]
            if ft < 1:
                nfr = 24 if p.get("lenta") else 9
                base = img(f"vuelo_{p['tira']}_{min(nfr - 1, int(ft * nfr))}")
                if p.get("lenta"):
                    base = zoom(base, 1.0 + 0.08 * ft)
            else:
                ex = (tt - p["t_tiro"] - p["dur_vuelo"])
                nombre = f"baja_J{p['est_post']}" if p.get("lenta") else f"mesa_J{p['est_post']}"
                base = zoom(img(nombre), 1.0 + 0.04 * min(1, ex))
                if ex < 0.25:
                    shake = (20 if p.get("lenta") else 9) * (1 - ex / 0.25)
        elif p.get("tension") and tt > p["t1"] - 0.5:
            otro = "gpt" if q == "claude" else "claude"
            base = zoom(cu(otro, est, {"sudor": 1, "mirada": 1}, 0), 1.08 + 0.05 * (tt - (p["t1"] - 0.5)))
        else:
            z = 1.02 + 0.04 * tl / max(0.5, dur)
            if p.get("canto"):
                z += 0.1 * max(0, 1 - tl / 0.25) + 0.04
                brillo = 1.5 if n - int(p["t0"] * FPS) < 2 else 1.0
            lado = 0.5 + (0.02 if (p.get("i", 0) % 2) else -0.02) * tl / max(0.5, dur)
            base = zoom(cu(q, est, p["pose"], boca(p, tt)), z, lado, 0.5)
        if p.get("canto") and tl < 0.3:
            shake = max(shake, 14 * (1 - tl / 0.3))
    elif tipo == "titulo":
        base = zoom(img("wide_pre"), 1.12 - 0.08 * (tl / dur), 0.5, 0.45)
    elif tipo == "portada":
        base = zoom(img("wide_D0"), 1.0 + 0.06 * (tl / dur), 0.5, 0.5)
    elif tipo == "reparto":
        base = zoom(img(f"reparto_{min(13, int(tl / dur * 14))}"), 1.06, 0.5, 0.5)
    elif tipo == "narra":
        pl = p["plano"]
        if pl.startswith("cu_"):
            q = pl[3:]
            habla = 1 if int(tl * 6) % 2 and 0.4 < tl < dur - 0.3 else 0
            base = zoom(cu(q, 0, {"sonrisa": 1}, habla * 0), 1.04 + 0.06 * tl / dur)
        elif pl == "mesa":
            base = zoom(img("mesa_J0"), 1.02 + 0.08 * tl / dur)
        else:
            base = zoom(img("wide_pre"), 1.18 - 0.14 * tl / dur, 0.5, 0.45)
    elif tipo == "pensamiento":
        nombre = f"pov_{p['quien']}_J{est}"
        base = zoom(img(nombre), 1.04 + 0.04 * tl / dur, 0.5, 0.42) if os.path.exists(f"{R}/{nombre}.png") \
            else zoom(cu(p["quien"], est, p["pose"], 0), 1.06 + 0.05 * tl / dur)
        brillo = 0.82
    elif tipo == "cierre":
        salto = int(tl * 4) % 2 == 0 and tl < 2.0
        base = zoom(img("wide_final" if salto else "wide_final2"), 1.04 + 0.08 * tl / dur, 0.5, 0.48)
    if shake:
        base = zoom(base, 1.04, dx=random.uniform(-shake, shake), dy=random.uniform(-shake, shake))
    base = grado(base, tension, brillo, tt)
    lz = base.convert("RGBA")
    g = Image.linear_gradient("L").resize((W, 260)).point(lambda v: int((255 - v) * 0.45))
    capa = Image.new("RGBA", (W, 260), (0, 0, 0, 255)); capa.putalpha(g)
    lz.alpha_composite(capa, (0, 0))
    g = Image.linear_gradient("L").resize((W, 330)).point(lambda v: int(v * 0.6))
    capa = Image.new("RGBA", (W, 330), (0, 0, 0, 255)); capa.putalpha(g)
    lz.alpha_composite(capa, (0, H - 330))
    d = ImageDraw.Draw(lz)
    if tipo in ("linea", "pensamiento", "reparto"):
        (anotador_papel if MINIMAL else anotador)(lz, p, tt)
        vis_p = jug_vis(p.get("est_post", est) if ("tira" in p and tt >= p.get("t_tiro", 1e9)) else est)
        paneles(lz, vis_p, p.get("quien"), alfa_cartas(tt))
    if tipo == "linea":
        if p.get("canto"):
            canto(lz, p, tt)            # Valentín 15/12: con el cartel grande del canto NO va subtítulo (toda la línea)
        else:
            subtitulo(lz, p, tt)
    elif tipo == "pensamiento":
        mano_pov(lz, p["quien"], jug_vis(est), tl)
        globo(lz, p, tt)
    elif tipo == "narra":
        if p.get("rotulo"):
            rotulo(lz, p["rotulo"], tl - 0.2)
        subtitulo(lz, p, tt, col_txt=(255, 255, 255))
    elif tipo == "titulo":
        k = min(tl / 0.3, 1)
        texto_c(d, 960, 330 + (1 - k) * 50, G.get("titulo_mano", ""), fz(F_ANTON, 210), (255, 255, 255, int(255 * k)), 12)
        pi = G["puntos_inicio"]
        texto_c(d, 960, 600, f"CLAUDE {pi['claude']}  ·  {pi['gpt']} GPT", fz(F_ANTON, 100), AMARILLO + (int(255 * k),), 8)
        if G.get("subtitulo"):
            texto_c(d, 960, 740, G["subtitulo"], fz(F_ARCH, 52), (255, 255, 255, int(255 * k)), 5)
    elif tipo == "portada":
        k = min(tl / 0.35, 1)
        texto_c(d, 960, 250 + (1 - k) * 60, "TRUCO EN EL PATIO", fz(F_ANTON, 190), (255, 255, 255, int(255 * k)), 12)
        texto_c(d, 650, 500, "CLAUDE", fz(F_ANTON, 120), COL["claude"] + (int(255 * k),), 9)
        texto_c(d, 960, 520, "vs", fz(F_ANTON, 80), (255, 255, 255, int(255 * k)), 7)
        texto_c(d, 1290, 500, "CHATGPT", fz(F_ANTON, 120), COL["gpt"] + (int(255 * k),), 9)
        texto_c(d, 960, 690, "A 15 · SIN FLOR · CARTAS REALES AL AZAR", fz(F_ARCH, 44), AMARILLO + (int(255 * k),), 5)
    elif tipo == "cierre":
        k = min(tl / 0.3, 1)
        ci = G.get("cierre", {})
        texto_c(d, 960, 190, ci.get("linea1", "GANÓ " + NOMBRE[GAN]), fz(F_ANTON, 170), COL[GAN] + (int(255 * k),), 12)
        texto_c(d, 960, 400, ci.get("linea2", ""), fz(F_ANTON, 120), (255, 255, 255, int(255 * k)), 10)
        if tl > 0.5 and ci.get("pregunta"):
            txt = ci["pregunta"]
            f = fz(F_ARCH, 52)
            tw = d.textlength(txt, font=f)
            caja(lz, (960 - tw / 2 - 30, 580, 960 + tw / 2 + 30, 668), AMARILLO + (255,), r=40)
            d.text((960 - tw / 2, 594), txt, font=f, fill=(15, 15, 15))
        for j, txt in enumerate([G.get("creditos", "Diálogos escritos para el video · cartas al azar"),
                                 "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"]):
            f = fz(F_MONT, 26, 600)
            tw = d.textlength(txt, font=f)
            caja(lz, (960 - tw / 2 - 16, 950 + j * 50, 960 + tw / 2 + 16, 990 + j * 50), (0, 0, 0, 190), r=18)
            d.text((960 - tw / 2, 955 + j * 50), txt, font=f, fill=(225, 225, 230))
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


def pajaro():
    n = int(rng.uniform(0.08, 0.2) * SR); tt = np.arange(n) / SR
    f0 = rng.uniform(2600, 4200)
    f = f0 + rng.uniform(-900, 900) * np.sin(np.pi * tt / tt[-1]) + 400 * np.sin(2 * np.pi * rng.uniform(18, 30) * tt)
    s = np.sin(np.cumsum(2 * np.pi * f / SR)) * np.sin(np.pi * tt / tt[-1]) ** 2
    return s.astype(np.float32)
def oscuro(x):
    """Voz de pensamiento: un poco más cerca y apagada (sin reverb)."""
    y = pb(x, 3) * 0.75 + x * 0.25
    return (y / (np.abs(y).max() + 1e-6) * np.abs(x).max()).astype(np.float32)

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

for p in plan:
    if p.get("lenta"):
        a, b = int(p["t_tiro"] * SR), int((p["t_tiro"] + p["dur_vuelo"]) * SR)
        musica[a:b] *= 0.1
        for k in range(3):
            mezclar(pista, latido() * 0.9, p["t_tiro"] + k * 0.7)
        mezclar(pista, boom(38) * 0.95, p["t_tiro"] + p["dur_vuelo"])
    if p["tipo"] in ("cierre", "portada"):
        n_ = int(2.5 * SR); tt = np.arange(n_) / SR
        acorde = sum(np.sin(2 * np.pi * f * tt) for f in (261.6, 329.6, 392, 523.2)) * np.exp(-tt * 2.0)
        mezclar(pista, (acorde / 4).astype(np.float32), p["t0"], 0.55)
# patio: viento suave y pajaritos
amb = ruido(TOTAL + 1, 120) + ruido(TOTAL + 1, 30) * 0.2
amb = amb[:N] if len(amb) >= N else np.pad(amb, (0, N - len(amb)))
pista += amb / (np.abs(amb).max() + 1e-6) * 0.05
tp = 0.5
while tp < TOTAL - 1:
    for k in range(int(rng.integers(1, 4))):
        mezclar(pista, pajaro() * 0.035, tp + k * rng.uniform(0.12, 0.25))
    tp += rng.uniform(2.5, 7)
for p in plan:
    if p["tipo"] == "titulo":
        mezclar(pista, boom() * 0.7, p["t0"])
    if p["tipo"] == "portada":
        mezclar(pista, boom() * 0.8, p["t0"])
    if p["tipo"] == "reparto":
        for k in range(6):
            mezclar(pista, whoosh(0.18) * 0.35, p["t0"] + k * 0.2)
            mezclar(pista, golpe_carta() * 0.3, p["t0"] + k * 0.2 + 0.15)
    if p["tipo"] == "pensamiento":
        mezclar(pista, whoosh(0.5) * 0.18, p["t0"])
    if p["tipo"] == "cierre":
        mezclar(pista, boom() * 0.7, p["t0"])
    if p["tipo"] == "linea":
        if p.get("canto"):
            mezclar(pista, boom() * 0.7, p["t0"])
        if "tira" in p:
            mezclar(pista, whoosh() * 0.5, p["t_tiro"])
            mezclar(pista, golpe_carta() * 0.9, p["t_tiro"] + p["dur_vuelo"] - 0.03)
        if p.get("puntos_nuevos"):
            mezclar(pista, ding() * 0.45, p["t1"] - 0.8)
    if VOCES and p["tipo"] in ("linea", "narra", "pensamiento"):
        ruta = f"{VOCES}/{p['i']:02d}.wav"
        if os.path.exists(ruta):
            with wave.open(ruta) as w:
                v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
            if p["tipo"] == "pensamiento":
                v = oscuro(v) * 0.85
            mezclar(voz, v, p["voz0"], 10 ** (2.5 / 20))
env_v = pb(np.abs(voz), int(0.08 * SR))
env_v = env_v / (np.percentile(env_v[env_v > 1e-4], 95) + 1e-6) if (env_v > 1e-4).any() else env_v
duck = 1 - 0.6 * np.clip(env_v * 1.5, 0, 1)
duck = pb(pb(duck, int(0.12 * SR)), int(0.12 * SR))
pista += voz + musica * 0.2 * duck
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
for n in range(int(TOTAL * FPS) if not os.environ.get("SOLO_CONTROL") else 0):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait()
os.makedirs(f"{B}/control", exist_ok=True)
for k, p in enumerate(plan):
    cuadro(int((p["t0"] + (p["t1"] - p["t0"]) * 0.65) * FPS)).save(f"{B}/control/{k:02d}.jpg", quality=80)
print("LISTO", f"{TOTAL:.1f}s")
