"""Montaje del terror interactivo (serie "Elegí vos"), versión 2.

Uso: python3 boludatos3d/montaje_terror.py <guion.json> <renders> <voces|-> <salida.mp4> [rapido]

Qué tiene:
- Gancho de 1 s: la cara de la cosa en la oscuridad + título en Cinzel.
- Movimiento suave: mezcla entre los cuadros renderizados + cámara en mano.
- Notificación estilo iPhone (Inter) que baja desde arriba; glitch y aberración de color en los sustos.
- Susto al final del plano marcado con "susto": silencio de golpe, corte a la cara, chillido y golpe.
- Opciones A/B con pantalla partida (ventana | frazada), final corto.
- Música 100 % por código: zumbido grave desafinado, cluster disonante que crece, cajita de música en menor
  desafinada con reverb, latido que se acelera, riser antes del susto, vibración del celu y crujido de la puerta.
"""
import glob, json, math, os, re, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

G = json.load(open(sys.argv[1]))
R, VOC, SALIDA = sys.argv[2], (None if sys.argv[3] == "-" else sys.argv[3]), sys.argv[4]
RAPIDO = len(sys.argv) > 5
W, H, FPS, SR = 1080, 1920, 30, 48000
AQUI = os.path.dirname(os.path.abspath(__file__))
F_SUB = f"{AQUI}/fuentes/SpecialElite-Regular.ttf"
F_TIT = f"{AQUI}/fuentes/Cinzel.ttf"
F_UI = f"{AQUI}/fuentes/Inter.ttf"
ROJO = (225, 35, 35)
CX, SUBW = 520, 820
_FC = {}
def fz(p, s, peso=None):
    k = (p, s, peso)
    if k not in _FC:
        f = ImageFont.truetype(p, s)
        if peso:
            try:
                f.set_variation_by_axes([peso] if "Cinzel" in p else [14, peso] if "Inter" in p else [peso])
            except Exception:
                try: f.set_variation_by_axes([peso])
                except Exception: pass
        _FC[k] = f
    return _FC[k]

tiempos = json.load(open(f"{VOC}/tiempos.json")) if VOC else {}
def dur_voz(i, txt):
    return tiempos[str(i)]["dur"] if str(i) in tiempos else 0.4 + 0.33 * len(txt.split())

# ------------------------------------------------------------------ línea de tiempo
GANCHO = 1.1
SUSTO = 0.75
plan, t = [], 0.0
if G.get("gancho"):
    plan.append(dict(i=-2, t0=0.0, t1=GANCHO, plano=G["gancho"], gancho=True, texto=""))
    t = GANCHO
for i, l in enumerate(G["lineas"]):
    d = dur_voz(i, l["texto"])
    pre = 1.35 if l.get("sfx") == "toc" else 0.0
    p = dict(i=i, t0=t, voz0=t + 0.08 + pre, t1=t + pre + d + 0.25, **{k: v for k, v in l.items() if k != "susto"})
    plan.append(p)
    t = p["t1"]
    if l.get("susto"):
        plan.append(dict(i=-3, t0=t, t1=t + SUSTO, plano=l["susto"], es_susto=True, texto=""))
        t += SUSTO
FIN = 0.6
plan.append(dict(i=-1, t0=t, t1=t + FIN, plano="opciones", final=True, texto=""))
TOTAL = t + FIN
print(f"duración {TOTAL:.1f} s")

FR = {}
for f in glob.glob(f"{R}/*.png"):
    m = re.match(r"(.+)_(\d+)\.png$", os.path.basename(f))
    if m:
        FR.setdefault(m.group(1), {})[int(m.group(2))] = f
_cache = {}
def img(path):
    if path not in _cache:
        if len(_cache) > 50:
            _cache.pop(next(iter(_cache)))
        _cache[path] = Image.open(path).convert("RGB").resize((W, H), Image.LANCZOS)
    return _cache[path]

