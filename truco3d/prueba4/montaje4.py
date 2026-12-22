"""Prueba 2 contra 2 estilo Santi (17/12): plan de tomas, render y montaje en 1920x1080.

  python3 montaje4.py trabajos <voces> <trabajos.json> <carpeta_renders>   # qué renderizar con escena4.py
  python3 montaje4.py video <voces> <salida.mp4> <carpeta_renders>          # arma el video

Lo copiado del desarme de Santi (truco/santi/Desarme video Santi - truco de a 4.pdf):
- Presentación con primer plano y apodo de cada uno; corte en cada línea (planos de ~2 a 6 s).
- Dos equipos a los costados con sus 3 cartas (la del equipo que no juega, apagada), la baza en curso arriba a la
  izquierda, el anotador de palitos arriba a la derecha, "APODO · HABLA / PIENSA" abajo al centro con texto a máquina.
- Planos: primer plano contrapicado, primera persona con las cartas propias, general y cenital para ver la mesa.
- Cierre corto: el que pierde reconoce y pide revancha.
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from guion import EV, MANOS, EQUIPO

MODO, VOCES, SALIDA, R = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
CARTAS = os.path.join(K, "cartas")
W, H, FPS, SR = 1920, 1080, 24, 48000
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
F_MAQ = "/usr/share/fonts/truetype/google-fonts/ofl/courierprime/CourierPrime-Bold.ttf"
COL = {"claude": (232, 112, 58), "gpt": (40, 190, 140), "gemini": (90, 140, 245), "grok": (175, 175, 185),
       "narrador": (255, 255, 255)}
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO", "gemini": "LA MEMORIOSA", "grok": "EL PICANTE",
         "narrador": "EL RELATOR"}
NOMBRE = {"claude": "CLAUDE", "gpt": "CHATGPT", "gemini": "GEMINI", "grok": "GROK"}
SOCIO = {"claude": "gemini", "gemini": "claude", "gpt": "grok", "grok": "gpt"}
ORDEN_TIRO = [e["tira"] for e in EV if "tira" in e]
QUIEN_TIRO = {e["tira"]: e["quien"] for e in EV if "tira" in e}
N_VUELO, N_VUELO_LENTA = 6, 12

# gestos por línea (índice en EV): lo que hace la cara del que habla
POSE = {7: {"sonrisa": 1}, 10: {"ceja": 1}, 13: {"ceja": -1}, 14: {"sonrisa": 1}, 16: {"sonrisa": 1},
        17: {"sonrisa": 1}, 19: {"ceja": 1}, 22: {"ceja": 1}, 23: {"mirada": 1}, 25: {"ceja": 1},
        26: {"sonrisa": 1}, 29: {"salto": 1}, 30: {"sonrisa": 1}, 31: {"sorpresa": 1}, 32: {"sonrisa": 1},
        33: {"sudor": 1}}
# planos de las líneas comunes: "cu" (primer plano contrapicado) o "pov" (con los ojos del compañero)
PLANO = {11: "pov", 12: "pov", 23: "pov", 32: "pov", 31: "cu"}

tiempos = {}
if VOCES and os.path.exists(f"{VOCES}/tiempos.json"):
    tiempos = json.load(open(f"{VOCES}/tiempos.json"))

def dur(i, texto):
    if str(i) in tiempos:
        return tiempos[str(i)]["dur"]
    return 0.35 + 0.3 * len(texto.split()) + 0.15 * texto.count(",")

def pk(p):
    return "_".join(f"{k}{v}" for k, v in sorted(p.items())) or "n"

# ------------------------------------------------------------------ plan
IMGS = {}
def usar(clave, **kw):
    d = dict(clave=clave, repartido=True)
    d.update(kw)
    IMGS[clave] = d
    return clave

def foto(cam, est, pose=None, boca=None, **kw):
    pose = pose or {}
    boca = boca or {}
    clave = f"{cam}_J{est}_" + "_".join(f"{q}-{pk(p)}" for q, p in sorted(pose.items())) + \
            "_B" + "".join(q[:2] for q, b in sorted(boca.items()) if b)
    if not kw.get("repartido", True):
        clave += "_pre"
    return usar(clave, cam=cam, jugadas=ORDEN_TIRO[:est], pose=pose, boca=boca, **kw)

SEGS = []
t, est = 0.0, 0
pts = {"A": 0, "B": 0}
repartido = False
for i, e in enumerate(EV):
    if e.get("tipo") == "reparto":
        cl = [usar(f"reparto_{f}", cam="CENITAL", jugadas=[], repartido=False, reparto_t=f / 13, muestras=8)
              for f in range(14)]
        SEGS.append(dict(tipo="reparto", t0=t, t1=t + 1.7, vuelo=cl, est=0, pts=dict(pts)))
        t += 1.7
        repartido = True
        continue
    if e.get("tipo") == "cierre":
        gan = {"claude": {"salto": 1, "sonrisa": 1}, "gemini": {"salto": 1, "sonrisa": 1},
               "gpt": {"sudor": 1, "mirada": 1}, "grok": {"sudor": 1, "mirada": 1}}
        gan0 = {"claude": {"sonrisa": 1}, "gemini": {"sonrisa": 1}, "gpt": {"sudor": 1, "mirada": 1},
                "grok": {"sudor": 1, "mirada": 1}}
        a = foto("WIDE", est, gan, {"claude": 1, "gemini": 1})
        b = foto("WIDE", est, gan0)
        SEGS.append(dict(tipo="cierre", t0=t, t1=t + 2.8, cuadros=[(t, a, b)], est=est, pts=dict(pts)))
        t += 2.8
        continue
    q, texto = e["quien"], e["texto"]
    d = dur(i, texto)
    if q == "narrador":
        pl = e["plano"]
        if pl.startswith("cu_"):
            k = foto("CU_" + pl[3:], 0, {pl[3:]: {"sonrisa": 1}}, repartido=False)
        else:
            k = foto("CENITAL" if pl == "cenital" else "WIDE", 0, repartido=False)
        rot = e.get("rotulo")
        SEGS.append(dict(tipo="narra", quien=q, texto=texto, i=i, t0=t, voz0=t + 0.2, t1=t + d + 0.5,
                         cuadros=[(t, k, k)], plano=pl, rotulo=rot, est=0, pts=dict(pts)))
        t += d + 0.5
        continue
    pose = POSE.get(i, {})
    if e.get("piensa"):
        k = foto("POV_" + q, est, {SOCIO[q]: {}})
        SEGS.append(dict(tipo="piensa", quien=q, texto=texto, i=i, t0=t, voz0=t + 0.3, t1=t + d + 0.75,
                         cuadros=[(t, k, k)], est=est, pts=dict(pts)))
        t += d + 0.75
        continue
    seg = dict(tipo="linea", quien=q, texto=texto, i=i, t0=t, voz0=t + 0.08, canto=e.get("canto"), est=est,
               pts=dict(pts))
    if e.get("tira"):
        c = e["tira"]
        lenta = e.get("lenta", False)
        b0 = foto("CU_" + q, est, {q: pose})
        b1 = foto("CU_" + q, est, {q: pose}, {q: 1})
        t_tiro = t + max(0.7, d * (0.3 if lenta else 0.45))
        vuelo_d = 1.3 if lenta else 0.5
        nfr = N_VUELO_LENTA if lenta else N_VUELO
        cl = [usar(f"vuelo_{c}_{f}", cam="CENITAL", jugadas=ORDEN_TIRO[:est], vuelo={"carta": c, "t": f / (nfr - 1)},
                   muestras=10) for f in range(nfr)]
        est += 1
        cen = foto("CENITAL", est)
        largo = max(d + 0.3, (t_tiro - t) + vuelo_d + (1.3 if lenta else 0.7))
        seg.update(cuadros=[(t, b0, b1), (t_tiro + vuelo_d, cen, cen)], tira=c, t_tiro=t_tiro, dur_vuelo=vuelo_d,
                   vuelo=cl, lenta=lenta)
    else:
        if PLANO.get(i) == "pov":
            cam = "POV_" + SOCIO[q]
        else:
            cam = "CU_" + q
        b0 = foto(cam, est, {q: pose})
        b1 = foto(cam, est, {q: pose}, {q: 1})
        largo = d + 0.3
        if e.get("canto"):
            largo = max(largo, 1.6)
        seg["cuadros"] = [(t, b0, b1)]
    seg["t1"] = t + largo
    SEGS.append(seg)
    t += largo
    if e.get("puntos"):
        for k_, v in e["puntos"].items():
            pts[k_] += v
        seg["pts_nuevos"] = dict(pts)
TOTAL = t + 0.2

if MODO == "trabajos":
    os.makedirs(R, exist_ok=True)
    out = []
    for k, d in IMGS.items():
        d = dict(d)
        d["out"] = f"{R}/{d.pop('clave')}.png"
        out.append(d)
    # primero las fotos fijas (las que más se ven), después los vuelos y el reparto
    out.sort(key=lambda x: ("vuelo" in x) or ("reparto_t" in x))
    json.dump(out, open(SALIDA, "w"))
    print(len(out), "imágenes,", f"{TOTAL:.1f} s")
    sys.exit()

# ------------------------------------------------------------------ utilidades de dibujo
_fc = {}
def fuente(s, peso=800, maq=False):
    k = (s, peso, maq)
    if k not in _fc:
        f = ImageFont.truetype(F_MAQ if maq else F_MONT, s)
        if not maq:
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

def leer_voz(i):
    ruta = f"{VOCES}/{int(i):02d}.wav" if VOCES else None
    if not ruta or not os.path.exists(ruta):
        return None
    with wave.open(ruta) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(axis=1)
        sr = w.getframerate()
    if sr != SR:
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    return a

ENV = {}
for s in SEGS:
    if s["tipo"] in ("linea", "narra", "piensa"):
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
    return rel < dur(s["i"], s["texto"]) and (int(rel * FPS) // 3) % 3 != 2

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
        else:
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

def apagar(c, f=0.4, alfa=1.0):
    a = np.array(c).copy()
    a[..., :3] = (a[..., :3] * f).astype(np.uint8)
    a[..., 3] = (a[..., 3] * alfa).astype(np.uint8)
    return Image.fromarray(a)

def sombra(lz, box, r=12, a=110, blur=10):
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = blur * 3
    s = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), radius=r, fill=(0, 0, 0, a))
    lz.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (x0 - pad, y0 - pad))

def parlante(d, x, y, col, t):
    d.polygon([(x, y + 9), (x + 9, y + 9), (x + 20, y), (x + 20, y + 30), (x + 9, y + 21), (x, y + 21)], fill=col)
    for k in range(2):
        a = 0.5 + 0.5 * math.sin(t * 14 - k * 1.3)
        r = 10 + 8 * k
        d.arc((x + 18 - r, y + 15 - r, x + 18 + r, y + 15 + r), -50, 50, fill=col + (int(120 + 135 * a),), width=4)

def texto_c(d, cx, y, txt, f, fill, sw=0):
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))

# ------------------------------------------------------------------ HUD 2 contra 2
CWP = 92
def panel(lz, k, x, y, alinear, jugadas, hab, t, activo):
    d = ImageDraw.Draw(lz)
    f = fuente(26, 800)
    txt = APODO[k]
    tw = d.textlength(txt, font=f)
    w = tw + 66 + (38 if hab else 0)
    x0 = x if alinear == "izq" else x - w
    al = 1.0 if activo else 0.55
    sombra(lz, (x0, y, x0 + w, y + 44), r=22, a=int(90 * al), blur=8)
    d.rounded_rectangle((x0, y, x0 + w, y + 44), radius=22, fill=(18, 18, 22, int(215 * al)))
    d.ellipse((x0 + 11, y + 11, x0 + 33, y + 33), fill=COL[k] + (int(255 * al),))
    d.text((x0 + 45, y + 8), txt, font=f, fill=(245, 245, 245, int(255 * al)))
    if hab:
        parlante(d, int(x0 + 52 + tw + 4), y + 7, (255, 255, 255), t)
    gap = 10
    cx0 = x if alinear == "izq" else x - (3 * CWP + 2 * gap)
    for i, n in enumerate(MANOS[k]):
        c = carta(n, CWP)
        if n in jugadas:
            c = apagar(c, 0.35, 0.8)
        elif not activo:
            c = apagar(c, 0.6, 0.75)
        lz.alpha_composite(c, (int(cx0 + i * (CWP + gap)), int(y + 54)))

def baza_box(lz, jugadas):
    """Arriba a la izquierda: las cartas de la baza en curso, con el color de quien la tiró."""
    if not jugadas:
        return
    nb = (len(jugadas) - 1) // 4
    cs = jugadas[nb * 4:nb * 4 + 4]
    d = ImageDraw.Draw(lz)
    cw, gap = 66, 10
    x0, y0 = 34, 34
    w, h = 4 * cw + 3 * gap + 28, 172
    sombra(lz, (x0, y0, x0 + w, y0 + h), r=12, a=110, blur=8)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=12, fill=(18, 18, 22, 215))
    lbl = f"{nb + 1}ª BAZA"
    gana = None
    if len(cs) == 4:
        sys.path.insert(0, "/home/claude/prueba4")
        from reglas import RANGO
        gana = QUIEN_TIRO[max(cs, key=lambda c: RANGO[c])]
        lbl += f" · GANA {NOMBRE[gana]}"
    d.text((x0 + 14, y0 + 8), lbl, font=fuente(20, 800), fill=COL[gana] if gana else (235, 235, 235))
    for j, c in enumerate(cs):
        q = QUIEN_TIRO[c]
        im = carta(c, cw)
        if gana and q != gana:
            im = apagar(im, 0.45)
        xx = x0 + 14 + j * (cw + gap)
        lz.alpha_composite(im, (xx, y0 + 40))
        d.rounded_rectangle((xx, y0 + 40 + im.height + 6, xx + cw, y0 + 40 + im.height + 12), radius=3, fill=COL[q])

_anot = {}
def anotador(p):
    k = (p["A"], p["B"])
    if k in _anot:
        return _anot[k]
    w, h = 250, 330
    rng = np.random.default_rng(7)
    base = np.full((h, w, 3), (246, 241, 228), np.float32) + rng.normal(0, 4, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=10, fill=255)
    im.putalpha(m)
    d = ImageDraw.Draw(im)
    tinta = (30, 34, 48)
    for i, (eq, a, b) in enumerate((("A", "claude", "gemini"), ("B", "gpt", "grok"))):
        cx = 63 + i * 124
        for j, q in enumerate((a, b)):
            nom = NOMBRE[q] if q != "gpt" else "GPT"
            tw = d.textlength(nom, font=fuente(19, 800))
            d.text((cx - tw / 2, 10 + j * 22), nom, font=fuente(19, 800), fill=COL[q] if q != "grok" else (90, 90, 100))
    d.line((125, 62, 125, h - 34), fill=tinta, width=3)
    d.line((16, 62, w - 16, 62), fill=tinta, width=3)
    d.line((22, 196, w - 22, 196), fill=tinta, width=2)        # a 30: malas arriba, buenas abajo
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
    for i, eq in enumerate("AB"):
        cx = 63 + i * 124
        for g in range(6):
            n = min(5, max(0, p[eq] - 5 * g))
            if n:
                palitos(cx, (88, 130, 172, 222, 264, 306)[g] if g < 6 else 0, n)
    d.text((18, h - 28), "a 30", font=fuente(18, 700), fill=(110, 110, 120))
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

def palabras_vistas(s, t, n):
    """Cuántas palabras ya se escribieron (a máquina, al ritmo de la voz)."""
    rel = t - s["voz0"]
    if rel < 0:
        return 0
    ws = tiempos.get(str(s["i"]), {}).get("palabras")
    if ws and len(ws) == n:
        return sum(1 for w in ws if w[0] <= rel + 0.05)
    return min(n, int(rel / max(0.2, dur(s["i"], s["texto"]) / n)) + 1)

def maquina(lz, s, t, cx, etiqueta=True, globo=False):
    """Abajo al centro: 'APODO · HABLA' y el texto que se va escribiendo."""
    q = s["quien"]
    pal = s["texto"].split()
    d = ImageDraw.Draw(lz)
    f = fuente(46, 700, maq=True)
    ancho = 860 if globo else 1000
    lns = lineas_texto(d, pal, f, ancho)
    vis = palabras_vistas(s, t, len(pal))
    # las dos últimas líneas que tienen algo escrito
    idx, k0 = [], 0
    for ln in lns:
        idx.append((k0, ln)); k0 += len(ln)
    act = max(0, vis - 1)
    li = next((j for j, (k0, ln) in enumerate(idx) if k0 <= act < k0 + len(ln)), len(idx) - 1)
    ini = max(0, li - 1)
    mostrar = idx[ini:ini + 2]
    alto = 64 * len(mostrar)
    y1 = 1040
    y0 = y1 - alto - 30
    a = ease((t - s["t0"]) / 0.15)
    if globo:
        x0, x1 = cx - ancho / 2 - 40, cx + ancho / 2 + 40
        sombra(lz, (x0, y0 - 10, x1, y1), r=34, a=int(90 * a), blur=12)
        d.rounded_rectangle((x0, y0 - 10, x1, y1), radius=34, fill=(250, 250, 246, int(238 * a)), outline=COL[q] + (255,),
                            width=4)
        for k_, r_ in ((0, 16), (1, 10)):
            bx = cx + (ancho / 2 - 60) * (1 if cx < W / 2 else -1) * 0 + 0
            d.ellipse((cx - r_ + 300, y0 - 40 - k_ * 34 - r_, cx + r_ + 300, y0 - 40 - k_ * 34 + r_),
                      fill=(250, 250, 246, int(238 * a)), outline=COL[q] + (255,), width=3)
    if etiqueta:
        lab = f"{APODO[q]} · {'PIENSA' if globo else 'HABLA'}" if q != "narrador" else ""
        if lab:
            fl = fuente(26, 900)
            tw = d.textlength(lab, font=fl)
            yl = y0 - (62 if globo else 44)
            d.rounded_rectangle((cx - tw / 2 - 18, yl, cx + tw / 2 + 18, yl + 40), radius=20, fill=(18, 18, 22, int(225 * a)))
            d.text((cx - tw / 2, yl + 5), lab, font=fl, fill=COL[q] + (int(255 * a),))
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        frase_tot = " ".join(ln)
        frase = " ".join(ln[:n])
        x = cx - d.textlength(frase_tot, font=f) / 2
        y = y0 + 8 + j * 64
        if globo:
            d.text((x, y), frase, font=f, fill=(25, 25, 30, int(255 * a)))
        else:
            d.text((x, y), frase, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=4, stroke_fill=(0, 0, 0))

def cartel_canto(lz, s, t):
    rel = t - s["t0"]
    if rel < 0:
        return
    sc = 0.6 + 0.4 * salir(rel / 0.22)
    txt = f"¡{s['canto']}!"
    f = fuente(130, 900)
    capa = Image.new("RGBA", (1200, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    tw = d.textlength(txt, font=f)
    col = COL[s["quien"]]
    d.text((600 - tw / 2, 40), txt, font=f, fill=(255, 255, 255), stroke_width=7,
           stroke_fill=tuple(int(c * 0.25) for c in col))
    d.rounded_rectangle((600 - tw / 2, 212, 600 - tw / 2 + tw * min(1, rel / 0.3), 224), radius=6, fill=col)
    capa = capa.resize((int(1200 * sc), int(300 * sc)), Image.LANCZOS)
    lz.alpha_composite(capa, (int(W / 2 - capa.width / 2), int(880 - capa.height / 2)))
    d2 = ImageDraw.Draw(lz)
    lab = f"{APODO[s['quien']]} CANTA"
    fl = fuente(26, 900)
    tw = d2.textlength(lab, font=fl)
    d2.rounded_rectangle((W / 2 - tw / 2 - 18, 742, W / 2 + tw / 2 + 18, 782), radius=20, fill=(18, 18, 22, 225))
    d2.text((W / 2 - tw / 2, 747), lab, font=fl, fill=col)

def rotulo(lz, s, t):
    q, l2, l1 = s["rotulo"]
    rel = t - s["t0"]
    a = ease((rel - 0.35) / 0.4) * (1 - ease((rel - (s["t1"] - s["t0"]) + 0.35) / 0.3))
    if a <= 0:
        return
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x, y = 110 - 70 * (1 - a), 640
    col = COL[q]
    d.rectangle((x, y, x + 12, y + 160), fill=col)
    d.text((x + 36, y - 8), l2, font=fuente(96, 900), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((x + 40, y + 108), l1, font=fuente(44, 800), fill=col, stroke_width=3, stroke_fill=(0, 0, 0))
    al = np.array(capa); al[..., 3] = (al[..., 3] * a).astype(np.uint8)
    lz.alpha_composite(Image.fromarray(al))

def subt_relator(lz, s, t):
    pal = s["texto"].split()
    d = ImageDraw.Draw(lz)
    f = fuente(44, 800)
    lns = lineas_texto(d, pal, f, 1100)
    vis = palabras_vistas(s, t, len(pal))
    act = max(0, vis - 1)
    idx, k0 = [], 0
    for ln in lns:
        idx.append((k0, ln)); k0 += len(ln)
    li = next((j for j, (k0, ln) in enumerate(idx) if k0 <= act < k0 + len(ln)), len(idx) - 1)
    ini = min(max(0, li - li % 2), max(0, len(idx) - 2))
    vis_l = idx[ini:ini + 2]
    y0 = 1040 - len(vis_l) * 58
    for j, (k0, ln) in enumerate(vis_l):
        frase = " ".join(ln)
        texto_c(d, W / 2, y0 + j * 58, frase, f, (255, 255, 255), 4)

# ------------------------------------------------------------------ cuadro
T_REP = next(s["t1"] for s in SEGS if s["tipo"] == "reparto")

def seg_en(t):
    for s in SEGS:
        if s["t0"] <= t < s["t1"]:
            return s
    return SEGS[-1]

def jugadas_en(s, t):
    n = s.get("est", 0)
    if s.get("tira") and t >= s["t_tiro"] + s["dur_vuelo"]:
        n += 1
    return ORDEN_TIRO[:n]

def habla(t):
    for s in SEGS:
        if s["tipo"] == "linea" and s["voz0"] <= t <= s["t1"] - 0.15:
            return s["quien"]
    return None

def cuadro(nf):
    t = nf / FPS
    s = seg_en(t)
    tl = t - s["t0"]
    dur_s = s["t1"] - s["t0"]
    tipo = s["tipo"]
    z, cy, dx, dy, flash = 1.0 + 0.04 * tl / max(1.0, dur_s), 0.5, 0.0, 0.0, 0
    if tipo == "reparto":
        base = img(s["vuelo"][min(13, int(tl / dur_s * 14))])
    elif s.get("tira") and s["t_tiro"] <= t < s["t_tiro"] + s["dur_vuelo"]:
        u = (t - s["t_tiro"]) / s["dur_vuelo"]
        base = img(s["vuelo"][min(len(s["vuelo"]) - 1, int(u * len(s["vuelo"])))])
        z = 1.0
    else:
        desde = [c for c in s["cuadros"] if c[0] <= t + 1e-6] or s["cuadros"][:1]
        t_c, k0, k1 = desde[-1]
        base = img(k1 if boca_abierta(s, t) else k0)
        if tipo == "cierre":
            base = img(k0 if int(tl * 4) % 2 == 0 and tl < 2.0 else k1)
        if s.get("tira") and t_c > s["t0"]:
            z = 1.0 + 0.02 * (t - t_c)      # cenital después de que cae la carta
    if tipo == "linea" and s.get("canto"):
        z += 0.08 * max(0, 1 - tl / 0.25) + 0.03
        flash = 1 if tl < 2 / FPS else 0
        if tl < 0.3:
            dx = np.random.uniform(-10, 10) * (1 - tl / 0.3)
    if tipo == "narra" and s["plano"] in ("cenital", "wide"):
        z = 1.12 - 0.1 * tl / dur_s
    if tipo == "piensa" or (tipo == "linea" and "POV" in base_key(s, t)):
        z = max(z, 1.02)
        dx += 4.0 * math.sin(t * 0.83) + 2.0 * math.sin(t * 2.1 + 1.3)
        dy = 3.0 * math.sin(t * 0.67 + 0.7) + 1.5 * math.sin(t * 1.9)
    lz = zoom(base, z, 0.5, cy, dx, dy).convert("RGBA")
    if flash:
        lz.alpha_composite(Image.new("RGBA", lz.size, (255, 255, 255, 70)))
    d = ImageDraw.Draw(lz)
    if tipo in ("linea", "piensa", "reparto"):
        capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
        jug = jugadas_en(s, t)
        q_h = habla(t)
        eq = EQUIPO.get(s.get("quien"))
        if t >= T_REP:
            a_cart = min(1.0, (t - T_REP) / 0.3)
            for k, x, y, al in (("claude", 34, 380, "izq"), ("gemini", 34, 640, "izq"),
                                ("gpt", W - 34, 380, "der"), ("grok", W - 34, 640, "der")):
                panel(capa, k, x, y, al, jug, q_h == k, t, eq is None or EQUIPO[k] == eq)
            if a_cart < 1:
                ar = np.array(capa); ar[..., 3] = (ar[..., 3] * a_cart).astype(np.uint8); capa = Image.fromarray(ar)
        baza_box(capa, jug)
        p = s.get("pts_nuevos") if s.get("pts_nuevos") and t > s["t1"] - 0.9 else s["pts"]
        sombra(capa, (W - 34 - 250, 34, W - 34, 364), r=10, a=110, blur=12)
        capa.alpha_composite(anotador(p), (W - 34 - 250, 34))
        lz.alpha_composite(capa)
    if tipo == "linea":
        if s.get("canto"):
            cartel_canto(lz, s, t)
        else:
            bk = base_key(s, t)
            if bk.startswith("POV_"):           # las cartas del dueño de los ojos están abajo de un costado
                due = bk.split("_")[1]
                maquina(lz, s, t, 760 if due in ("claude", "gemini") else W - 760)
            else:
                maquina(lz, s, t, W / 2)
    elif tipo == "piensa":
        maquina(lz, s, t, 700 if s["quien"] in ("claude", "gemini") else W - 700, globo=True)
    elif tipo == "narra":
        if s.get("rotulo"):
            rotulo(lz, s, t)
        subt_relator(lz, s, t)
    elif tipo == "cierre":
        k = ease(tl / 0.3)
        texto_c(d, W / 2, 120, "GANAN CLAUDE Y GEMINI", fuente(110, 900), COL["claude"] + (int(255 * k),), 5)
        texto_c(d, W / 2, 270, "2 a 1 · el doce de oro en la última", fuente(60, 800), (255, 255, 255, int(255 * k)), 4)
        txt = "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"
        f = fuente(24, 600)
        tw = d.textlength(txt, font=f)
        d.rounded_rectangle((W / 2 - tw / 2 - 16, 1000, W / 2 + tw / 2 + 16, 1038), radius=18, fill=(0, 0, 0, 190))
        d.text((W / 2 - tw / 2, 1006), txt, font=f, fill=(225, 225, 230))
    if t < 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.4)))))
    if t > TOTAL - 0.35:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * min(1, (t - TOTAL + 0.35) / 0.35)))))
    return lz.convert("RGB")

def base_key(s, t):
    desde = [c for c in s.get("cuadros", []) if c[0] <= t + 1e-6] or s.get("cuadros", [])[:1]
    return desde[-1][1] if desde else ""

# ------------------------------------------------------------------ audio
N = int((TOTAL + 0.5) * SR)
rng = np.random.default_rng(4)
voz, musica, pista = (np.zeros(N, np.float32) for _ in range(3))
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)
def mezclar(dst, s_, t0, vol=1.0):
    i0 = max(0, int(t0 * SR)); i1 = min(N, i0 + len(s_))
    if i1 > i0:
        dst[i0:i1] += s_[:i1 - i0] * vol
def oscuro(x):
    y = pb(x, 3) * 0.75 + x * 0.25
    return (y / (np.abs(y).max() + 1e-6) * np.abs(x).max()).astype(np.float32)
for s in SEGS:
    if s["tipo"] in ("linea", "narra", "piensa"):
        v = leer_voz(s["i"])
        if v is not None:
            v = v * (0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-6))        # las 5 voces al mismo nivel
            v = np.tanh(v * 1.1) / np.tanh(1.1)
            mezclar(voz, oscuro(v) * 0.85 if s["tipo"] == "piensa" else v, s["voz0"], 10 ** (2.5 / 20))
SON = os.path.join(K, "sonidos")
def son(nombre):
    with wave.open(os.path.join(SON, nombre)) as w:
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            x = x.reshape(-1, 2).mean(axis=1)
    return x / (np.abs(x).max() + 1e-6)
cich = son("chicharras.wav")
pista += np.tile(cich, N // len(cich) + 1)[:N] * 0.035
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
        for k in range(12):
            mezclar(pista, carta_s * 0.25, s["t0"] + 0.1 + k * 0.12)
    if s.get("canto"):
        mezclar(pista, golpe * 0.55, s["t0"])
        mezclar(pista, golpe * 0.45, s["t0"] + 0.13)
# guitarra criolla (Karplus-Strong) solo en la presentación, como Santi
T_MUS = T_REP
def cuerda(f, d_=1.6):
    n = int(d_ * SR); p = int(SR / f)
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    out = np.empty(n, np.float32)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.996
    return out
acordes = [[110, 164.8, 220, 261.6, 329.6], [98, 146.8, 196, 246.9, 293.7], [87.3, 130.8, 174.6, 220, 261.6],
           [82.4, 123.5, 164.8, 207.7, 246.9]]
_ks, paso, k, tt = {}, 60 / 96 / 2, 0, 0.0
while tt < T_MUS + 1.0:
    f = acordes[(k // 8) % 4][[0, 3, 2, 4, 1, 3, 2, 4][k % 8]]
    if f not in _ks:
        _ks[f] = cuerda(f)
    mezclar(musica, _ks[f], tt, 0.35 if k % 8 == 0 else 0.22)
    k += 1; tt += paso
musica *= np.clip((T_MUS + 1.0 - np.arange(N) / SR) / 1.5, 0, 1).astype(np.float32)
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
CTRL = os.path.join(os.path.dirname(os.path.abspath(SALIDA)), "control")
os.makedirs(CTRL, exist_ok=True)
solo = os.environ.get("SOLO")
if solo:
    for x in solo.split(","):
        cuadro(int(float(x) * FPS)).save(f"{CTRL}/t{float(x):06.2f}.jpg", quality=88)
    sys.exit()
for s in SEGS:
    n = int(((s["t0"] + s["t1"]) / 2) * FPS)
    cuadro(n).resize((480, 270)).save(f"{CTRL}/{n:06d}.jpg", quality=85)
NF = int(TOTAL * FPS)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                       "-r", str(FPS), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium",
                       "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                       "-movflags", "+faststart", "-shortest", SALIDA], stdin=subprocess.PIPE)
for n in range(NF):
    ff.stdin.write(cuadro(n).tobytes())
ff.stdin.close(); ff.wait()
os.remove(wav)
print("OK", SALIDA, f"{TOTAL:.1f} s")
