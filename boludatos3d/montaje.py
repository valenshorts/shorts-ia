"""Montaje de los videos 3D de Boludatos (1080x1920): narración + planos 3D en loop + subtítulos v3.

Uso: python3 boludatos3d/montaje.py <guion.json> <renders> <voces|-> <salida.mp4> [rapido]
Reglas (las del montaje v3 del truco): zona segura (arriba y<210, botones x>930 en y 820-1560, abajo y>1520),
máximo 2 elementos encima a la vez, subtítulos chicos sin caja con karaoke amarillo.
"""
import json, math, os, re, subprocess, sys, wave, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

G = json.load(open(sys.argv[1]))
R, VOC, SALIDA = sys.argv[2], (None if sys.argv[3] == "-" else sys.argv[3]), sys.argv[4]
RAPIDO = len(sys.argv) > 5
W, H, FPS, SR = 1080, 1920, 30, 48000
F_ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
F_ARCH = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
AMARILLO = (255, 214, 10)
CX, SUBW = 520, 800
MOOD = G.get("musica", "tension")
_FC = {}
def fz(p, s, peso=None):
    k = (p, s, peso)
    if k not in _FC:
        f = ImageFont.truetype(p, s)
        if peso:
            try: f.set_variation_by_axes([peso])
            except Exception: pass
        _FC[k] = f
    return _FC[k]

tiempos = json.load(open(f"{VOC}/tiempos.json")) if VOC else {}
def dur_voz(i, txt):
    return tiempos[str(i)]["dur"] if str(i) in tiempos else 0.4 + 0.33 * len(txt.split())

# ------------------------------------------------------------------ línea de tiempo
plan, t = [], 0.0
for i, l in enumerate(G["lineas"]):
    d = dur_voz(i, l["texto"])
    plan.append(dict(i=i, t0=t, voz0=t + 0.05, t1=t + d + 0.22, **l))
    t += d + 0.22
FIN = 1.7
plan.append(dict(i=-1, t0=t, t1=t + FIN, plano=G["lineas"][-1]["plano"], final=True, texto=""))
TOTAL = t + FIN
print(f"duración {TOTAL:.1f} s")

FR = {}
for f in glob.glob(f"{R}/*.png"):
    m = re.match(r"(.+)_(\d+)\.png$", os.path.basename(f))
    if m:
        FR.setdefault(m.group(1), {})[int(m.group(2))] = f
_cache = {}
def cuadro_plano(plano, tt):
    fs = FR[plano]; n = len(fs)
    if plano == "gota" or plano.startswith("puerta2"):
        k = min(n - 1, int(tt * 10))                        # una sola vez (la gota cae, la puerta se abre)
    else:
        k = int(tt * (10 if n > 4 else 3)) % n
    p = fs[sorted(fs)[k]]
    if p not in _cache:
        if len(_cache) > 60:
            _cache.pop(next(iter(_cache)))
        _cache[p] = Image.open(p).convert("RGB").resize((W, H), Image.LANCZOS)
    return _cache[p]

def zoom(im, z, cx=0.5, cy=0.5):
    if z <= 1.001:
        return im
    cw, ch = W / z, H / z
    x0 = min(max(cx * W - cw / 2, 0), W - cw); y0 = min(max(cy * H - ch / 2, 0), H - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)