def cuadro_plano(plano, u):
    """u: 0→1 a lo largo del plano. Mezcla entre cuadros vecinos para que el movimiento sea continuo."""
    fs = FR[plano]; ks = sorted(fs); n = len(ks)
    if n == 1:
        return img(fs[ks[0]])
    x = min(max(u, 0), 0.9999) * (n - 1)
    a, b = int(x), min(int(x) + 1, n - 1)
    return Image.blend(img(fs[ks[a]]), img(fs[ks[b]]), x - a)

def mano(tt, fuerza=1.0):
    """Cámara en mano: suma de senos lentos."""
    dx = (math.sin(tt * 1.3) * 6 + math.sin(tt * 2.9 + 1) * 3) * fuerza
    dy = (math.sin(tt * 1.1 + 2) * 5 + math.sin(tt * 3.7) * 2) * fuerza
    rot = (math.sin(tt * 0.9) * 0.35) * fuerza
    return dx, dy, rot

def encuadre(im, z, dx, dy, rot):
    if abs(rot) > 0.01:
        im = im.rotate(rot, resample=Image.BILINEAR)
    z = max(z, 1.02)
    cw, ch = W / z, H / z
    x0 = min(max(W / 2 - cw / 2 + dx, 0), W - cw); y0 = min(max(H * 0.48 - ch / 2 + dy, 0), H - ch)
    return im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((W, H), Image.BILINEAR)

