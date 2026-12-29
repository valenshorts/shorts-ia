"""Montaje de la prueba estilo Santi Fiorino (12 s, 1920x1080, 24 fps).

HUD tipo partida: cartas de cada jugador a los costados con su apodo, anotador de papel arriba a la derecha,
carta jugada arriba a la izquierda, parlante al lado del que habla, canto grande y subtítulos chicos.
Voces: reusa las del partido 3 (relator 1002, GPT 3006 "Doce de copa" y 2005 "¡Truco!").
Uso: python3 truco3d/prueba_santi_montaje.py cuadros/ salida.mp4
"""
import os, sys, json, wave, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(AQUI)
CUAD, SALIDA = sys.argv[1], sys.argv[2]
FPS, W, H = 24, 1920, 1080
CORTE = 161
NF = 288
TOTAL = NF / FPS
G = json.load(open(f"{AQUI}/guiones/prueba_santi.json"))
VOCES = f"{REPO}/demo/truco/partido3/voces"
TIEMPOS = json.load(open(f"{VOCES}/tiempos.json"))
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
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

NARANJA, VERDE, AMARILLO = (232, 112, 58), (40, 190, 140), (255, 214, 60)
JUG = {"claude": {"apodo": "EL CALCULADOR", "col": NARANJA}, "gpt": {"apodo": "EL CHAMUYERO", "col": VERDE}}
MANOS = G["manos"]
PUNTOS = {"claude": 7, "gpt": 9}

# líneas habladas: (t0, clave de voz, quién, texto)
B0 = CORTE / FPS
LINEAS = [(0.15, "1002", "narrador"), (B0 + 29 / FPS, "3006", "gpt"), (B0 + 70 / FPS, "2005", "gpt")]
T_TIRA = (B0 + 12 / FPS, B0 + 28 / FPS)
T_CANTO = B0 + 70 / FPS
TIRA = MANOS["gpt"][0]

_cartas = {}
def carta(n, w):
    k = (n, w)
    if k not in _cartas:
        im = Image.open(f"{AQUI}/cartas/{n}.png").convert("RGBA")
        h = int(w * im.height / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=max(4, w // 14), fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
        _cartas[k] = im
    return _cartas[k]

def sombra(lz, box, r=12, a=110, blur=10):
    s = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle(box, radius=r, fill=(0, 0, 0, a))
    lz.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)))

def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def salir(x):  # ease out back (pop)
    x = min(max(x, 0), 1)
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def parlante(d, x, y, col, t):
    """Ícono de parlante con ondas que laten."""
    d.polygon([(x, y + 9), (x + 9, y + 9), (x + 20, y), (x + 20, y + 30), (x + 9, y + 21), (x, y + 21)], fill=col)
    for k in range(2):
        a = 0.5 + 0.5 * np.sin(t * 14 - k * 1.3)
        r = 10 + 8 * k
        d.arc((x + 18 - r, y + 15 - r, x + 18 + r, y + 15 + r), -50, 50, fill=col + (int(120 + 135 * a),), width=4)

def pill(lz, x, y, txt, col, alinear="izq", habla=False, t=0.0):
    d = ImageDraw.Draw(lz)
    f = fuente(30, 800)
    tw = d.textlength(txt, font=f)
    w = tw + 74 + (40 if habla else 0)
    x0 = x if alinear == "izq" else x - w
    sombra(lz, (x0, y, x0 + w, y + 50), r=25, a=90, blur=8)
    d.rounded_rectangle((x0, y, x0 + w, y + 50), radius=25, fill=(18, 18, 22, 215))
    d.ellipse((x0 + 12, y + 12, x0 + 38, y + 38), fill=col)
    d.text((x0 + 52, y + 9), txt, font=f, fill=(245, 245, 245))
    if habla:
        parlante(d, int(x0 + 58 + tw + 6), y + 10, (255, 255, 255), t)

def panel(lz, k, x, y, alinear, jugadas, habla, t):
    """Apodo + las 3 cartas del jugador (las jugadas, apagadas)."""
    pill(lz, x, y, JUG[k]["apodo"], JUG[k]["col"], alinear, habla, t)
    cw, gap = 104, 12
    total = 3 * cw + 2 * gap
    x0 = x if alinear == "izq" else x - total
    for i, n in enumerate(MANOS[k]):
        c = carta(n, cw)
        cx, cy = x0 + i * (cw + gap), y + 64
        sombra(lz, (cx, cy + 4, cx + cw, cy + c.height + 4), r=8, a=120, blur=6)
        if n in jugadas:
            c = c.copy()
            a = np.array(c); a[..., :3] = (a[..., :3] * 0.4).astype(np.uint8); c = Image.fromarray(a)
        lz.alpha_composite(c, (int(cx), int(cy)))

