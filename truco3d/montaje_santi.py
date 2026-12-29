"""Montaje estilo Santi Fiorino (15/12) para un guion de mano: 1920x1080, 24 fps.

Lo llama hacer.py cuando el guion tiene "estilo_video": "santi" (mismas variables de entorno que montaje_h.py):
  python3 montaje_santi.py salida.mp4 [carpeta_voces]
Tomas: las de santi_plan.py (primera persona, cámara quieta). Encima:
- A los costados, el apodo de cada uno con sus 3 cartas (las jugadas, apagadas); aparecen recién después del reparto.
- Arriba a la derecha, el anotador de papel con palitos (se actualiza al sumar).
- Parlante en el apodo del que habla. Subtítulos chicos abajo, del lado contrario a las cartas en mano.
- Cantos: cartel grande del color del que canta y SIN subtítulo (Valentín, 15/12).
- Pensamientos: globo blanco abajo, del lado libre; la voz un poco apagada.
- Presentación (m00): primeros planos con el apodo grande que entra deslizando, guitarra criolla de fondo.
Sonido como Santi: casi nada de efectos (click y roce al tirar), patio de fondo (viento, pajaritos).
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import santi_plan

SALIDA = sys.argv[1]
VOCES = sys.argv[2] if len(sys.argv) > 2 and sys.argv[2] else None
B = os.environ.get("TRABAJO", "/tmp/truco_santi")
R = os.environ.get("RENDERS", f"{B}/renders")
G = json.load(open(os.environ["GUION"]))
CARTAS = os.environ.get("CARTAS", os.path.join(AQUI, "cartas"))
W, H, FPS, SR = 1920, 1080, 24, 48000
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
NARANJA, VERDE, AMARILLO = (232, 112, 58), (40, 190, 140), (255, 214, 60)
COL = {"claude": NARANJA, "gpt": VERDE, "narrador": (255, 255, 255)}
APODO = G.get("apodos", {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO"})
NOMBRE = {"claude": "CLAUDE", "gpt": "CHATGPT"}
A = G.get("a_cuantos", 15)
OTRO = santi_plan.OTRO

_fc = {}
def fuente(s, peso=800):
    k = (s, peso)
    if k not in _fc:
        f = ImageFont.truetype(F_MONT, s)
        try:
            f.set_variation_by_axes([peso])
        except Exception:
            pass
        _fc[k] = f
    return _fc[k]

def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def salir(x):
    x = min(max(x, 0), 1)
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

# ------------------------------------------------------------------ plan y voces
tiempos = json.load(open(f"{VOCES}/tiempos.json")) if VOCES and os.path.exists(f"{VOCES}/tiempos.json") else {}
SEGS, IMGS, TOTAL = santi_plan.armar(G, tiempos)
TOTAL += 0.3
NF = int(TOTAL * FPS)

def leer_voz(i):
    ruta = f"{VOCES}/{int(i):02d}.wav" if VOCES else None
    if not ruta or not os.path.exists(ruta):
        return None
    with wave.open(ruta) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        sr = w.getframerate()
    if sr != SR:
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    return a

ENV = {}
for s in SEGS:
    if s["tipo"] in ("linea", "narra", "pensamiento"):
        v = leer_voz(s["i"])
        if v is not None:
            paso = SR // FPS
            n = len(v) // paso
            rms = np.sqrt(np.mean(v[:n * paso].reshape(n, paso) ** 2, axis=1))
            ENV[s["i"]] = rms / (rms.max() + 1e-6)

def boca_abierta(s, t):
    rel = t - s.get("voz0", s["t0"])
    if s["tipo"] != "linea" or rel < 0:
        return False
    env = ENV.get(s["i"])
    if env is not None:
        k = int(rel * FPS)
        return k < len(env) and env[k] > 0.22
    d = santi_plan.dur_estimada(s["texto"]) if str(s["i"]) not in tiempos else tiempos[str(s["i"])]["dur"]
    return rel < d and (int(rel * FPS) // 3) % 3 != 2

def habla(t):
    for s in SEGS:
        if s["tipo"] == "linea" and s["voz0"] <= t <= s["t1"] - 0.2:
            return s["quien"]
    return None

# ------------------------------------------------------------------ imágenes
_img = {}
def img(clave):
    if clave not in _img:
        if len(_img) > 40:
            _img.clear()
        ruta = f"{R}/{clave}.png"
        if os.path.exists(ruta):
            im = Image.open(ruta).convert("RGB")
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
        else:                     # sin render (prueba de montaje): fondo gris con el nombre
            im = Image.new("RGB", (W, H), (70, 70, 76))
            ImageDraw.Draw(im).text((60, 60), clave, font=fuente(40, 700), fill=(200, 200, 200))
        _img[clave] = im
    return _img[clave]

def zoom(im, z, cx=0.5, cy=0.5, dx=0.0, dy=0.0):
    if abs(z - 1) < 1e-3 and not dx and not dy:
        return im
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2 + dx, 0), W - w)
    y0 = min(max(cy * H - h / 2 + dy, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

_cartas = {}
def carta(n, w):
    k = (n, w)
    if k not in _cartas:
        im = Image.open(f"{CARTAS}/{n}.png").convert("RGBA")
        h = int(w * im.height / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=max(4, w // 14), fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
        _cartas[k] = im
    return _cartas[k]

def sombra(lz, box, r=12, a=110, blur=10):
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = blur * 3
    s = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), radius=r, fill=(0, 0, 0, a))
    lz.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (x0 - pad, y0 - pad))

# ------------------------------------------------------------------ HUD
def parlante(d, x, y, col, t):
    d.polygon([(x, y + 9), (x + 9, y + 9), (x + 20, y), (x + 20, y + 30), (x + 9, y + 21), (x, y + 21)], fill=col)
    for k in range(2):
        a = 0.5 + 0.5 * math.sin(t * 14 - k * 1.3)
        r = 10 + 8 * k
        d.arc((x + 18 - r, y + 15 - r, x + 18 + r, y + 15 + r), -50, 50, fill=col + (int(120 + 135 * a),), width=4)

def pill(lz, x, y, txt, col, alinear, hab, t):
    d = ImageDraw.Draw(lz)
    f = fuente(30, 800)
    tw = d.textlength(txt, font=f)
    w = tw + 74 + (40 if hab else 0)
    x0 = x if alinear == "izq" else x - w
    sombra(lz, (x0, y, x0 + w, y + 50), r=25, a=90, blur=8)
    d.rounded_rectangle((x0, y, x0 + w, y + 50), radius=25, fill=(18, 18, 22, 215))
    d.ellipse((x0 + 12, y + 12, x0 + 38, y + 38), fill=col)
    d.text((x0 + 52, y + 9), txt, font=f, fill=(245, 245, 245))
    if hab:
        parlante(d, int(x0 + 58 + tw + 6), y + 10, (255, 255, 255), t)

CW_PANEL = 150     # cartas de los costados grandes, como Santi (Valentín 15/12: se veían chiquitas)

def panel(lz, k, x, y, alinear, jugadas, hab, t, alfa):
    pill(lz, x, y, APODO[k], COL[k], alinear, hab, t)
    if alfa <= 0:
        return
    cw, gap = CW_PANEL, 12
    x0 = x if alinear == "izq" else x - (3 * cw + 2 * gap)
    for i, n in enumerate(G["manos"][k]):
        c = carta(n, cw)
        cx, cy = x0 + i * (cw + gap), y + 62
        if n in jugadas:
            c = c.copy(); a = np.array(c); a[..., :3] = (a[..., :3] * 0.4).astype(np.uint8); c = Image.fromarray(a)
        if alfa < 1:
            c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * alfa)))
        lz.alpha_composite(c, (int(cx), int(cy)))

_anot = {}
def anotador(pts):
    k = (pts["claude"], pts["gpt"])
    if k in _anot:
        return _anot[k]
    w, h = 230, 300
    rng = np.random.default_rng(7)
    base = np.full((h, w, 3), (246, 241, 228), np.float32) + rng.normal(0, 4, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=255)
    im.putalpha(m)
    d = ImageDraw.Draw(im)
    tinta = (30, 34, 48)
    for i, q in enumerate(("claude", "gpt")):
        cx = 57 + i * 116
        nom = "CLAUDE" if q == "claude" else "GPT"
        tw = d.textlength(nom, font=fuente(21, 800))
        d.text((cx - tw / 2, 12), nom, font=fuente(21, 800), fill=COL[q])
    d.line((115, 46, 115, h - 36), fill=tinta, width=3)
    d.line((16, 46, w - 16, 46), fill=tinta, width=3)
    # 16/12: a 15 no hay malas y buenas (esa raya es del anotador a 30 de Santi)
    rj = np.random.default_rng(3)
    def palitos(cx, cy, n):
        s = 30
        x0, y0 = cx - s / 2, cy - s / 2
        lados = [((x0, y0), (x0, y0 + s)), ((x0, y0), (x0 + s, y0)), ((x0 + s, y0), (x0 + s, y0 + s)),
                 ((x0, y0 + s), (x0 + s, y0 + s)), ((x0, y0), (x0 + s, y0 + s))]
        for j in range(n):
            a, b = lados[j]
            jit = rj.normal(0, 1.1, 4)
            d.line((a[0] + jit[0], a[1] + jit[1], b[0] + jit[2], b[1] + jit[3]), fill=tinta, width=4)
    for i, q in enumerate(("claude", "gpt")):
        cx = 57 + i * 116
        for g in range(4):            # 3 cuadraditos de 5 = 15; el 4º solo si el truco lo pasó (16 a 14)
            n = min(5, max(0, pts[q] - 5 * g))
            if n:
                palitos(cx, (80, 138, 196, 254)[g], n)
    if max(pts.values()) <= A:
        d.text((20, h - 30), f"a {A}", font=fuente(19, 700), fill=(110, 110, 120))
    _anot[k] = im
    return im

def lineas_texto(d, palabras, f, ancho):
    out, cur = [], []
    for p in palabras:
        if cur and d.textlength(" ".join(cur + [p]), font=f) > ancho:
            out.append(cur); cur = []
        cur.append(p)
    if cur:
        out.append(cur)
    return out

def censurar(txt):
    import re
    for k, v in G.get("censura", {}).items():
        txt = re.sub(k, v, txt, flags=re.I)
    return txt

def subtitulo(lz, s, t, cx):
    """Chico, máx. 2 líneas, la palabra que suena en amarillo."""
    rel = t - s["voz0"]
    if rel < -0.05:
        return
    pal = censurar(s["texto"]).split()
    ws = tiempos.get(str(s["i"]), {}).get("palabras")
    if ws:
        act = max([k for k, w in enumerate(ws) if w[0] <= rel + 0.04] or [-1])
    else:
        act = int(rel / 0.3)
    act = min(act, len(pal) - 1)
    d = ImageDraw.Draw(lz)
    f = fuente(44, 800)
    lns = lineas_texto(d, pal, f, 880)
    idx, k0 = [], 0
    for ln in lns:
        idx.append(list(range(k0, k0 + len(ln)))); k0 += len(ln)
    li = next((j for j, ln in enumerate(idx) if max(0, act) in ln), 0)
    ini = min(max(0, li - li % 2), max(0, len(idx) - 2))
    vis = idx[ini:ini + 2]
    y0 = 1040 - len(vis) * 58
    col = COL.get(s["quien"], (255, 255, 255))
    for j, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = cx - d.textlength(frase, font=f) / 2
        # 16/12: blanco liso como Santi (la palabra en amarillo parecía resaltada al azar)
        d.text((x, y0 + j * 58), frase, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))

def canto(lz, s, t):
    rel = t - s["t0"]
    if rel < 0:
        return
    sc = 0.6 + 0.4 * salir(rel / 0.22)
    txt = f"¡{s['canto']}!"
    fs = 124
    d = ImageDraw.Draw(Image.new("RGBA", (8, 8)))
    while d.textlength(txt, font=fuente(fs, 900)) > 540 and fs > 60:     # que no llegue a la cara del que canta
        fs -= 4
    f = fuente(fs, 900)
    capa = Image.new("RGBA", (1000, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    tw = d.textlength(txt, font=f)
    col = COL[s["quien"]]
    d.text((500 - tw / 2, 40), txt, font=f, fill=(255, 255, 255), stroke_width=6,
           stroke_fill=tuple(int(c * 0.25) for c in col))
    d.rounded_rectangle((500 - tw / 2, 205, 500 - tw / 2 + tw * min(1, rel / 0.3), 216), radius=6, fill=col)
    capa = capa.resize((int(1000 * sc), int(300 * sc)), Image.LANCZOS)
    cx = 470      # arriba a la izquierda, al lado del recuadro de la última carta: la cara del que canta está al centro y el anotador a la derecha
    lz.alpha_composite(capa, (int(cx - capa.width / 2), int(230 - capa.height / 2)))

def globo(lz, s, t):
    q = s["quien"]
    k = min((t - s["t0"]) / 0.2, 1)
    texto = s["texto"][0].upper() + s["texto"][1:]
    d = ImageDraw.Draw(lz)
    f = fuente(38, 700)
    x0, x1 = (80, 860) if q == "claude" else (W - 860, W - 80)
    lns = lineas_texto(d, texto.split(), f, x1 - x0 - 70)
    y1 = 1040
    y0 = y1 - 56 - len(lns) * 50
    sombra(lz, (x0, y0, x1, y1), r=36, a=int(90 * k), blur=12)
    d.rounded_rectangle((x0, y0, x1, y1), radius=36, fill=(250, 250, 248, int(240 * k)), outline=COL[q] + (int(255 * k),),
                        width=4)
    f2 = fuente(22, 800)
    d.text((x0 + 34, y0 - 30), f"{APODO[q]} PIENSA…", font=f2, fill=COL[q] + (int(255 * k),), stroke_width=3,
           stroke_fill=(0, 0, 0, int(200 * k)))
    # aparece al ritmo de la voz
    total = sum(len(l) for l in lns)
    dur = max(0.5, s["t1"] - s["voz0"] - 0.5)
    vis = int(total * min(1, max(0, (t - s["voz0"]) / dur)) + 0.999)
    n = 0
    for j, ln in enumerate(lns):
        x = x0 + 36
        for w in ln:
            if n < vis:
                d.text((x, y0 + 28 + j * 50), w, font=f, fill=(25, 25, 30, int(255 * k)))
            x += d.textlength(w + " ", font=f)
            n += 1

def rotulo(lz, s, t):
    rl = s["rotulo"]
    rel = t - s["t0"]
    a = ease((rel - 0.5) / 0.45) * (1 - ease((rel - (s["t1"] - s["t0"]) + 0.4) / 0.3))
    if a <= 0:
        return
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x, y = 90 - 60 * (1 - a), 700
    col = COL[rl["q"]]
    d.rectangle((x, y, x + 10, y + 150), fill=col)
    d.text((x + 34, y - 6), rl["l2"], font=fuente(84, 900), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((x + 38, y + 100), rl["l1"], font=fuente(40, 800), fill=col, stroke_width=2, stroke_fill=(0, 0, 0))
    al = np.array(capa); al[..., 3] = (al[..., 3] * a).astype(np.uint8)
    lz.alpha_composite(Image.fromarray(al))

def texto_c(d, cx, y, txt, f, fill, sw=0):
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))

# cartas en pantalla recién al terminar el reparto (Valentín, 15/12)
T_REP = next((s["t1"] for s in SEGS if s["tipo"] == "reparto"), None)
def alfa_cartas(t):
    if T_REP is None:
        return 1.0
    return 0.0 if t < T_REP else min(1.0, (t - T_REP) / 0.3)

# ------------------------------------------------------------------ cuadro
def seg_en(t):
    for s in SEGS:
        if s["t0"] <= t < s["t1"]:
            return s
    return SEGS[-1]

def jugadas_en(s, t):
    orden = [e["carta"] for e in G["eventos"] if e.get("accion") == "tirar"]
    n = s.get("est", 0)
    if s.get("tira") and t >= s["t_tiro"] + s["dur_vuelo"]:
        n += 1
    return orden[:n]

def cuadro(nf):
    t = nf / FPS
    s = seg_en(t)
    tl = t - s["t0"]
    dur = s["t1"] - s["t0"]
    tipo = s["tipo"]
    z, cy, flash, dx = 1.0 + 0.035 * tl / max(1.0, dur), 0.45, 0, 0.0
    # imagen de fondo
    if tipo == "reparto":
        base = img(s["vuelo"][min(13, int(tl / dur * 14))])
    elif s.get("tira") and s["t_tiro"] <= t < s["t_tiro"] + s["dur_vuelo"]:
        u = (t - s["t_tiro"]) / s["dur_vuelo"]
        base = img(s["vuelo"][min(len(s["vuelo"]) - 1, int(u * len(s["vuelo"])))])
    elif s.get("reaccion") and t >= s["reaccion"][0]:
        base = img(s["reaccion"][1])
        z = 1.06 + 0.05 * (t - s["reaccion"][0])
    else:
        desde = [c for c in s["cuadros"] if c[0] <= t + 1e-6] or s["cuadros"][:1]
        _, k0, k1 = desde[-1]
        base = img(k1 if boca_abierta(s, t) else k0)
        if tipo == "cierre":
            base = img(k0 if int(tl * 4) % 2 == 0 and tl < 2.0 else k1)
    if tipo == "linea" and s.get("canto"):
        z += 0.08 * max(0, 1 - tl / 0.25) + 0.03
        flash = 1 if tl < 2 / FPS else 0
        if tl < 0.3:
            dx = np.random.uniform(-10, 10) * (1 - tl / 0.3)
    if tipo == "narra" and s["plano"] == "wide_pre":
        z = 1.15 - 0.12 * tl / dur
    dy = 0.0
    if tipo in ("linea", "pensamiento"):
        # 16/12: leve movimiento de mano en primera persona (como Santi), con un mínimo de zoom para que no se vea el borde
        z = max(z, 1.02)
        dx += 4.0 * math.sin(t * 0.83) + 2.0 * math.sin(t * 2.1 + 1.3)
        dy = 3.0 * math.sin(t * 0.67 + 0.7) + 1.5 * math.sin(t * 1.9)
    lz = zoom(base, z, 0.5, cy, dx, dy).convert("RGBA")
    if flash:
        lz.alpha_composite(Image.new("RGBA", lz.size, (255, 255, 255, 70)))
    d = ImageDraw.Draw(lz)
    # HUD (no en título, presentación ni cierre)
    if tipo in ("linea", "pensamiento", "reparto") and not s.get("sin_cartas_hud"):
        capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
        jug = jugadas_en(s, t)
        q_h = habla(t)
        al = alfa_cartas(t)
        panel(capa, "claude", 34, 360, "izq", jug, q_h == "claude", t, al)
        panel(capa, "gpt", W - 34, 360, "der", jug, q_h == "gpt", t, al)
        # 16/12 como Santi: íconos de turno arriba a la izquierda (se prende el que juega) y, abajo,
        # el recuadro con la última carta que cayó en la mesa
        dd = ImageDraw.Draw(capa)
        juega = q_h or s.get("quien")
        for j, kk in enumerate(("claude", "gpt")):
            x0 = 34 + j * 64
            on = kk == juega
            dd.ellipse((x0, 30, x0 + 48, 78), fill=COL[kk] + (255 if on else 90,),
                       outline=(255, 255, 255, 255 if on else 110), width=4 if on else 2)
            ini = "C" if kk == "claude" else "G"
            fi = fuente(26, 900)
            dd.text((x0 + 24 - dd.textlength(ini, font=fi) / 2, 38), ini, font=fi, fill=(255, 255, 255, 255 if on else 140))
        if jug:
            ult = jug[-1]
            sombra(capa, (34, 96, 34 + 116, 96 + 182), r=10, a=110, blur=8)
            dd.rounded_rectangle((34, 96, 34 + 116, 96 + 182), radius=10, fill=(246, 241, 228, 235))
            capa.alpha_composite(carta(ult, 100), (42, 104))
        pts = s.get("puntos_nuevos") if s.get("puntos_nuevos") and t > s["t1"] - 0.9 else s["puntos"]
        sombra(capa, (W - 34 - 230, 34, W - 34, 334), r=10, a=110, blur=12)
        capa.alpha_composite(anotador(pts), (W - 34 - 230, 34))
        lz.alpha_composite(capa)
    if tipo == "linea" and s.get("mostrar") is not None and s.get("tanto") is not None:
        # 16/12: tantos en mesa, cartel chico arriba al centro con el tanto que se muestra
        d2 = ImageDraw.Draw(lz)
        txt = f"EN MESA · {s['tanto']}"
        f = fuente(40, 800)
        tw = d2.textlength(txt, font=f)
        a = min(1.0, max(0.0, (t - s["t0"]) / 0.25))
        x0, y0 = W / 2 - tw / 2 - 30, 40
        capa2 = Image.new("RGBA", lz.size, (0, 0, 0, 0))
        dd = ImageDraw.Draw(capa2)
        dd.rounded_rectangle((x0, y0, x0 + tw + 60, y0 + 68), radius=34, fill=(18, 18, 22, int(225 * a)))
        dd.text((x0 + 30, y0 + 10), txt, font=f, fill=COL[s["quien"]] + (int(255 * a),))
        lz.alpha_composite(capa2)
    if tipo == "linea":
        if s.get("canto"):
            canto(lz, s, t)            # con cartel grande, sin subtítulo
        else:
            # del lado contrario a las cartas en la mano (los ojos son del otro)
            cx = 760 if OTRO[s["quien"]] == "claude" else W - 760
            if s.get("sin_cartas"):
                cx = W / 2
            subtitulo(lz, s, t, cx)
    elif tipo == "pensamiento":
        globo(lz, s, t)
    elif tipo == "narra":
        if s.get("rotulo"):
            rotulo(lz, s, t)
        subtitulo(lz, s, t, W / 2)
    elif tipo == "titulo":
        k = ease(tl / 0.3)
        texto_c(d, W / 2, 330 + (1 - k) * 40, G.get("titulo_mano", ""), fuente(150, 900), (255, 255, 255, int(255 * k)), 4)
        pi = G["puntos_inicio"]
        texto_c(d, W / 2, 520, f"CLAUDE {pi['claude']}  ·  {pi['gpt']} GPT", fuente(76, 800), AMARILLO + (int(255 * k),), 3)
        if G.get("subtitulo"):
            texto_c(d, W / 2, 640, G["subtitulo"], fuente(46, 800), (255, 255, 255, int(255 * k)), 3)
    elif tipo == "cierre":
        k = ease(tl / 0.3)
        ci = G.get("cierre", {})
        gan = G.get("ganador", "claude")
        texto_c(d, W / 2, 150, ci.get("linea1", ""), fuente(130, 900), COL[gan] + (int(255 * k),), 4)
        texto_c(d, W / 2, 320, ci.get("linea2", ""), fuente(96, 900), (255, 255, 255, int(255 * k)), 4)
        if tl > 0.5 and ci.get("pregunta"):
            f = fuente(46, 800)
            tw = d.textlength(ci["pregunta"], font=f)
            d.rounded_rectangle((W / 2 - tw / 2 - 30, 470, W / 2 + tw / 2 + 30, 552), radius=40, fill=AMARILLO)
            d.text((W / 2 - tw / 2, 484), ci["pregunta"], font=f, fill=(15, 15, 15))
        for j, txt in enumerate([G.get("creditos", ""), "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"]):
            f = fuente(24, 600)
            tw = d.textlength(txt, font=f)
            d.rounded_rectangle((W / 2 - tw / 2 - 16, 960 + j * 48, W / 2 + tw / 2 + 16, 998 + j * 48), radius=18,
                                fill=(0, 0, 0, 190))
            d.text((W / 2 - tw / 2, 966 + j * 48), txt, font=f, fill=(225, 225, 230))
    if G.get("intro") and t < 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.4)))))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(4)
voz, musica, pista = (np.zeros(N, np.float32) for _ in range(3))
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def mezclar(dst, s, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s))
    if i1 > i0:
        dst[i0:i1] += s[:i1 - i0] * vol
def oscuro(x):
    y = pb(x, 3) * 0.75 + x * 0.25
    return (y / (np.abs(y).max() + 1e-6) * np.abs(x).max()).astype(np.float32)
for s in SEGS:
    if s["tipo"] in ("linea", "narra", "pensamiento"):
        v = leer_voz(s["i"])
        if v is not None:
            mezclar(voz, oscuro(v) * 0.85 if s["tipo"] == "pensamiento" else v, s["voz0"], 10 ** (2.5 / 20))
# 16/12: sonidos hechos con earshot (truco3d/sonidos/LEEME.md): ambiente de patio y efectos de cartas
SON = os.path.join(AQUI, "sonidos")
def son(nombre):
    with wave.open(os.path.join(SON, nombre)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    return x / (np.abs(x).max() + 1e-6)
cich = son("chicharras.wav")
amb = np.tile(cich, N // len(cich) + 1)[:N]
pista += amb * 0.035                                  # chicharras bajitas de fondo, todo el tiempo
viento = pb(rng.normal(0, 1, N).astype(np.float32), 120)
pista += viento / (np.abs(viento).max() + 1e-6) * 0.03
paj = son("pajaro.wav")
tp = 1.5
while tp < TOTAL:
    mezclar(pista, paj * rng.uniform(0.03, 0.06), tp)
    tp += rng.uniform(6, 12)
carta_s, roce, golpe = son("carta.wav"), son("roce.wav"), son("golpe.wav")
for s in SEGS:
    if s.get("tira"):
        mezclar(pista, roce * 0.3, s["t_tiro"])
        mezclar(pista, carta_s * 0.7, s["t_tiro"] + s["dur_vuelo"] - 0.03)
    if s["tipo"] == "reparto":
        for k in range(6):
            mezclar(pista, carta_s * 0.3, s["t0"] + 0.15 + k * 0.2)
    if s.get("canto"):
        mezclar(pista, golpe * 0.55, s["t0"])
        mezclar(pista, golpe * 0.45, s["t0"] + 0.13)  # dos golpes de nudillo en la mesa
    if s.get("mostrar"):
        for k in range(len(s["mostrar"])):
            mezclar(pista, carta_s * 0.5, s["t0"] + 0.1 + k * 0.18)
# guitarra criolla (Karplus-Strong) en la presentación
if G.get("intro"):
    def cuerda(f, d=1.6):
        n = int(d * SR); p = int(SR / f)
        buf = rng.uniform(-1, 1, p).astype(np.float32)
        out = np.empty(n, np.float32)
        for i in range(n):
            out[i] = buf[i % p]
            buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
        return out
    acordes = [[110, 164.8, 220, 261.6, 329.6], [98, 146.8, 196, 246.9, 293.7], [87.3, 130.8, 174.6, 220, 261.6],
               [82.4, 123.5, 164.8, 207.7, 246.9]]
    _ks, paso, k, tt = {}, 60 / 96 / 2, 0, 0.0
    while tt < TOTAL:
        f = acordes[(k // 8) % 4][[0, 3, 2, 4, 1, 3, 2, 4][k % 8]]
        if f not in _ks:
            _ks[f] = cuerda(f)
        mezclar(musica, _ks[f], tt, 0.35 if k % 8 == 0 else 0.22)
        k += 1; tt += paso
    musica *= np.clip((TOTAL - np.arange(N) / SR) / 1.0, 0, 1).astype(np.float32)
env = pb(np.abs(voz), int(0.08 * SR))
env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6) if (env > 1e-4).any() else env
duck = pb(1 - 0.55 * np.clip(env * 1.5, 0, 1), int(0.15 * SR))
pista += voz + musica * 0.5 * duck
pista *= np.clip((TOTAL - np.arange(N) / SR) / 0.3, 0, 1)
pista = pista / (np.abs(pista).max() + 1e-6) * 0.89
wav = SALIDA + ".wav"
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((pista[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ video + hoja de control
os.makedirs(f"{B}/control", exist_ok=True)
solo = os.environ.get("SOLO")
if solo:
    for x in solo.split(","):
        n = int(float(x) * FPS)
        cuadro(n).save(f"{B}/control/t{float(x):06.2f}.jpg", quality=88)
    sys.exit()
for s in SEGS:      # un cuadro de control por segmento
    n = int(((s["t0"] + s["t1"]) / 2) * FPS)
    cuadro(n).resize((640, 360)).save(f"{B}/control/{n:06d}.jpg", quality=85)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", os.environ.get("PRESET", "slow"),
                       "-crf", os.environ.get("CRF", "16"), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-movflags", "+faststart", "-shortest", SALIDA], stdin=subprocess.PIPE)
for n in range(NF):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait()
os.remove(wav)
print("OK", SALIDA, f"{TOTAL:.1f} s")