_yy, _xx = np.mgrid[0:H, 0:W]
VIN = np.clip((np.sqrt(((_xx - W / 2) / (W * 0.6)) ** 2 + ((_yy - H / 2) / (H * 0.6)) ** 2) - 0.5) / 0.6, 0, 1)[..., None].astype(np.float32)
del _yy, _xx
rng = np.random.default_rng(3)
GRANO = [(rng.normal(0, 1, (H // 4, W // 4)) * 5).astype(np.float32) for _ in range(6)]   # grano suave y grueso: con mucho grano el mp4 pesa 300 MB

def post(im, tt, p):
    a = np.asarray(im).astype(np.float32)
    if MOOD == "terror":
        parp = 1.0 - (0.35 if (int(tt * 30) % 47 in (0, 1, 2)) else 0.0)       # parpadeo de luz
        a = a * (1 - 0.8 * VIN) * parp
        g = GRANO[int(tt * 24) % 6]
        a += np.repeat(np.repeat(g, 4, 0), 4, 1)[..., None]
        a = (a - 128) * 1.1 + 128
    elif MOOD == "comedia":
        a = a * (1 - 0.25 * VIN) * 1.03
    else:
        a = a * (1 - 0.45 * VIN)
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def texto_c(d, x, y, txt, f, fill, sw=0):
    tw = d.textlength(txt, font=f)
    d.text((x - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))

def pildora(lz, txt, y=244, col=(220, 35, 35)):
    d = ImageDraw.Draw(lz); f = fz(F_ARCH, 30); tw = d.textlength(txt, font=f)
    d.rounded_rectangle((540 - tw / 2 - 28, y - 6, 540 + tw / 2 + 28, y + 46), radius=26, fill=col + (235,))
    d.text((540 - tw / 2, y + 2), txt, font=f, fill=(255, 255, 255))

def subtitulo(lz, p, tt):
    txt = p["texto"]
    for k, v in G.get("censura", {}).items():
        txt = re.sub(k, v, txt, flags=re.I)
    pal = txt.split()
    tl = tt - p["voz0"]
    if str(p["i"]) in tiempos:
        ws = tiempos[str(p["i"])]["palabras"]
        act = max([k for k, (a, b, w) in enumerate(ws) if a <= tl + 0.04] or [-1])
    else:
        act = int(max(0, tl) / 0.33)
    act = min(act, len(pal) - 1)
    d = ImageDraw.Draw(lz)
    f = fz(F_MONT, 50, 900)
    lineas, cur = [], []
    for k, w in enumerate(pal):
        if cur and d.textlength(" ".join(pal[j] for j in cur + [k]), font=f) > SUBW:
            lineas.append(cur); cur = [k]
        else:
            cur.append(k)
    lineas.append(cur)
    li = next(i for i, ln in enumerate(lineas) if max(0, act) in ln)
    ini = min(max(0, li - li % 2), max(0, len(lineas) - 2))
    vis = lineas[ini:ini + 2]
    y0 = 1430 - len(vis) * 64
    for j, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = CX - d.textlength(frase, font=f) / 2
        for k in ln:
            col = AMARILLO if k == act else ((255, 255, 255) if k < act else (255, 255, 255, 120))
            if "*" in pal[k] and k <= act:
                col = AMARILLO
            d.text((x, y0 + j * 64), pal[k], font=f, fill=col, stroke_width=6, stroke_fill=(0, 0, 0))
            x += d.textlength(pal[k] + " ", font=f)

def mensaje(lz, txt, k):
    """Notificación del celular (terror), arriba, en la zona segura."""
    d = ImageDraw.Draw(lz)
    a = int(255 * min(1, k * 4))
    x0, x1, y0 = 120, 900, 380
    d.rounded_rectangle((x0, y0, x1, y0 + 150), radius=34, fill=(28, 28, 32, int(a * 0.92)))
    d.text((x0 + 36, y0 + 24), "MENSAJE · TU NÚMERO", font=fz(F_ARCH, 24), fill=(150, 150, 160, a))
    d.text((x0 + 36, y0 + 66), txt, font=fz(F_MONT, 44, 800), fill=(255, 255, 255, a))

def opciones(lz, ops, k):
    d = ImageDraw.Draw(lz)
    for j, o in enumerate(ops):
        kk = min(1, max(0, (k - j * 0.15) * 4))
        if kk <= 0:
            continue
        f = fz(F_ANTON, 78)
        tw = d.textlength(o, font=f)
        y = 700 + j * 150
        col = [(220, 40, 40), (40, 120, 230)][j % 2]
        d.rounded_rectangle((CX - tw / 2 - 40, y, CX + tw / 2 + 40, y + 118), radius=30, fill=col + (int(240 * kk),))
        d.text((CX - tw / 2, y + 12), o, font=f, fill=(255, 255, 255, int(255 * kk)))

def cartel_final(lz, txt, k):
    d = ImageDraw.Draw(lz)
    fs = 52
    while d.textlength(txt, font=fz(F_ARCH, fs)) > 760:
        fs -= 2
    f = fz(F_ARCH, fs); tw = d.textlength(txt, font=f)
    a = int(255 * min(1, k * 4))
    d.rounded_rectangle((CX - tw / 2 - 30, 1250, CX + tw / 2 + 30, 1250 + fs + 44), radius=36, fill=AMARILLO + (a,))
    d.text((CX - tw / 2, 1268), txt, font=f, fill=(15, 15, 15, a))

def cuadro(n):
    tt = n / FPS
    p = next((x for x in plan if x["t0"] <= tt < x["t1"]), plan[-1])
    tl = tt - p["t0"]
    # el empuje sigue mientras el plano no cambia
    ini = p["t0"]
    for q in reversed([x for x in plan if x["t0"] <= p["t0"]]):
        if q["plano"] != p["plano"]:
            break
        ini = q["t0"]
    dur_pl = max(1.0, p["t1"] - ini)
    base = cuadro_plano(p["plano"], tt - ini)
    corte = tl < 0.07 and p["t0"] == ini and n > 0
    z = 1.0 + 0.06 * min(1, (tt - ini) / dur_pl) + (0.03 * max(0, 1 - (tt - ini) / 0.2) if p["t0"] == ini else 0)
    im = zoom(base, z, 0.5, 0.48)
    im = post(im, tt, p)
    if corte:
        im = Image.blend(im, Image.new("RGB", (W, H), (255, 255, 255)), 0.35 if MOOD != "terror" else 0.0)
    lz = im.convert("RGBA")
    # degradé suave abajo para el subtítulo
    g = Image.linear_gradient("L").resize((W, 700)).point(lambda v: int(v * 0.55))
    c = Image.new("RGBA", (W, 700), (0, 0, 0, 255)); c.putalpha(g); lz.alpha_composite(c, (0, H - 700))
    if p.get("final"):
        if G["final"].get("opciones"):
            opciones(lz, G["final"]["opciones"], tl)
        cartel_final(lz, G["final"]["pregunta"], tl)
        return lz.convert("RGB")
    # 1) arriba: título del video en el primer plano / mensaje del celular
    if p.get("mensaje"):
        mensaje(lz, p["mensaje"], tl)
    elif p["i"] == 0 and G.get("titulo"):
        pildora(lz, G["titulo"], col=(220, 35, 35) if MOOD != "comedia" else (40, 110, 220))
    if p["plano"] == "opciones" and G["final"].get("opciones"):
        opciones(lz, G["final"]["opciones"], tt - ini)
    # 2) subtítulo
    subtitulo(lz, p, tt)
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
N = int(TOTAL * SR) + SR
pista, voz, mus = np.zeros(N, np.float32), np.zeros(N, np.float32), np.zeros(N, np.float32)
ar = np.random.default_rng(5)
te = np.arange(N) / SR
def mez(dst, s, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s)); dst[i0:i1] += s[:i1 - i0] * vol
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def whoosh(d=0.3):
    s = pb(ar.normal(0, 1, int(d * SR)).astype(np.float32), 8) * np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2
    return s / (np.abs(s).max() + 1e-6)
def boom(f=45, d=1.0):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f + 70 * np.exp(-tt * 18)) * tt) * np.exp(-tt * 3.5)
    return (s / np.abs(s).max()).astype(np.float32)
def pluck(f, d=0.35):
    n = int(d * SR); tt = np.arange(n) / SR
    return ((np.sin(2 * np.pi * f * tt) + 0.4 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 12)).astype(np.float32)
def latido():
    n = int(0.5 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 18)
    s[int(0.18 * SR):] += np.sin(2 * np.pi * 50 * tt[:n - int(0.18 * SR)]) * np.exp(-tt[:n - int(0.18 * SR)] * 18) * 0.7
    return s.astype(np.float32)

if MOOD == "tension":
    paso = 60 / 100 / 2
    notas = [55, 55, 65.4, 55, 49, 49, 61.7, 49]
    for k in range(int(TOTAL / paso)):
        mez(mus, pluck(notas[k % 8] * 2, 0.3), k * paso, 0.6)
    mus += (np.sin(2 * np.pi * 110 * te) + np.sin(2 * np.pi * 164.8 * te)).astype(np.float32) * 0.05
elif MOOD == "terror":
    mus += (np.sin(2 * np.pi * 41 * te) * 0.25 + np.sin(2 * np.pi * 43.3 * te) * 0.2 +
            np.sin(2 * np.pi * 293 * te + 2 * np.sin(2 * np.pi * 0.3 * te)) * 0.03).astype(np.float32)
    for k in range(int(TOTAL / 1.1)):
        mez(mus, latido(), 0.8 + k * 1.1 * (0.85 if k > TOTAL / 2.2 else 1), 0.5)
else:  # comedia: bajo saltarín + pizzicato en mayor
    paso = 60 / 128 / 2
    bajo = [98, 0, 147, 0, 110, 0, 165, 0]
    mel = [392, 494, 587, 494, 440, 523, 659, 523]
    for k in range(int(TOTAL / paso)):
        if bajo[k % 8]:
            mez(mus, pluck(bajo[k % 8], 0.25), k * paso, 0.7)
        if k % 2 == 0:
            mez(mus, pluck(mel[(k // 2) % 8], 0.2), k * paso, 0.25)
for p in plan:
    if p.get("final"):
        mez(pista, boom(55) * 0.6, p["t0"])
        continue
    if p["i"] == 0 or plan[p["i"] - 1]["plano"] != p["plano"]:
        mez(pista, whoosh() * 0.35, p["t0"] - 0.1)
    if MOOD == "terror" and p["plano"] in ("figura", "figura_cerca") and plan[p["i"] - 1]["plano"] != p["plano"]:
        mez(pista, boom(38, 1.4) * 0.9, p["t0"])
    if p.get("mensaje"):
        mez(pista, pluck(1320, 0.4) * 0.5, p["t0"] + 0.05); mez(pista, pluck(1760, 0.4) * 0.4, p["t0"] + 0.18)
    if VOC and os.path.exists(f"{VOC}/{p['i']:02d}.wav"):
        with wave.open(f"{VOC}/{p['i']:02d}.wav") as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        mez(voz, v, p["voz0"], 10 ** (2.5 / 20))
env = pb(np.abs(voz), int(0.08 * SR))
if (env > 1e-4).any():
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6)
duck = pb(pb(1 - 0.6 * np.clip(env * 1.5, 0, 1), int(0.12 * SR)), int(0.12 * SR))
pista += voz + mus * 0.2 * duck
techo = 10 ** (-1 / 20)
pista = pista / (np.percentile(np.abs(pista), 99.7) + 1e-6) * techo * 0.9
g, act = np.ones(N, np.float32), 1.0
for i in range(0, N, 480):
    m = np.abs(pista[i:i + 480]).max()
    obj = min(1.0, techo / (m + 1e-9)); act = obj if obj < act else act + (obj - act) * 0.02; g[i:i + 480] = act
pista = np.clip(pista * pb(g, 480), -techo, techo)
wav = SALIDA + ".wav"
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((pista * 32767).astype(np.int16).tobytes())

ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                       "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast" if RAPIDO else "slow",
                       "-crf", "20" if RAPIDO else "16", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-shortest", "-movflags", "+faststart", SALIDA], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait(); os.remove(wav)
hoja = [cuadro(int((p["t0"] + (p["t1"] - p["t0"]) * 0.6) * FPS)).resize((180, 320)) for p in plan]
H2 = Image.new("RGB", (180 * len(hoja), 320))
for i, im in enumerate(hoja):
    H2.paste(im, (i * 180, 0))
H2.save(SALIDA.replace(".mp4", "_hoja.jpg"))
print("LISTO", SALIDA, f"{TOTAL:.1f}s")