# anotador de papel (se dibuja una vez)
def hacer_anotador():
    w, h = 250, 330
    rng = np.random.default_rng(7)
    base = np.full((h, w, 3), (246, 241, 228), np.float32)
    base += rng.normal(0, 4, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=255)
    im.putalpha(m)
    d = ImageDraw.Draw(im)
    tinta = (30, 34, 48)
    f = fuente(22, 800)
    for i, (k, nombre) in enumerate((("claude", "CLAUDE"), ("gpt", "GPT"))):
        cx = 62 + i * 126
        tw = d.textlength(nombre, font=f)
        d.text((cx - tw / 2, 14), nombre, font=f, fill=JUG[k]["col"])
    d.line((125, 50, 125, h - 40), fill=tinta, width=3)
    d.line((18, 50, w - 18, 50), fill=tinta, width=3)
    d.line((18, 185, w - 18, 185), fill=(120, 120, 130), width=2)   # malas / buenas a 15
    def palitos(cx, cy, n):
        s = 34
        x0, y0 = cx - s / 2, cy - s / 2
        lados = [((x0, y0), (x0, y0 + s)), ((x0, y0), (x0 + s, y0)), ((x0 + s, y0), (x0 + s, y0 + s)),
                 ((x0, y0 + s), (x0 + s, y0 + s)), ((x0, y0), (x0 + s, y0 + s))]
        for j in range(n):
            (a, b) = lados[j]
            jit = rng.normal(0, 1.2, 4)
            d.line((a[0] + jit[0], a[1] + jit[1], b[0] + jit[2], b[1] + jit[3]), fill=tinta, width=4)
    for i, k in enumerate(("claude", "gpt")):
        n = PUNTOS[k]
        cx = 62 + i * 126
        for g in range(3):
            q = min(5, max(0, n - 5 * g))
            if q:
                palitos(cx, 85 + g * 50 if g < 2 else 225, q)
    fp = fuente(20, 700)
    d.text((22, h - 32), "a 15", font=fp, fill=(110, 110, 120))
    return im
ANOT = hacer_anotador()

def subtitulo(lz, t, t0, clave, col):
    pal = TIEMPOS[clave]["palabras"]
    rel = t - t0
    if rel < 0 or rel > TIEMPOS[clave]["dur"] + 0.25:
        return
    # máximo 2 líneas cortas: bloques de ~5 palabras
    bloques, cur = [], []
    for p in pal:
        cur.append(p)
        if len(cur) >= 5 or p[2].endswith((".", ",")) and len(cur) >= 2:
            bloques.append(cur); cur = []
    if cur:
        bloques.append(cur)
    bl = bloques[0]
    for b in bloques:
        if rel >= b[0][0] - 0.05:
            bl = b
    d = ImageDraw.Draw(lz)
    f = fuente(50, 900)
    txt = " ".join(p[2] for p in bl)
    tw = d.textlength(txt, font=f)
    x, y = 960 - tw / 2, 978
    for p in bl:
        w = p[2]
        c = AMARILLO if p[0] <= rel < p[1] + 0.08 else col
        d.text((x, y), w, font=f, fill=c, stroke_width=5, stroke_fill=(0, 0, 0))
        x += d.textlength(w + " ", font=f)

def rotulo(lz, t):
    """Presentación: apodo grande abajo a la izquierda (entra deslizando)."""
    a = ease((t - 1.0) / 0.45)
    if a <= 0:
        return
    sal = 1 - ease((t - 6.25) / 0.3)
    a *= sal
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x = 90 - 60 * (1 - a)
    y = 640
    d.rectangle((x, y, x + 10, y + 152), fill=VERDE)
    d.text((x + 34, y - 6), "EL CHAMUYERO", font=fuente(84, 900), fill=(255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0))
    b = ease((t - 1.6) / 0.45) * sal
    d.text((x + 38, y + 100), "ChatGPT  ·  Canta todo. Miente mucho.", font=fuente(38, 700),
           fill=(235, 235, 235, int(255 * b)), stroke_width=2, stroke_fill=(0, 0, 0, int(255 * b)))
    sombra(lz, (x + 20, y + 10, x + 860, y + 170), r=30, a=int(70 * a), blur=30)
    al = np.array(capa); al[..., 3] = (al[..., 3] * a).astype(np.uint8)
    lz.alpha_composite(Image.fromarray(al))