_yy, _xx = np.mgrid[0:H, 0:W]
VIN = np.clip((np.sqrt(((_xx - W / 2) / (W * 0.58)) ** 2 + ((_yy - H * 0.47) / (H * 0.58)) ** 2) - 0.45) / 0.6, 0, 1)[..., None].astype(np.float32)
del _yy, _xx
rng = np.random.default_rng(3)
GRANO = [(rng.normal(0, 1, (H // 4, W // 4)) * 5).astype(np.float32) for _ in range(6)]

def grado(im, tt, aberr=0.0, glitch=0.0, flash=0.0, interior=False):
    a = np.asarray(im).astype(np.float32)
    if interior:                                                  # escenas oscuras: levantar sombras sin lavar
        a = 255 * (a / 255) ** (interior if isinstance(interior, float) else 0.72)
    a = a * np.array([0.92, 0.98, 1.08])                     # frío, azulado
    parp = 1.0 - (0.4 if (int(tt * 30) % 53 in (0, 1)) else 0.0)
    a = a * (1 - (0.6 if interior else 0.85) * VIN) * parp
    a += np.repeat(np.repeat(GRANO[int(tt * 24) % 6], 4, 0), 4, 1)[..., None]
    a = (a - 120) * 1.12 + 120
    if aberr:
        s = int(aberr)
        a[..., 0] = np.roll(a[..., 0], s, axis=1); a[..., 2] = np.roll(a[..., 2], -s, axis=1)
    if glitch:
        rr = np.random.default_rng(int(tt * 1000))
        for _ in range(int(6 * glitch)):
            y = rr.integers(0, H - 80); h = rr.integers(10, 80)
            a[y:y + h] = np.roll(a[y:y + h], rr.integers(-60, 60), axis=1)
    if flash:
        a = a * (1 - flash) + 255 * flash
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def texto_c(d, x, y, txt, f, fill, sw=0, sc=(0, 0, 0)):
    tw = d.textlength(txt, font=f)
    d.text((x - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=sc)

def titulo(lz, k):
    """Título en Cinzel con brillo rojo, arriba en la zona segura (y≈240)."""
    a = int(255 * min(1, k * 3))
    capa = Image.new("RGBA", (W, 300), (0, 0, 0, 0)); dc = ImageDraw.Draw(capa)
    texto_c(dc, CX, 30, G.get("titulo", ""), fz(F_TIT, 92, 800), ROJO + (a,))
    capa = capa.filter(ImageFilter.GaussianBlur(12))
    lz.alpha_composite(capa, (0, 210))
    d = ImageDraw.Draw(lz)
    texto_c(d, CX, 240, G.get("titulo", ""), fz(F_TIT, 92, 800), (245, 235, 225, a), 3, (60, 0, 0))
    if G.get("subtitulo_titulo"):
        texto_c(d, CX, 352, G["subtitulo_titulo"], fz(F_TIT, 40, 600), (210, 200, 195, a))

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
    f = fz(F_SUB, 58)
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
    y0 = 1440 - len(vis) * 70
    for j, ln in enumerate(vis):
        frase = " ".join(pal[k] for k in ln)
        x = CX - d.textlength(frase, font=f) / 2
        for k in ln:
            base_c = (255, 196, 210) if p.get("quien") == "gpt" else (240, 236, 228)
            if k == act:
                col = (255, 70, 60) if p.get("quien") != "gpt" else (255, 120, 170)
            elif k < act:
                col = base_c
            else:
                col = base_c + (90,)
            d.text((x, y0 + j * 70), pal[k], font=f, fill=col, stroke_width=5, stroke_fill=(0, 0, 0))
            x += d.textlength(pal[k] + " ", font=f)

def notificacion(lz, txt, k):
    """Banner estilo iPhone que baja desde arriba (y 230-380)."""
    e = 1 - (1 - min(1, k / 0.35)) ** 3
    y0 = int(150 + 90 * e)
    a = int(255 * min(1, k * 4))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1 = 90, 930
    d.rounded_rectangle((x0, y0, x1, y0 + 170), radius=44, fill=(38, 38, 42, int(a * 0.94)))
    d.rounded_rectangle((x0 + 30, y0 + 34, x0 + 120, y0 + 124), radius=22, fill=(52, 199, 89, a))
    d.ellipse((x0 + 50, y0 + 56, x0 + 100, y0 + 98), fill=(255, 255, 255, a))
    d.text((x0 + 145, y0 + 30), "MENSAJES", font=fz(F_UI, 26, 600), fill=(170, 170, 178, a))
    d.text((x1 - 110, y0 + 30), "ahora", font=fz(F_UI, 26, 500), fill=(170, 170, 178, a))
    d.text((x0 + 145, y0 + 68), "Tu número", font=fz(F_UI, 36, 700), fill=(255, 255, 255, a))
    d.text((x0 + 145, y0 + 112), txt, font=fz(F_UI, 36, 400), fill=(235, 235, 240, a))
    lz.alpha_composite(capa)

def whatsapp_aviso(lz, k):
    e = 1 - (1 - min(1, k / 0.35)) ** 3
    y0 = int(150 + 90 * e); a = int(255 * min(1, k * 4))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1 = 90, 930
    d.rounded_rectangle((x0, y0, x1, y0 + 170), radius=44, fill=(38, 38, 42, int(a * 0.94)))
    d.rounded_rectangle((x0 + 30, y0 + 34, x0 + 120, y0 + 124), radius=24, fill=(37, 211, 102, a))
    d.ellipse((x0 + 48, y0 + 52, x0 + 102, y0 + 106), outline=(255, 255, 255, a), width=6)
    d.text((x0 + 145, y0 + 30), "WHATSAPP", font=fz(F_UI, 26, 600), fill=(170, 170, 178, a))
    d.text((x1 - 110, y0 + 30), "ahora", font=fz(F_UI, 26, 500), fill=(170, 170, 178, a))
    d.text((x0 + 145, y0 + 68), "Mamá", font=fz(F_UI, 36, 700), fill=(255, 255, 255, a))
    xm, ym = x0 + 152, y0 + 118                                     # micrófono dibujado
    d.rounded_rectangle((xm, ym, xm + 14, ym + 24), radius=7, fill=(37, 211, 102, a))
    d.arc((xm - 6, ym + 6, xm + 20, ym + 32), 0, 180, fill=(37, 211, 102, a), width=3)
    d.text((xm + 34, ym - 6), "Mensaje de voz (0:04)", font=fz(F_UI, 34, 400), fill=(235, 235, 240, a))
    lz.alpha_composite(capa)

ONDA = [0.25 + 0.75 * abs(math.sin(i * 0.7) * math.sin(i * 0.23 + 1)) for i in range(34)]
def whatsapp_audio(lz, k, dur):
    """Burbuja de nota de voz (modo oscuro), con la onda avanzando mientras suena."""
    a = int(255 * min(1, k * 5)); prog = min(1, max(0, (k - 0.08) / max(0.5, dur)))
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(capa)
    x0, x1, y0 = 120, 900, 300
    d.rounded_rectangle((x0, y0, x1, y0 + 150), radius=30, fill=(32, 44, 51, int(a * 0.96)))
    d.ellipse((x0 + 22, y0 + 25, x0 + 122, y0 + 125), fill=(120, 110, 105, a))      # foto de "Mamá"
    texto_c(d, x0 + 72, y0 + 48, "M", fz(F_UI, 46, 700), (255, 255, 255, a))
    d.polygon([(x0 + 150, y0 + 48), (x0 + 150, y0 + 102), (x0 + 192, y0 + 75)], fill=(220, 225, 228, a))   # play
    bx = x0 + 220
    paso = (x1 - 40 - bx) / len(ONDA)                               # que las barritas entren en la burbuja
    for i, h in enumerate(ONDA):
        hh = int(10 + 44 * h); x = int(bx + i * paso)
        col = (37, 211, 102, a) if i / len(ONDA) < prog else (160, 170, 175, a)
        d.rounded_rectangle((x, y0 + 75 - hh // 2, x + max(4, int(paso * 0.5)), y0 + 75 + hh // 2), radius=3, fill=col)
    seg = int(prog * 4)
    d.text((bx, y0 + 112), f"0:0{seg}", font=fz(F_UI, 26, 500), fill=(160, 170, 175, a))
    d.text((x1 - 90, y0 + 112), "3:10", font=fz(F_UI, 26, 500), fill=(160, 170, 175, a))
    lz.alpha_composite(capa)

def opciones(lz, k):
    """Pantalla partida: arriba A (ventana), abajo B (frazada), con etiquetas en Cinzel."""
    ops, planos = G["final"]["opciones"], G["final"]["opciones_planos"]
    e = min(1, k / 0.25)
    for j, (o, pl) in enumerate(zip(ops, planos)):
        im = grado(cuadro_plano(pl, 0.5 + 0.5 * math.sin(k)), k + j, interior=0.5 if pl == "puerta_entrada" else True)
        mitad = im.crop((0, int(H * 0.25), W, int(H * 0.75))).resize((W, H // 2))
        mitad = mitad.convert("RGBA")
        y = 0 if j == 0 else H // 2
        if e < 1:
            mitad.putalpha(int(255 * e))
        lz.alpha_composite(mitad, (0, y))
        d = ImageDraw.Draw(lz)
        f = fz(F_TIT, 84, 800)
        col = ROJO if j == 0 else (70, 130, 235)
        yy = y + (420 if j == 0 else 70)
        tw = d.textlength(o, font=f)
        d.rounded_rectangle((CX - tw / 2 - 34, yy - 10, CX + tw / 2 + 34, yy + 106), radius=18, fill=(0, 0, 0, 170), outline=col, width=5)
        texto_c(d, CX, yy, o, f, (245, 240, 235))
    d = ImageDraw.Draw(lz)
    d.rectangle((0, H // 2 - 4, W, H // 2 + 4), fill=(0, 0, 0))

def cuadro(n):
    tt = n / FPS
    p = next((x for x in plan if x["t0"] <= tt < x["t1"]), plan[-1])
    tl = tt - p["t0"]
    # inicio del plano (las líneas seguidas con el mismo plano son un solo plano)
    ini, fin = p["t0"], p["t1"]
    idx = plan.index(p)
    j = idx
    while j > 0 and plan[j - 1]["plano"] == p["plano"] and not plan[j - 1].get("gancho"):
        j -= 1; ini = plan[j]["t0"]
    j = idx
    while j + 1 < len(plan) and plan[j + 1]["plano"] == p["plano"] and not plan[j + 1].get("final"):
        j += 1; fin = plan[j]["t1"]
    u = (tt - ini) / max(0.5, fin - ini)
    if p["plano"] == "opciones" or p.get("final"):
        ops_pl = G["final"]["opciones_planos"]
        tv = tt - p.get("voz0", p["t0"])
        ws = tiempos.get(str(p["i"]), {}).get("palabras", []) if p["i"] >= 0 else []
        t_b = next((a for a, b, w in ws if w.upper().startswith("B")), None)
        modo, cual = "split", None
        if not p.get("final"):
            if t_b is not None:                                    # "A: … B: …": A entera, después B entera
                cual = 0 if tv < t_b else 1; modo = "full"
            else:                                                  # "¿Cuál de las dos…?": cortes que se aceleran
                largo = p["t1"] - p["t0"]
                if tl < largo * 0.72:
                    paso_c = max(0.12, 0.55 - 0.45 * tl / (largo * 0.72))
                    cual = int(tl / paso_c) % 2; modo = "full"
        if modo == "full":
            pl = ops_pl[cual]
            k_loc = tv - (t_b or 0) if cual == 1 and t_b is not None else tv
            dx, dy, rot = mano(tt, 1.6)
            im = encuadre(cuadro_plano(pl, 0.3 + 0.6 * min(1, max(0, k_loc) / 3)), 1.1 + 0.08 * min(1, max(0, k_loc) / 3), dx, dy, rot)
            corte = (tl < 0.05) or (t_b is not None and abs(tv - t_b) < 0.05)
            im = grado(im, tt, aberr=6 if corte else 0, flash=0.25 if corte else 0.0,
                       interior=0.5 if pl == "puerta_entrada" else True)
            lz = im.convert("RGBA")
            g = Image.linear_gradient("L").resize((W, 760)).point(lambda v: int(v * 0.6))
            c = Image.new("RGBA", (W, 760), (0, 0, 0, 255)); c.putalpha(g); lz.alpha_composite(c, (0, H - 760))
            d = ImageDraw.Draw(lz)
            o = G["final"]["opciones"][cual]
            f = fz(F_TIT, 110, 800)
            col = ROJO if cual == 0 else (70, 130, 235)
            tw = d.textlength(o, font=f)
            d.rounded_rectangle((CX - tw / 2 - 40, 330, CX + tw / 2 + 40, 470), radius=20, fill=(0, 0, 0, 170), outline=col, width=6)
            texto_c(d, CX, 340, o, f, (245, 240, 235))
            subtitulo(lz, p, tt)
            return lz.convert("RGB")
        lz = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        opciones(lz, tt - ini)
        if not p.get("final"):
            subtitulo(lz, p, tt)
        else:
            lz = Image.fromarray(np.asarray(grado(lz.convert("RGB"), tt, aberr=10 * max(0, 1 - tl / 0.3), flash=0.4 * max(0, 1 - tl / 0.12)))).convert("RGBA")
        return lz.convert("RGB")
    fuerza = 2.2 if p["plano"] in ("figura_cerca", "mirilla_cerca") else 3.5 if p.get("es_susto") else 1.0
    dx, dy, rot = mano(tt, fuerza)
    z = 1.06 + 0.05 * u
    aberr = glitch = flash = 0.0
    if p.get("es_susto"):
        z = 1.12 + 0.25 * min(1, tl / SUSTO)
        aberr = 14 * (1 - tl / SUSTO) + 4
        flash = 0.5 if tl < 0.07 else 0.0
        glitch = 1.0 if tl < 0.25 else 0.0
    if p.get("gancho"):
        z = 1.25 - 0.1 * (tl / GANCHO); aberr = 6
    if p.get("mensaje") and tl < 0.35:
        glitch = 1.0 - tl / 0.35; aberr = 8
    if p.get("susurro"):
        aberr = 3 + 2 * math.sin(tt * 9)
    if tl < 0.06 and n > 0 and not p.get("es_susto"):
        flash = 0.0
    base = cuadro_plano(p["plano"], u)
    im = encuadre(base, z, dx, dy, rot)
    interior = 0.5 if p["plano"] == "puerta_entrada" else (not p["plano"].startswith(("mirilla", "susto")))
    im = grado(im, tt, aberr, glitch, flash, interior=interior)
    lz = im.convert("RGBA")
    g = Image.linear_gradient("L").resize((W, 760)).point(lambda v: int(v * 0.6))
    c = Image.new("RGBA", (W, 760), (0, 0, 0, 255)); c.putalpha(g); lz.alpha_composite(c, (0, H - 760))
    if p.get("gancho"):
        titulo(lz, tl)
        return lz.convert("RGB")
    if p.get("es_susto"):
        return lz.convert("RGB")
    if p.get("mensaje"):
        notificacion(lz, p["mensaje"], tl)
    if p.get("whatsapp") == "aviso":
        whatsapp_aviso(lz, tl)
    elif p.get("whatsapp") == "audio":
        whatsapp_audio(lz, tt - p["voz0"], dur_voz(p["i"], p["texto"]))
    subtitulo(lz, p, tt)
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio (todo por código)
N = int(TOTAL * SR) + SR
voz, mus, sfx = (np.zeros(N, np.float32) for _ in range(3))
ar = np.random.default_rng(9)
te = np.arange(N) / SR
def mez(dst, s, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s))
    if i1 > i0:
        dst[i0:i1] += s[:i1 - i0] * vol
def pb(x, k):
    k = max(1, int(k)); c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def saw(f, n, fase=0.0):
    tt = np.arange(n) / SR
    return (2 * ((tt * f + fase) % 1.0) - 1).astype(np.float32)
def env_adsr(n, a, r):
    e = np.ones(n, np.float32); ia, ir = int(a * SR), int(r * SR)
    if ia: e[:ia] = np.linspace(0, 1, ia)
    if ir: e[-ir:] *= np.linspace(1, 0, ir)
    return e
def reverb(x, seg=2.6, mezcla=0.45):
    n = int(seg * SR); tt = np.arange(n) / SR
    ir = ar.normal(0, 1, n).astype(np.float32) * np.exp(-tt * 3.2)
    ir = pb(ir, 6); ir /= np.sqrt((ir ** 2).sum())
    L = len(x) + n
    y = np.fft.irfft(np.fft.rfft(x, L) * np.fft.rfft(ir, L), L)[:len(x)].astype(np.float32)
    return x * (1 - mezcla) + y * mezcla * 1.6

t_sust = [p["t0"] for p in plan if p.get("es_susto")]
t_fig = next((p["t0"] for p in plan if p.get("plano") in ("figura", "mirilla")), TOTAL * 0.5)
t_cerca = next((p["t0"] for p in plan if p.get("plano") in ("figura_cerca", "mirilla_cerca")), TOTAL * 0.6)
t_op = next((p["t0"] for p in plan if p.get("plano") == "opciones"), TOTAL - 4)

# 1) zumbido grave: dos sierras desafinadas filtradas, respira lento
dr = (saw(55, N) + saw(56.3, N, 0.3) + 0.5 * saw(27.5, N)) / 2.5
dr = pb(pb(dr, 90), 90) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * te)).astype(np.float32)
mus += dr * 0.9
# 2) cluster disonante (cuerdas): La, Si bemol, Mi bemol (tritono), crece hacia el susto
cl = np.zeros(N, np.float32)
for f in (220, 233.1, 311.1, 329.6):
    cl += pb(saw(f, N, ar.random()), 18) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * te)).astype(np.float32)
crece = np.clip((te - t_fig) / max(1, (t_sust[0] if t_sust else TOTAL) - t_fig), 0, 1).astype(np.float32) ** 1.5
mus += cl * (0.04 + 0.22 * crece) * 0.5
# 3) cajita de música en La menor, desafinada (da más miedo), con mucha reverb
mel = [880, 1046.5, 1318.5, 1174.7, 1046.5, 987.8, 880, 0, 659.3, 880, 987.8, 1046.5, 987.8, 0, 0, 0]
caja = np.zeros(N, np.float32)
paso = 0.42
for k in range(int(min(t_cerca, TOTAL) / paso)):
    f = mel[k % len(mel)]
    if not f:
        continue
    f *= 1 + 0.012 * math.sin(k * 1.7)                       # desafinada
    n = int(1.2 * SR); tt = np.arange(n) / SR
    nota = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2.01 * f * tt) + 0.15 * np.sin(2 * np.pi * 3.98 * f * tt)) * np.exp(-tt * 5)
    mez(caja, nota.astype(np.float32), 0.15 + k * paso * (1 + 0.03 * math.sin(k)), 0.18)
mus += reverb(caja, 3.0, 0.6)
# 4) latido que se acelera desde que aparece la cosa
def latido():
    n = int(0.45 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 52 * tt) * np.exp(-tt * 16)
    s[int(0.17 * SR):] += np.sin(2 * np.pi * 47 * tt[:n - int(0.17 * SR)]) * np.exp(-tt[:n - int(0.17 * SR)] * 16) * 0.7
    return s.astype(np.float32)
tb = t_fig
while tb < (t_sust[0] if t_sust else t_op):
    mez(sfx, latido(), tb, 0.75)
    prog = min(1, (tb - t_fig) / max(1, (t_sust[0] if t_sust else t_op) - t_fig))
    tb += 0.95 - 0.5 * prog
# 5) riser antes del susto, silencio de golpe, chillido + golpe grave
def riser(d):
    n = int(d * SR); tt = np.arange(n) / SR
    s = ar.normal(0, 1, n).astype(np.float32)
    s = s - pb(s, 12)                                         # agudo
    tono = np.sin(2 * np.pi * np.cumsum(300 + 900 * (tt / d) ** 2) / SR)
    return ((s * 0.6 + tono * 0.4) * (tt / d) ** 2.5).astype(np.float32)
def chillido(d=0.7):
    n = int(d * SR); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + 3 * np.sin(2 * np.pi * (f * 1.41) * tt)) for f in (1210, 1290, 1720, 2350))
    return (s / 4 * np.exp(-tt * 3) * (1 - np.exp(-tt * 80))).astype(np.float32)
def golpe(f=38, d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * (f + 90 * np.exp(-tt * 14)) * tt) * np.exp(-tt * 2.6) + ar.normal(0, 1, n) * np.exp(-tt * 22) * 0.5
    return (s / np.abs(s).max()).astype(np.float32)
for ts in t_sust:
    mez(sfx, riser(2.2), ts - 2.2, 0.55)
    i0, i1 = int((ts - 0.28) * SR), int(ts * SR)               # silencio justo antes
    mus[i0:i1] *= np.linspace(1, 0.05, i1 - i0).astype(np.float32)
    mus[i1:int((ts + SUSTO) * SR)] *= 0.25
    mez(sfx, chillido(), ts, 0.7); mez(sfx, golpe(), ts, 1.0)
# 6b) ronquidos (de la pieza) que se cortan de golpe, golpes en la puerta, ding de WhatsApp
def ronquido(d):
    n = int(d * SR); tt = np.arange(n) / SR
    ciclo = np.clip(np.sin(2 * np.pi * tt / 3.2), 0, 1) ** 2
    s = pb(ar.normal(0, 1, n).astype(np.float32), 40) * (1 + 0.6 * np.sin(2 * np.pi * 38 * tt))
    return (s * ciclo).astype(np.float32)
def toc():
    n = int(0.25 * SR); tt = np.arange(n) / SR
    s = np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 30) + pb(ar.normal(0, 1, n).astype(np.float32), 4) * np.exp(-tt * 60) * 0.6
    return s.astype(np.float32)
t_ron0 = next((p["t0"] for p in plan if p.get("sfx") == "ronquido"), None)
t_ron1 = next((p["t0"] for p in plan if p.get("sfx") == "corte_ronquido"), None)
if t_ron0 is not None and t_ron1 is not None:
    mez(sfx, ronquido(t_ron1 - t_ron0) / 6, t_ron0, 0.5)
for p in plan:
    if p.get("sfx") == "toc":
        for j in range(3):
            mez(sfx, toc(), p["t0"] + 0.15 + j * 0.38, 0.9)
    if p.get("whatsapp") == "aviso":
        for j, f in enumerate((1320, 1760)):
            n = int(0.18 * SR); tt = np.arange(n) / SR
            mez(sfx, (np.sin(2 * np.pi * f * tt) * np.exp(-tt * 18)).astype(np.float32), p["t0"] + 0.1 + j * 0.12, 0.35)
    if p.get("es_susto"):
        for j in range(3):
            mez(sfx, toc(), p["t0"] + j * 0.09, 1.6)                # ¡PUM PUM PUM! contra la puerta
# 6) vibración del celular, crujido de la puerta, golpe del título, golpe al mostrar la figura
def vibra():
    n = int(0.9 * SR); tt = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 165 * tt)) * 0.5 * ((tt % 0.45) < 0.32)
    return pb(s.astype(np.float32), 10)
