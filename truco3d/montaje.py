"""Montaje de la revancha del truco (1080x1920) con todas las mejoras.

Uso: python3 montaje2.py salida.mp4 [carpeta_voces]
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
def fz(p, s, peso=None):
    k = (p, s, peso)
    if k not in FC:
        FC[k] = fuente(p, s, peso)
    return FC[k]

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
co = G["cold_open"]
eco = EV[co]
dco = dur_voz(co, eco["texto"])
plan.append({"tipo": "cold", "i": co, "quien": eco["quien"], "texto": eco["texto"], "t0": 0.0, "voz0": 0.15,
             "t1": dco + 0.5, "est": 2, "pose": eco.get("pose", {}), "canto": eco.get("canto"), "env": envolvente(co),
             "puntos": dict(puntos), "prob": 50, "tension": 1})
t = dco + 0.5
plan.append({"tipo": "rebobina", "t0": t, "t1": t + 0.9, "est": 2, "puntos": dict(puntos), "prob": 50})
t += 0.9
for i, e in enumerate(EV):
    if e.get("tipo") == "titulo":
        plan.append({"tipo": "titulo", "t0": t, "t1": t + 1.6, "est": 0, "puntos": dict(puntos), "prob": prob_en(0)})
        t += 1.6
        continue
    if e.get("tipo") == "cierre":
        plan.append({"tipo": "cierre", "t0": t, "t1": t + 4.2, "est": 6, "puntos": dict(puntos), "prob": 100})
        t += 4.2
        continue
    q = e["quien"]
    pr = prob_en(i)
    if e.get("pensamiento_antes"):
        plan.append({"tipo": "pensamiento", "quien": q, "texto": e["pensamiento_antes"], "t0": t, "t1": t + 2.1,
                     "est": est, "pose": dict(e.get("pose", {}), mirada=1), "puntos": dict(puntos), "prob": pr})
        t += 2.1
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
            puntos[k] += v
        p["puntos_nuevos"] = dict(puntos)
    if e.get("pensamiento"):
        plan.append({"tipo": "pensamiento", "quien": q, "texto": e["pensamiento"], "t0": t, "t1": t + 2.3,
                     "est": est, "pose": dict(e.get("pose", {}), mirada=1), "puntos": dict(puntos), "prob": prob_en(i + 1) if i + 1 in prob else pr})
        t += 2.3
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

# ------------------------------------------------------------------ gráficos
CARTA_IM = {n: Image.open(f"{CARTAS}/{n}.png").convert("RGBA") for n in sum(G["manos"].values(), [])}
CARTA_CH = {n: c.resize((118, 182), Image.LANCZOS) for n, c in CARTA_IM.items()}

def caja(lz, xy, fill, r=24, outline=None, w=0):
    ImageDraw.Draw(lz).rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)

def palitos(d, x, y, n, col):
    """Anotador de truco: cuadraditos de 5 fósforos (4 lados + diagonal)."""
    s, g = 26, 10
    for k in range(math.ceil(n / 5)):
        m = min(5, n - 5 * k)
        bx = x + k * (s + g)
        lados = [(bx, y, bx + s, y), (bx + s, y, bx + s, y + s), (bx + s, y + s, bx, y + s), (bx, y + s, bx, y), (bx, y, bx + s, y + s)]
        for j in range(m):
            d.line(lados[j], fill=col, width=4)

def marcador(lz, p, t):
    d = ImageDraw.Draw(lz)
    pts = p["puntos"]
    nuevos = p.get("puntos_nuevos")
    ver, pop = dict(pts), {}
    if nuevos and t > p["t1"] - 0.9:
        k = min((t - (p["t1"] - 0.9)) / 0.25, 1)
        for q in ver:
            if nuevos[q] != pts[q]:
                ver[q] = nuevos[q] if k >= 0.5 else pts[q]
                pop[q] = k
    for q, x0 in (("claude", 60), ("gpt", W / 2 + 15)):
        x1 = x0 + W / 2 - 75
        caja(lz, (x0, 100, x1, 250), (15, 15, 18, 220), outline=COL[q] + (255,), w=5)
        d.text((x0 + 22, 114), NOMBRE[q], font=fz(F_ARCH, 32), fill=COL[q])
        palitos(d, x0 + 24, 172, min(ver[q], 30), (235, 225, 205))
        esc = 1 + 0.5 * math.sin(math.pi * pop[q]) if q in pop else 1.0
        fp = fz(F_ANTON, int(96 * esc))
        txt = str(ver[q])
        tw = d.textlength(txt, font=fp)
        d.text((x1 - 22 - tw, 172 - 48 * esc), txt, font=fp, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
        if q in pop and pop[q] > 0.3:
            d.text((x1 - 175, 258), f"+{nuevos[q] - pts[q]}", font=fz(F_ANTON, 76), fill=COL[q], stroke_width=5, stroke_fill=(0, 0, 0))
    tw = d.textlength("A 30", font=fz(F_ARCH, 28))
    caja(lz, (W / 2 - tw / 2 - 14, 236, W / 2 + tw / 2 + 14, 280), AMARILLO + (255,), r=14)
    d.text((W / 2 - tw / 2, 240), "A 30", font=fz(F_ARCH, 28), fill=(15, 15, 15))

PROB_ACT = [50.0]
def barra_prob(lz, objetivo):
    PROB_ACT[0] += (objetivo - PROB_ACT[0]) * 0.12
    v = PROB_ACT[0] / 100
    d = ImageDraw.Draw(lz)
    x0, x1, y = 60, W - 60, 300
    d.text((W / 2 - d.textlength("¿QUIÉN GANA?", font=fz(F_ARCH, 22)) / 2, y), "¿QUIÉN GANA?", font=fz(F_ARCH, 22), fill=(235, 235, 235),
           stroke_width=3, stroke_fill=(0, 0, 0))
    y += 32
    caja(lz, (x0, y, x1, y + 30), (20, 20, 22, 230), r=15)
    xm = x0 + (x1 - x0) * v
    if xm > x0 + 4:
        caja(lz, (x0, y, xm, y + 30), COL["claude"] + (255,), r=15)
    if xm < x1 - 4:
        caja(lz, (xm, y, x1, y + 30), COL["gpt"] + (255,), r=15)
    f = fz(F_ARCH, 22)
    d.text((x0 + 14, y + 2), f"{round(v * 100)}%", font=f, fill=(255, 255, 255))
    tx = f"{round((1 - v) * 100)}%"
    d.text((x1 - 14 - d.textlength(tx, font=f), y + 2), tx, font=f, fill=(255, 255, 255))

def manos(lz, vistas, volando=None, ocultas=False):
    d = ImageDraw.Draw(lz)
    for q, x0 in (("claude", 50), ("gpt", W - 50 - 3 * 106 - 20)):
        quedan = [n for n in G["manos"][q] if n not in vistas and n != volando]
        d.text((x0, 1372), NOMBRE[q], font=fz(F_ARCH, 24), fill=COL[q], stroke_width=3, stroke_fill=(0, 0, 0))
        for i, n in enumerate(quedan):
            c = CARTA_CH[n].rotate((i - (len(quedan) - 1) / 2) * -7, expand=True, resample=Image.BICUBIC)
            lz.alpha_composite(c, (int(x0 + i * 100), int(1406 + abs(i - (len(quedan) - 1) / 2) * 6)))

def subtitulo(lz, p, t):
    q = p["quien"]
    texto = p["texto"]
    for k, v in G.get("censura", {}).items():
        texto = re.sub(k, v, texto, flags=re.I)
    pal = texto.split()
    tl = t - p["voz0"]
    if str(p["i"]) in tiempos:
        ws = tiempos[str(p["i"])]["palabras"]
        dichas = sum(1 for (a, b, w) in ws if a <= tl + 0.04)
        activa = max([k for k, (a, b, w) in enumerate(ws) if a <= tl + 0.04] or [-1])
    else:
        dichas = int(tl / 0.3) + 1
        activa = dichas - 1
    dichas = max(1, min(dichas, len(pal)))
    d = ImageDraw.Draw(lz)
    f = fz(F_MONT, 60, 900)
    lineas, act = [], []
    for w in pal:
        if d.textlength(" ".join(act + [w]), font=f) > W - 170 and act:
            lineas.append(act); act = [w]
        else:
            act.append(w)
    lineas.append(act)
    alto = len(lineas) * 72 + 64
    y0 = 1352 - alto
    caja(lz, (55, y0, W - 55, 1356), (12, 12, 14, 210), outline=COL[q] + (255,), w=4)
    d.text((85, y0 + 12), NOMBRE[q], font=fz(F_ARCH, 28), fill=COL[q])
    k = 0
    for li, ln in enumerate(lineas):
        x = 85
        for w in ln:
            if k == activa:
                col = AMARILLO
            elif k < dichas:
                col = (255, 255, 255)
            else:
                col = (255, 255, 255, 55)
            d.text((x, y0 + 54 + li * 72), w, font=f, fill=col)
            x += d.textlength(w + " ", font=f)
            k += 1

def canto(lz, p, t):
    c = p.get("canto")
    if not c:
        return
    k = (t - p["t0"]) / 0.3
    if k <= 0:
        return
    k = min(k, 1)
    e = 1 - (1 - k) ** 3
    base = 230 if len(c) < 8 else 170 if len(c) < 12 else 140
    fs = int(base * (2.2 - 1.2 * e))
    txt = f"¡{c}!"
    capa = Image.new("RGBA", (W * 2, 620), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    f = fz(F_ANTON, fs)
    tw = dc.textlength(txt, font=f)
    dc.text((W - tw / 2, 310 - fs * 0.62), txt, font=f, fill=COL[p["quien"]], stroke_width=16, stroke_fill=(0, 0, 0))
    capa = capa.rotate(-6 + 4 * math.sin(t * 9), resample=Image.BICUBIC)
    capa.putalpha(capa.getchannel("A").point(lambda v: int(v * min(1, k * 2))))
    lz.alpha_composite(capa, (-W // 2, 520))

def burbuja(lz, x0, y0, x1, y1, titulo, texto, t0, t, col):
    k = min((t - t0) / 0.3, 1)
    d = ImageDraw.Draw(lz)
    for cx, cy, r in ((W * 0.6, y1 + 50, 26), (W * 0.66, y1 + 105, 16)):
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(245, 245, 245, int(235 * k)))
    f = fz(F_MONT, 42, 700)
    n = int(max(0, t - t0 - 0.25) / 0.035)
    txt = texto[:n]
    lineas, act = [], ""
    for w in texto.split(" "):
        if d.textlength((act + " " + w).strip(), font=f) > x1 - x0 - 110:
            lineas.append(act); act = w
        else:
            act = (act + " " + w).strip()
    lineas.append(act)
    y1 = max(y1, y0 + 100 + len(lineas) * 54)
    caja(lz, (x0, y0, x1, y1), (245, 245, 245, int(238 * k)), r=70)
    d.text((x0 + 55, y0 + 26), titulo, font=fz(F_ARCH, 28), fill=col + (int(255 * k),))
    escrito, cuenta = [], 0
    for ln in lineas:
        resto = max(0, min(len(ln), n - cuenta))
        escrito.append(ln[:resto]); cuenta += len(ln) + 1
    for i, ln in enumerate(escrito):
        d.text((x0 + 55, y0 + 80 + i * 54), ln, font=f, fill=(30, 30, 35, int(255 * k)))

def boca(p, t):
    if p.get("env") is not None:
        fi = int((t - p["voz0"]) * FPS)
        if 0 <= fi < len(p["env"]):
            return 1 if p["env"][fi] > 0.18 else 0
        return 0
    tl = t - p["voz0"]
    return int(tl * 8) % 2 if 0 <= tl < p["t1"] - p["t0"] - 0.4 else 0

def grado(im, rojo=0.0, brillo=1.0):
    if rojo <= 0 and abs(brillo - 1) < 1e-3:
        return im
    a = np.asarray(im).astype(np.float32)
    if rojo > 0:
        a = a * (1 - 0.45 * rojo) + np.array([255, 30, 20]) * 0.22 * rojo
    a *= brillo
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def mostrar_envido(lz, p, t):
    tl = t - p["t0"] - (p["t1"] - p["t0"] - 2.6) + 0.2
    if tl <= 0:
        return
    d = ImageDraw.Draw(lz)
    lz.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(140 * min(1, tl / 0.3)))))
    for j, n in enumerate(["4b", "3b"]):
        k = min(max((tl - j * 0.25) / 0.35, 0), 1)
        if k <= 0:
            continue
        c = CARTA_IM[n].resize((300, 462), Image.LANCZOS)
        esc = 0.6 + 0.4 * (1 - (1 - k) ** 3)
        c = c.resize((int(300 * esc), int(462 * esc)), Image.LANCZOS).rotate(-8 + 16 * j, expand=True, resample=Image.BICUBIC)
        lz.alpha_composite(c, (int(W / 2 - 320 + j * 330 + (300 - c.width) / 2), int(560 + (462 - c.height) / 2)))
    if tl > 0.7:
        txt = "4 + 3 + 20 = 27"
        f = fz(F_ANTON, 110)
        tw = d.textlength(txt, font=f)
        d.text((W / 2 - tw / 2, 1060), txt, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
    if tl > 1.2:
        k = min((tl - 1.2) / 0.25, 1)
        capa = Image.new("RGBA", (900, 260), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rounded_rectangle((20, 20, 880, 240), radius=30, outline=(230, 40, 40), width=16)
        f = fz(F_ANTON, 170)
        tw = dc.textlength("¡MENTIRA!", font=f)
        dc.text((450 - tw / 2, 18), "¡MENTIRA!", font=f, fill=(230, 40, 40))
        esc = 2.2 - 1.2 * k
        capa = capa.resize((int(900 * esc), int(260 * esc))).rotate(-12, expand=True, resample=Image.BICUBIC)
        capa.putalpha(capa.getchannel("A").point(lambda v: int(v * k)))
        lz.alpha_composite(capa, (int(W / 2 - capa.width / 2), int(820 - capa.height / 2)))

def jug_vis(est):
    return orden[:est]

def cuadro(n):
    tt = n / FPS
    p = next((x for x in plan if x["t0"] <= tt < x["t1"]), plan[-1])
    tl = tt - p["t0"]
    dur = p["t1"] - p["t0"]
    est = p["est"]
    vis = jug_vis(est)
    volando, shake, rojo, brillo = None, 0, 0.0, 1.0
    tipo = p["tipo"]
    if tipo in ("cold", "linea"):
        q = p["quien"]
        if p.get("tension"):
            rojo = 0.55 + 0.25 * math.sin(tt * 12)
        if "tira" in p and tt >= p["t_tiro"]:
            ft = (tt - p["t_tiro"]) / p["dur_vuelo"]
            if ft < 1:
                nfr = 24 if p.get("lenta") else 9
                base = img(f"vuelo_{p['tira']}_{min(nfr - 1, int(ft * nfr))}")
                if p.get("lenta"):
                    base = zoom(base, 1.0 + 0.08 * ft)
                volando = p["tira"]
            else:
                ex = (tt - p["t_tiro"] - p["dur_vuelo"])
                nombre = f"baja_J{p['est_post']}" if p.get("lenta") else f"mesa_J{p['est_post']}"
                base = zoom(img(nombre), 1.0 + 0.05 * min(1, ex))
                vis = jug_vis(p["est_post"])
                if ex < 0.25:
                    shake = (22 if p.get("lenta") else 10) * (1 - ex / 0.25)
        elif p.get("tension") and tt > p["t1"] - 0.5 and tipo == "linea":
            otro = "gpt" if q == "claude" else "claude"
            base = zoom(cu(otro, est, {"sudor": 1, "mirada": 1}, 0), 1.08 + 0.05 * (tt - (p["t1"] - 0.5)))
        else:
            z = 1.03 + 0.05 * tl / max(0.5, dur)
            if p.get("canto"):
                z += 0.1 * max(0, 1 - tl / 0.3) + 0.06       # golpe de zoom en el canto
                brillo = 1 + 0.25 * max(0, 1 - tl / 0.25)
            lado = 0.5 + (0.03 if (p.get("i", 0) % 2) else -0.03) * tl / max(0.5, dur)
            base = zoom(cu(q, est, p["pose"], boca(p, tt)), z, lado, 0.5)
        if p.get("canto") and tl < 0.35:
            shake = max(shake, 22 * (1 - tl / 0.35))
    elif tipo == "rebobina":
        k = tl / dur
        f = max(0, int((1 - k) * 8))
        base = img(f"vuelo_4b_{f}") if f < 9 else img("mesa_J0")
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
        base = zoom(cu(p["quien"], est, {"ceja": -1, "sonrisa": 1}, 0), 1.12 + 0.06 * tl / dur, 0.5, 0.45)
    elif tipo == "cierre":
        salto = int(tl * 4) % 2 == 0 and tl < 2.5
        base = zoom(img("wide_final" if salto else "wide_final2"), 1.05 + 0.1 * tl / dur, 0.5, 0.45)
        vis = orden
    if shake:
        base = zoom(base, 1.04, dx=random.uniform(-shake, shake), dy=random.uniform(-shake, shake))
    base = grado(base, rojo, brillo * (1 + 0.04 * math.sin(tt * 23) * (1 if p.get("canto") else 0)))
    lz = base.convert("RGBA")
    # humo
    ox, oy = int(150 + 120 * math.sin(tt * 0.11)), int((tt * 14) % 400)
    a = HUMO_A.crop((ox, oy, ox + W, oy + H))
    lz.alpha_composite(Image.merge("RGBA", (*HUMO_C.crop((0, 0, W, H)).split(), a)))
    # legibilidad
    lz.alpha_composite(Image.new("RGBA", (W, 380), (0, 0, 0, 125)))
    g = Image.linear_gradient("L").resize((W, 760)).point(lambda v: int(v * 0.85))
    capa = Image.new("RGBA", (W, 760), (0, 0, 0, 255)); capa.putalpha(g)
    lz.alpha_composite(capa, (0, H - 760))
    marcador(lz, p, tt)
    barra_prob(lz, p.get("prob", 50))
    d = ImageDraw.Draw(lz)
    if tipo == "cold":
        caja(lz, (W / 2 - 200, 420, W / 2 + 200, 476), (230, 40, 40, 235), r=28)
        tw = d.textlength("EN VIVO · LA REVANCHA", font=fz(F_ARCH, 26))
        d.text((W / 2 - tw / 2, 432), "EN VIVO · LA REVANCHA", font=fz(F_ARCH, 26), fill=(255, 255, 255))
    if tipo == "rebobina":
        f = fz(F_ANTON, 120)
        for txt, y in (("◀◀ 40 SEGUNDOS", 760), ("ANTES…", 900)):
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, y), txt, font=f, fill=(255, 255, 255), stroke_width=8, stroke_fill=(0, 0, 0))
    if tipo == "titulo":
        k = min(tl / 0.3, 1)
        for txt, y, f, c in (("CLAUDE", 600, fz(F_ANTON, 150), COL["claude"]), ("VS", 750, fz(F_ANTON, 110), (255, 255, 255)),
                             ("CHATGPT", 860, fz(F_ANTON, 150), COL["gpt"])):
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, y + (1 - k) * 60), txt, font=f, fill=c + (int(255 * k),), stroke_width=10, stroke_fill=(0, 0, 0))
        sub = "LA REVANCHA DEL TRUCO"
        tw = d.textlength(sub, font=fz(F_ARCH, 50))
        d.text((W / 2 - tw / 2, 1060), sub, font=fz(F_ARCH, 50), fill=AMARILLO, stroke_width=5, stroke_fill=(0, 0, 0))
    if tipo == "cierre":
        k = min(tl / 0.3, 1)
        for txt, y, f, c in (("GANÓ CLAUDE", 560, fz(F_ANTON, 150), COL["claude"]), ("31 A 27", 730, fz(F_ANTON, 120), (255, 255, 255))):
            tw = d.textlength(txt, font=f)
            d.text((W / 2 - tw / 2, y), txt, font=f, fill=c + (int(255 * k),), stroke_width=10, stroke_fill=(0, 0, 0))
        if tl > 1.0:
            txt = "¿La final? ¿Gemini o Grok? Comentá"
            f = fz(F_ARCH, 42)
            tw = d.textlength(txt, font=f)
            caja(lz, (W / 2 - tw / 2 - 30, 960, W / 2 + tw / 2 + 30, 1036), AMARILLO + (255,), r=38)
            d.text((W / 2 - tw / 2, 972), txt, font=f, fill=(15, 15, 15))
        for j, txt in enumerate(["Recreación: diálogos y jugadas escritos para el video",
                                 "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"]):
            f = fz(F_MONT, 26, 600)
            tw = d.textlength(txt, font=f)
            caja(lz, (W / 2 - tw / 2 - 18, 1110 + j * 50, W / 2 + tw / 2 + 18, 1150 + j * 50), (0, 0, 0, 190), r=18)
            d.text((W / 2 - tw / 2, 1116 + j * 50), txt, font=f, fill=(225, 225, 230))
    if tipo not in ("titulo", "rebobina"):
        manos(lz, vis, volando)
    if tipo in ("cold", "linea"):
        subtitulo(lz, p, tt)
        canto(lz, p, tt)
        if p.get("mostrar"):
            mostrar_envido(lz, p, tt)
    if tipo == "pensamiento":
        burbuja(lz, 100, 520, W - 100, 780, "piensa…", p["texto"], p["t0"], tt, COL[p["quien"]])
    if tipo == "sena":
        k = min(tl / 0.25, 1)
        f1, f2 = fz(F_ARCH, 40), fz(F_MONT, 32, 700)
        t1, t2 = "SEÑA: ANCHO DE ESPADA", "levantar las cejas · (no tiene compañero, el pelotudo)"
        w1 = d.textlength(t1, font=f1)
        caja(lz, (W / 2 - w1 / 2 - 30, 1130, W / 2 + w1 / 2 + 30, 1200), AMARILLO + (int(255 * k),), r=34)
        d.text((W / 2 - w1 / 2, 1140), t1, font=f1, fill=(15, 15, 15, int(255 * k)))
        w2 = d.textlength(t2, font=f2)
        caja(lz, (W / 2 - w2 / 2 - 22, 1214, W / 2 + w2 / 2 + 22, 1266), (0, 0, 0, int(200 * k)), r=24)
        d.text((W / 2 - w2 / 2, 1222), t2, font=f2, fill=(255, 255, 255, int(255 * k)))
        for ex in (-1, 1):   # flechitas a las cejas
            x = W / 2 + ex * 110
            d.polygon([(x - 18, 560), (x + 18, 560), (x, 520)], fill=AMARILLO)
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
N = int(TOTAL * SR) + SR
pista = np.zeros(N, np.float32)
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
        acorde = sum(np.sin(2 * np.pi * f * tt) for f in (261.6, 329.6, 392, 523.2)) * np.exp(-tt * 1.2)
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
            mezclar(pista, v, p["voz0"])
pista += musica * 0.22
pista = np.tanh(pista * 1.1) / np.tanh(1.1)
pista = pista / (np.abs(pista).max() + 1e-6) * 0.92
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