def canto(lz, t):
    rel = t - T_CANTO
    if rel < 0:
        return
    s = 0.6 + 0.4 * salir(rel / 0.22)
    capa = Image.new("RGBA", (900, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    f = fuente(124, 900)
    txt = "¡TRUCO!"
    tw = d.textlength(txt, font=f)
    d.text((450 - tw / 2, 40), txt, font=f, fill=(255, 255, 255), stroke_width=6, stroke_fill=(10, 40, 30))
    d.rounded_rectangle((450 - tw / 2, 205, 450 - tw / 2 + tw * min(1, rel / 0.3), 216), radius=6, fill=VERDE)
    capa = capa.resize((int(900 * s), int(300 * s)), Image.LANCZOS)
    cx, cy = 420, 262
    lz.alpha_composite(capa, (int(cx - capa.width / 2), int(cy - capa.height / 2)))

def carta_en_vivo(lz, t):
    """Arriba a la izquierda: la última carta jugada."""
    rel = t - T_TIRA[1]
    if rel < 0:
        return
    a = salir(rel / 0.25)
    c = carta(TIRA, 92)
    d = ImageDraw.Draw(lz)
    f = fuente(22, 800)
    sombra(lz, (34, 34, 34 + 92, 34 + c.height), r=8, a=120, blur=8)
    cc = c.resize((max(1, int(92 * a)), max(1, int(c.height * a))))
    lz.alpha_composite(cc, (int(80 - cc.width / 2), int(34 + c.height / 2 - cc.height / 2)))
    d.text((140, 40), "EN LA MESA", font=f, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((140, 70), "Doce de copa · GPT", font=fuente(22, 600), fill=(235, 235, 235), stroke_width=3, stroke_fill=(0, 0, 0))

def habla(t, quien):
    for t0, clave, q in LINEAS:
        if q == quien and t0 <= t <= t0 + TIEMPOS[clave]["dur"]:
            return True
    return False

def cuadro(n):
    t = n / FPS
    ruta = f"{CUAD}/f{n:04d}.png"
    if not os.path.exists(ruta):          # cuadro impar de la toma A: interpolado (ver interpolar())
        ruta = f"{CUAD}/interp/f{n:04d}.png"
    if os.path.exists(ruta):
        im = Image.open(ruta).convert("RGBA")
    else:                                 # el último impar: mezcla de los vecinos
        im = Image.blend(Image.open(f"{CUAD}/f{n - 1:04d}.png").convert("RGBA"),
                         Image.open(f"{CUAD}/f{n + 1:04d}.png").convert("RGBA"), 0.5)
    if im.size != (W, H):
        im = im.resize((W, H), Image.LANCZOS)
    lz = im
    if n < CORTE:
        # fundido de entrada
        rotulo(lz, t)
        subtitulo(lz, t, LINEAS[0][0], "1002", (255, 255, 255))
        if t < 0.3:
            neg = Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.3))))
            lz.alpha_composite(neg)
    else:
        jug = [TIRA] if t >= T_TIRA[1] else []
        a = ease((n - CORTE) / 8)
        capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
        panel(capa, "claude", 34, 420, "izq", [], habla(t, "claude"), t)
        panel(capa, "gpt", W - 34, 370, "der", jug, habla(t, "gpt"), t)
        sombra(capa, (W - 34 - 250, 34, W - 34, 34 + 330), r=10, a=120, blur=12)
        capa.alpha_composite(ANOT, (W - 34 - 250, 34))
        carta_en_vivo(capa, t)
        if a < 1:
            al = np.array(capa); al[..., 3] = (al[..., 3] * a).astype(np.uint8); capa = Image.fromarray(al)
        lz.alpha_composite(capa)
        if t >= T_CANTO:
            canto(lz, t)
            if t - T_CANTO < 2 / FPS:   # flash de 2 cuadros
                lz.alpha_composite(Image.new("RGBA", lz.size, (255, 255, 255, 60)))
        else:
            subtitulo(lz, t, LINEAS[1][0], "3006", VERDE)
    if t > TOTAL - 0.35:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * min(1, (t - TOTAL + 0.35) / 0.35)))))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
SR = 48000
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(4)
voz, musica, pista = (np.zeros(N, np.float32) for _ in range(3))
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def mezclar(dst, s, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s)); dst[i0:i1] += s[:i1 - i0] * vol
def leer(clave):
    with wave.open(f"{VOCES}/{clave}.wav") as w:
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
for t0, clave, q in LINEAS:
    mezclar(voz, leer(clave), t0, 10 ** (2.5 / 20))