def crujido(d=2.4):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 230 + 160 * np.sin(2 * np.pi * 0.35 * tt) + 40 * ar.normal(0, 1, n).cumsum() / np.sqrt(n)
    pulsos = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.6).astype(np.float32)
    s = pb(pulsos * ar.normal(0.5, 0.5, n).astype(np.float32), 6)
    return (s * env_adsr(n, 0.2, 0.4)).astype(np.float32)
for p in plan:
    if p.get("gancho"):
        mez(sfx, golpe(45, 1.2), p["t0"] + 0.05, 0.7); mez(sfx, chillido(0.5), p["t0"] + 0.05, 0.25)
    if p.get("plano") == "celu" and p["i"] == 0:
        mez(sfx, vibra(), p["t0"] + 0.15, 0.35)
    if p.get("mensaje"):
        mez(sfx, vibra(), p["t0"], 0.35)
    if p.get("plano") == "puerta2":
        mez(sfx, crujido(), p["t0"] + 0.2, 0.32)
    if p.get("plano") in ("figura", "mirilla") and p["t0"] == t_fig:
        mez(sfx, golpe(32, 2.0), p["t0"], 0.65)
    if p.get("final"):
        mez(sfx, golpe(50, 1.0), p["t0"], 0.5)
    if p.get("plano") == "opciones" and not p.get("final"):
        ws = tiempos.get(str(p["i"]), {}).get("palabras", [])
        t_b = next((a for a, b, w in ws if w.upper().startswith("B")), None)
        if t_b is not None:
            mez(sfx, golpe(60, 0.6), p["t0"], 0.35); mez(sfx, golpe(60, 0.6), p["voz0"] + t_b, 0.35)
        else:
            tc, largo = 0.0, (p["t1"] - p["t0"]) * 0.72
            while tc < largo:
                mez(sfx, toc(), p["t0"] + tc, 0.5); tc += max(0.12, 0.55 - 0.45 * tc / largo)
    if VOC and p["i"] >= 0 and os.path.exists(f"{VOC}/{p['i']:02d}.wav"):
        with wave.open(f"{VOC}/{p['i']:02d}.wav") as w:
            v = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if p.get("whatsapp") == "audio":                         # nota de voz: parlante de celular
            v = v - pb(v, 0.0025 * SR); v = pb(v, 6) * 2.2
            mez(sfx, np.sin(2 * np.pi * 2000 * np.arange(int(0.03 * SR)) / SR).astype(np.float32) * 0.3, p["voz0"] - 0.06)
        if p.get("susurro"):                                         # desde la pieza: apagado y más bajo
            v = pb(v, 14) * 0.8
        mez(voz, v, p["voz0"], 10 ** (3 / 20))
# (sin reverb en la voz: a Valentín no le gustó)
env = pb(np.abs(voz), 0.08 * SR)
if (env > 1e-4).any():
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6)
duck = pb(pb(1 - 0.5 * np.clip(env * 1.5, 0, 1), 0.12 * SR), 0.12 * SR)
pista = voz + mus * 0.28 * duck + sfx * 0.6
techo = 10 ** (-1 / 20)
pista = pista / (np.percentile(np.abs(pista), 99.8) + 1e-6) * techo * 0.92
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
                       "-crf", "21" if RAPIDO else "18", "-tune", "grain", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-shortest", "-movflags", "+faststart", SALIDA], stdin=subprocess.PIPE)
for n in range(int(TOTAL * FPS)):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait(); os.remove(wav)
hoja = [cuadro(int((p["t0"] + (p["t1"] - p["t0"]) * 0.55) * FPS)).resize((180, 320)) for p in plan]
H2 = Image.new("RGB", (180 * len(hoja), 320))
for i, im in enumerate(hoja):
    H2.paste(im, (i * 180, 0))
H2.save(SALIDA.replace(".mp4", "_hoja.jpg"))
print("LISTO", SALIDA, f"{TOTAL:.1f}s")