# guitarra criolla (Karplus-Strong) solo en la presentación, La menor, 96 bpm
def cuerda(f, d=1.6):
    n = int(d * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    out = np.empty(n, np.float32)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out
acordes = [[110, 164.8, 220, 261.6, 329.6], [98, 146.8, 196, 246.9, 293.7], [87.3, 130.8, 174.6, 220, 261.6], [82.4, 123.5, 164.8, 207.7, 246.9]]
_ks = {}
paso = 60 / 96 / 2
k = 0
tt = 0.0
while tt < B0 + 0.6:
    ac = acordes[(k // 8) % 4]
    patron = [0, 3, 2, 4, 1, 3, 2, 4]
    f = ac[patron[k % 8]]
    if f not in _ks:
        _ks[f] = cuerda(f)
    mezclar(musica, _ks[f], tt, 0.35 if k % 8 == 0 else 0.22)
    k += 1; tt += paso
fade = np.clip((B0 + 0.4 - np.arange(N) / SR) / 0.5, 0, 1).astype(np.float32)
musica *= fade
# patio: viento suave y pajaritos
amb = pb(rng.normal(0, 1, N).astype(np.float32), 120)
pista += amb / (np.abs(amb).max() + 1e-6) * 0.05
def pajaro():
    n = int(rng.uniform(0.08, 0.2) * SR); t_ = np.arange(n) / SR
    f0 = rng.uniform(2600, 4200)
    f = f0 + rng.uniform(-900, 900) * np.sin(np.pi * t_ / t_[-1]) + 400 * np.sin(2 * np.pi * rng.uniform(18, 30) * t_)
    return (np.sin(np.cumsum(2 * np.pi * f / SR)) * np.sin(np.pi * t_ / t_[-1]) ** 2).astype(np.float32)
for tp in (0.8, 4.2, 8.9):
    for j in range(int(rng.integers(2, 4))):
        mezclar(pista, pajaro() * 0.035, tp + j * rng.uniform(0.12, 0.25))
# click al tirar (lo único de efectos, como Santi)
n_ = int(0.1 * SR); t_ = np.arange(n_) / SR
click = (rng.normal(0, 1, n_) * np.exp(-t_ * 70) + np.sin(2 * np.pi * 200 * t_) * np.exp(-t_ * 45) * 0.6).astype(np.float32)
click /= np.abs(click).max()
mezclar(pista, click * 0.8, T_TIRA[1] - 0.02)
n_ = int(0.25 * SR); t_ = np.arange(n_) / SR
roce = pb(rng.normal(0, 1, n_).astype(np.float32), 6) * np.sin(np.pi * t_ / t_[-1]) ** 2
mezclar(pista, roce / np.abs(roce).max() * 0.25, T_TIRA[0])
env = pb(np.abs(voz), int(0.08 * SR)); env /= (np.percentile(env[env > 1e-4], 95) + 1e-6)
duck = pb(1 - 0.55 * np.clip(env * 1.5, 0, 1), int(0.15 * SR))
pista += voz + musica * 0.5 * duck
pista *= np.clip((TOTAL - np.arange(N) / SR) / 0.35, 0, 1)
pista = pista / (np.abs(pista).max() + 1e-6) * 0.89
wav = SALIDA + ".wav"
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((pista[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())

# ------------------------------------------------------------------ video
def interpolar():
    """Toma A renderizada de a 2 cuadros: los del medio se calculan con minterpolate (flujo óptico)."""
    pares = sorted(int(f[1:5]) for f in os.listdir(CUAD) if f.startswith("f") and int(f[1:5]) < CORTE)
    if len(pares) == CORTE:
        return
    os.makedirs(f"{CUAD}/interp", exist_ok=True)
    lst = f"{CUAD}/interp/lista.txt"
    with open(lst, "w") as fl:
        for n in range(0, CORTE, 2):
            fl.write(f"file '{CUAD}/f{n:04d}.png'\nduration {2 / FPS}\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst,
                    "-vf", f"fps={FPS // 2},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1",
                    "-start_number", "0", f"{CUAD}/interp/f%04d.png"], check=True)
interpolar()
solo = os.environ.get("SOLO")
if solo:
    for n in [int(x) for x in solo.split(",")]:
        cuadro(n).save(f"{SALIDA}_{n:04d}.jpg", quality=90)
    sys.exit()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "slow", "-crf", "16",
                       "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SALIDA],
                      stdin=subprocess.PIPE)
for n in range(NF):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait()
print("OK", SALIDA)
