"""Partido completo de a 4, a 30 (17/12): montaje sobre los renders de render_partido.py.

  python3 montaje_partido.py <voces> <salida.mp4>            # todo
  SOLO=12.5,80 python3 montaje_partido.py <voces> <salida>   # solo esos cuadros, a control/

Qué cambió respecto de montaje4.py (pedidos de Valentín del 17/12):
- Se entiende quién juega: la cenital va en un marco con una barra arriba (mano, quién reparte, quién es mano, marcador,
  baza y lo que está en juego), el nombre sobre cada silla y un aro en quien le toca tirar o responder.
- Cada uno tiene su esquina con sus cartas, al lado de su silla: Claude arriba a la izquierda, Grok arriba a la
  derecha, Gemini abajo a la derecha, GPT abajo a la izquierda (los compañeros quedan en diagonal, como en la mesa).
- "HABLA" / "PIENSA" en la etiqueta y en la esquina de quien habla. Al terminar cada baza, un cartel con quién la ganó.
- Sin grillos: una guitarra muy suave de fondo durante todo el partido, que baja cuando hablan.
- Las cartas que vuelan se dibujan en 2D sobre las cenitales (una por estado de la mesa).
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(AQUI)
sys.path.insert(0, AQUI)
from guion_partido import EV, P, EQUIPO, CORTE
from render_partido import cen, cu, J as JR, mazo as mazo_de, POSES

VOCES, SALIDA = sys.argv[1], sys.argv[2]
CARTAS = os.path.join(K, "cartas")
W, H, FPS, SR = 1920, 1080, 24, 48000
F_MONT = "/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
F_MAQ = "/usr/share/fonts/truetype/google-fonts/ofl/courierprime/CourierPrime-Bold.ttf"
COL = {"claude": (232, 112, 58), "gpt": (40, 190, 140), "gemini": (90, 140, 245), "grok": (190, 190, 200),
       "narrador": (255, 255, 255)}
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO", "gemini": "LA MEMORIOSA", "grok": "EL PICANTE",
         "narrador": "EL RELATOR"}
NOMBRE = {"claude": "CLAUDE", "gpt": "CHATGPT", "gemini": "GEMINI", "grok": "GROK"}
CORTO = {"claude": "CLAUDE", "gpt": "GPT", "gemini": "GEMINI", "grok": "GROK"}
EQUIPOS = {"A": ("claude", "gemini"), "B": ("gpt", "grok")}
NOM_EQ = {"A": "CLAUDE Y GEMINI", "B": "CHATGPT Y GROK"}
ORDEN = ["claude", "gpt", "gemini", "grok"]
MANOS = {m["n"]: m for m in P["manos"]}

# ------------------------------------------------------------------ geometría de la mesa (la de escena4.py)
GEO = {"claude": (180, 1.32, .95), "gpt": (-90, 1.08, .66), "gemini": (0, 1.32, .95), "grok": (90, 1.08, .66)}
ESC, OX, OY = 0.88, 115, 108         # la cenital va achicada dentro de un marco, con la barra de info arriba

def Pw(k, r, lat=0.0):
    th = math.radians(GEO[k][0])
    return r * math.cos(th) - lat * math.sin(th), r * math.sin(th) + lat * math.cos(th)

def proj(x, y, z=0.775):
    f = 1546.7 / (4.9 - z)
    return OX + (960 + x * f) * ESC, OY + (540 - y * f) * ESC

def esc_z(z):
    return 1546.7 / (4.9 - z) * ESC

def lugar_jugada(k, i):
    x, y = Pw(k, 0.3 + 0.075 * i, 0.035 * (i - 1))
    return proj(x, y, 0.779 + 0.003 * i), GEO[k][0] - 90 + (i - 1) * 7

def lugar_mano(k):
    x, y = Pw(k, GEO[k][1] - 0.5, 0.2)
    return proj(x, y, 0.87)

def lugar_silla(k):
    x, y = Pw(k, GEO[k][1], 0)
    return proj(x, y, 1.34)

ESQ = {"claude": ("izq", "arr"), "grok": ("der", "arr"), "gemini": ("der", "aba"), "gpt": ("izq", "aba")}

# ------------------------------------------------------------------ utilidades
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

def sombra(lz, box, r=12, a=110, blur=10):
    x0, y0, x1, y1 = [int(v) for v in box]
    pad = blur * 3
    s = Image.new("RGBA", (x1 - x0 + 2 * pad, y1 - y0 + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(s).rounded_rectangle((pad, pad, pad + x1 - x0, pad + y1 - y0), radius=r, fill=(0, 0, 0, a))
    lz.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur)), (x0 - pad, y0 - pad))

def texto_c(d, cx, y, txt, f, fill, sw=0):
    tw = d.textlength(txt, font=f)
    d.text((cx - tw / 2, y), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=(0, 0, 0))

def pill(d, x, y, txt, f, fg, bg, pad=14, h=None, centro=False):
    tw = d.textlength(txt, font=f)
    h = h or int(f.size * 1.5)
    if centro:
        x -= tw / 2 + pad
    d.rounded_rectangle((x, y, x + tw + 2 * pad, y + h), radius=h // 2, fill=bg)
    d.text((x + pad, y + (h - f.size) / 2 - f.size * 0.12), txt, font=f, fill=fg)
    return x + tw + 2 * pad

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

_img = {}
def foto(ruta, marco=False):
    k = (ruta, marco)
    if k not in _img:
        if len(_img) > 30:
            _img.clear()
        if os.path.exists(ruta):
            im = Image.open(ruta).convert("RGB")
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
        else:
            im = Image.new("RGB", (W, H), (70, 70, 76))
            ImageDraw.Draw(im).text((60, 160), os.path.basename(ruta), font=fuente(40, 700), fill=(220, 220, 220))
        if marco:     # la cenital achicada dentro del marco oscuro
            fondo = Image.new("RGB", (W, H), (22, 20, 24))
            fondo.paste(im.resize((int(W * ESC), int(H * ESC)), Image.LANCZOS), (OX, OY))
            im = fondo
        _img[k] = im
    return _img[k]

def zoom(im, z, cx=0.5, cy=0.5, dx=0.0, dy=0.0):
    if abs(z - 1) < 1e-3 and not dx and not dy:
        return im
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2 + dx, 0), W - w)
    y0 = min(max(cy * H - h / 2 + dy, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

# ------------------------------------------------------------------ voces
tiempos = json.load(open(f"{VOCES}/tiempos.json")) if os.path.exists(f"{VOCES}/tiempos.json") else {}

def dur(e):
    t = tiempos.get(str(e["i"]))
    if t:
        return t["dur"]
    return 0.35 + 0.32 * len(e["texto"].split()) + 0.15 * e["texto"].count(",")

def leer_voz(i):
    ruta = f"{VOCES}/{int(i):02d}.wav"
    if not os.path.exists(ruta):
        return None
    with wave.open(ruta) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(axis=1)
        sr = w.getframerate()
    if sr != SR:
        a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    return a

# ------------------------------------------------------------------ plan: segmentos con estado de la mesa
def cara_de(e):
    if e.get("cara"):
        return e["cara"]
    if e.get("respuesta") == "no_quiero" or "son_buenas" in e:
        return "sudor"
    if e.get("canto") or e.get("respuesta") == "quiero":
        return "ceja"
    if e.get("final") and e["quien"] in EQUIPOS[P["ganador"]]:
        return "sonrisa"
    if e.get("final"):
        return "sudor"
    return "n"

SEGS = []
t = 0.0
pts = {"A": 0, "B": 0}
mano = None
est = 0            # cuántas cartas se tiraron en la mano
juego = ""         # lo que está en juego (truco, retruco...)
pendiente = None   # canto que espera respuesta
envido_en = ""
ult_baza = None

def siguiente(i0):
    """Quién tiene que actuar después del evento i0: responde a un canto o tira una carta."""
    for e in EV[i0 + 1:]:
        if e.get("mano") != EV[i0].get("mano") or e["tipo"] in ("puntos", "cierre"):
            return None
        if pendiente and (e.get("respuesta") or e.get("canto", "").startswith("QUIERO") or
                          e.get("canto") in ("ENVIDO ENVIDO", "REAL ENVIDO", "FALTA ENVIDO")):
            return e["quien"], "RESPONDE"
        if "tira" in e:
            return e["quien"], "TIRA"
    return None

for i, e in enumerate(EV):
    tp = e["tipo"]
    s = dict(e, idx=i, t0=t, pts=dict(pts), mano_n=mano, est=est, juego=juego, envido=envido_en)
    if tp == "reparto":
        mano = e["mano"]; est = 0; juego = ""; envido_en = ""; pendiente = None; ult_baza = None
        s.update(mano_n=mano, est=0, juego="", envido="", d=2.7)
    elif tp == "tira":
        s.update(d=1.05, t_tiro=t + 0.12, d_vuelo=0.42)
    elif tp in ("linea", "narra"):
        dv = dur(e)
        pre = 0.12
        if "tira" in e:
            s.update(t_tiro=t + 0.1, d_vuelo=0.42)
            s["d"] = max(1.05, pre + dv + 0.35)
            s["plano"] = "cenital"
        elif tp == "narra" or e.get("intro") and e.get("plano"):
            s["plano"] = e.get("plano", "cenital")
            s["d"] = pre + dv + 0.45
        else:
            s["plano"] = "cu"
            s["d"] = pre + dv + (0.45 if e.get("piensa") else 0.3)
        if e.get("rotulo"):
            s["d"] = max(s["d"], 2.4)
        s["voz0"] = t + pre
        s["dv"] = dv
    elif tp == "baza":
        s["d"] = 1.35
    elif tp == "tanto_gana":
        s["d"] = 1.5
    elif tp == "puntos":
        s["d"] = 2.0
        s["pts_nuevos"] = dict(e["marcador"])
    elif tp == "cierre":
        s["d"] = 4.2
    # estado de cantos
    c = None if e.get("respuesta") else e.get("canto")
    if c:
        if "ENVIDO" in c:
            envido_en = c
        pendiente = c
    if e.get("respuesta"):
        if pendiente and "ENVIDO" not in (pendiente or "") and e["respuesta"] == "quiero":
            juego = {"TRUCO": "TRUCO", "QUIERO RETRUCO": "RETRUCO", "QUIERO VALE CUATRO": "VALE CUATRO"}.get(pendiente, juego)
        if pendiente and "ENVIDO" in pendiente:
            envido_en = (envido_en + (" · QUERIDO" if e["respuesta"] == "quiero" else " · NO QUERIDO"))
        pendiente = None
    if c and c.startswith("QUIERO"):      # "quiero retruco" acepta lo anterior
        juego = {"QUIERO RETRUCO": "TRUCO", "QUIERO VALE CUATRO": "RETRUCO"}[c]
    s["turno"] = siguiente(i) if mano else None
    s["d"] = round(s["d"] * FPS) / FPS
    s["t1"] = t + s["d"]
    if "tira" in e:
        s["est1"] = est + 1
        est += 1
    if tp == "baza":
        ult_baza = e
    if tp == "puntos":
        pts = dict(e["marcador"])
    s["juego_desp"] = juego
    s["envido_desp"] = envido_en
    SEGS.append(s)
    t = s["t1"]
TOTAL = t

# quién tiró cada carta de cada mano (para los paneles y la baza)
TIRADAS = {}
for s in SEGS:
    if "tira" in s:
        TIRADAS.setdefault(s["mano_n"], []).append((s["quien"], s["tira"]))

def jugadas_en(s, t):
    n = s["est"]
    if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"]:
        n += 1
    return TIRADAS.get(s["mano_n"], [])[:n]

# ------------------------------------------------------------------ envolventes para la boca
ENV = {}
for s in SEGS:
    if "i" in s:
        v = leer_voz(s["i"])
        if v is not None:
            paso = SR // FPS
            n = len(v) // paso
            rms = np.sqrt(np.mean(v[:n * paso].reshape(n, paso) ** 2, axis=1))
            ENV[s["i"]] = rms / (rms.max() + 1e-6)

def boca(s, t):
    rel = t - s["voz0"]
    if rel < 0 or s.get("piensa"):
        return 0
    env = ENV.get(s["i"])
    if env is not None:
        k = int(rel * FPS)
        return int(k < len(env) and env[k] > 0.22)
    return int(rel < s["dv"] and (int(rel * FPS) // 3) % 3 != 2)

def palabras_vistas(s, t, n):
    rel = t - s["voz0"]
    if rel < 0:
        return 0
    ws = tiempos.get(str(s["i"]), {}).get("palabras")
    if ws and len(ws) == n:
        return sum(1 for w in ws if w[0] <= rel + 0.05)
    return min(n, int(rel / max(0.2, s["dv"] / n)) + 1)

def lineas_texto(d, palabras, f, ancho):
    out, cur = [], []
    for p in palabras:
        if cur and d.textlength(" ".join(cur + [p]), font=f) > ancho:
            out.append(cur); cur = []
        cur.append(p)
    if cur:
        out.append(cur)
    return out

# ------------------------------------------------------------------ HUD
def barra(lz, s, t, pts):
    """Arriba: mano, quién reparte y quién es mano, el marcador y la baza / lo que está en juego."""
    d = ImageDraw.Draw(lz)
    d.rectangle((0, 0, W, 96), fill=(16, 15, 19, 238))
    d.rectangle((0, 96, W, 99), fill=(60, 58, 66, 255))
    n = s.get("mano_n")
    if n:
        m = MANOS[n]
        d.text((30, 10), f"MANO {n}", font=fuente(40, 900), fill=(250, 250, 250))
        f = fuente(23, 700)
        x = 34
        y = 60
        for lab, q in (("reparte", m["reparte"]), ("es mano", m["mano"])):
            d.text((x, y), lab, font=f, fill=(170, 170, 178)); x += d.textlength(lab + " ", font=f)
            d.text((x, y), CORTO[q], font=fuente(23, 900), fill=COL[q]); x += d.textlength(CORTO[q] + "   ", font=fuente(23, 900))
    # marcador
    fN, fT = fuente(64, 900), fuente(24, 900)
    cx = W / 2
    for eq, lado in (("A", -1), ("B", 1)):
        a, b = EQUIPOS[eq]
        num = str(pts[eq])
        tw = d.textlength(num, font=fN)
        xn = cx + lado * 70 - (tw if lado < 0 else 0)
        d.text((xn, 6), num, font=fN, fill=(255, 255, 255))
        # nombres del equipo al lado del número
        txt_a, txt_b = CORTO[a], CORTO[b]
        y1, y2 = 17, 48
        if lado < 0:
            xe = xn - 26
            d.text((xe - d.textlength(txt_a, font=fT), y1), txt_a, font=fT, fill=COL[a])
            d.text((xe - d.textlength(txt_b, font=fT), y2), txt_b, font=fT, fill=COL[b])
        else:
            xe = xn + tw + 26
            d.text((xe, y1), txt_a, font=fT, fill=COL[a])
            d.text((xe, y2), txt_b, font=fT, fill=COL[b])
    d.text((cx - 9, 10), "-", font=fN, fill=(150, 150, 160))
    d.text((cx - 22, 74), "a 30", font=fuente(17, 700), fill=(130, 130, 140))
    # derecha: baza en curso y lo que está en juego
    if n:
        jug = jugadas_en(s, t)
        nb = max(1, min(3, len(jug) // 4 + (0 if s["tipo"] == "baza" else 1)))
        en = [q for q, _ in jug[(nb - 1) * 4: nb * 4]]
        xr = W - 30
        f = fuente(23, 900)
        tur = s.get("turno")
        chips = []
        # el orden de la baza: arranca el que salió primero en esta baza
        ts = TIRADAS.get(n, [])[(nb - 1) * 4: nb * 4]
        orden = [q for q, _ in ts] + [q for q in ORDEN if q not in [x for x, _ in ts]][:4 - len(ts)]
        x = xr
        for q in reversed(orden):
            hecho = q in en
            txt = CORTO[q]
            w = d.textlength(txt, font=f) + 26
            x -= w
            al = 255 if (hecho or (tur and tur[0] == q)) else 110
            bg = COL[q] + (al,) if hecho else (40, 40, 46, 255)
            fg = (15, 15, 18) if hecho else COL[q] + (al,)
            d.rounded_rectangle((x, 12, x + w, 46), radius=17, fill=bg)
            if tur and tur[0] == q and not hecho:
                pul = 0.5 + 0.5 * math.sin(t * 7)
                d.rounded_rectangle((x - 3, 9, x + w + 3, 49), radius=20, outline=COL[q] + (int(150 + 105 * pul),), width=3)
            d.text((x + 13, 16), txt, font=f, fill=fg)
            x -= 8
        d.text((x - d.textlength(f"{nb}ª BAZA", font=fuente(24, 900)) - 6, 15), f"{nb}ª BAZA", font=fuente(24, 900),
               fill=(235, 235, 240))
        juego = s["juego_desp"] if t >= s["t0"] + 0.25 else s["juego"]
        env = s["envido_desp"] if t >= s["t0"] + 0.25 else s["envido"]
        partes = []
        if env:
            partes.append(env)
        if juego:
            partes.append(juego + " QUERIDO")
        txt = "  ·  ".join(partes) if partes else "sin cantos"
        f2 = fuente(21, 800)
        d.text((xr - d.textlength(txt, font=f2), 60), txt, font=f2, fill=(240, 200, 90) if partes else (130, 130, 140))

def roles(n):
    m = MANOS[n]
    r = {q: [] for q in ORDEN}
    r[m["mano"]].append("MANO")
    for eq, q in m["pies"].items():
        r[q].append("PIE")
    r[m["reparte"]].append("REPARTE")
    return r

CWP = 74
def esquina(lz, k, s, t, jug, hab):
    """Las cartas de cada uno al lado de su silla (las jugadas, apagadas)."""
    d = ImageDraw.Draw(lz)
    lado, alto = ESQ[k]
    n = s["mano_n"]
    m = MANOS[n]
    tur = s.get("turno")
    activo = tur and tur[0] == k
    gap = 8
    wcar = 3 * CWP + 2 * gap
    w = wcar + 24
    h = 52 + int(CWP * 1.54) + 16
    x0 = 18 if lado == "izq" else W - 18 - w
    y0 = 112 if alto == "arr" else H - 18 - h
    sombra(lz, (x0, y0, x0 + w, y0 + h), r=16, a=100, blur=8)
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), radius=16, fill=(18, 17, 22, 222))
    if activo:
        pul = 0.5 + 0.5 * math.sin(t * 7)
        d.rounded_rectangle((x0 - 2, y0 - 2, x0 + w + 2, y0 + h + 2), radius=18, outline=COL[k] + (int(140 + 115 * pul),),
                            width=4)
    d.ellipse((x0 + 12, y0 + 13, x0 + 30, y0 + 31), fill=COL[k])
    d.text((x0 + 38, y0 + 7), CORTO[k], font=fuente(26, 900), fill=(248, 248, 248))
    x = x0 + 44 + d.textlength(CORTO[k], font=fuente(26, 900))
    for r in [r for r in roles(n)[k] if r != "REPARTE"]:
        x = pill(d, x, y0 + 11, r, fuente(15, 900), (20, 20, 24), (240, 200, 90) if r == "PIE" else (225, 225, 230),
                 pad=8, h=24) + 5
    estado = None
    if hab:
        estado = hab
    elif activo:
        estado = "RESPONDE" if tur[1] == "RESPONDE" else "LE TOCA"
    if estado:      # afuera del panel: abajo de las de arriba, arriba de las de abajo
        f = fuente(19, 900)
        ye = y0 + h + 8 if alto == "arr" else y0 - 38
        pill(d, x0 + 6, ye, estado, f, (15, 15, 18), COL[k], pad=12, h=30)
    tiradas = [c for q, c in jug if q == k]
    cx = x0 + 12
    for i, c in enumerate(m["cartas"][k]):
        im = carta(c, CWP)
        if c in tiradas:
            im = apagar(im, 0.33, 0.75)
        lz.alpha_composite(im, (int(cx + i * (CWP + gap)), int(y0 + 46)))

def etiqueta_silla(lz, k, s, t, hab):
    d = ImageDraw.Draw(lz)
    x, y = lugar_silla(k)
    tur = s.get("turno")
    activo = tur and tur[0] == k
    if activo:
        pul = 0.5 + 0.5 * math.sin(t * 7)
        r = 118
        capa = Image.new("RGBA", (2 * r + 20, 2 * r + 20), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.ellipse((10, 10, 10 + 2 * r, 10 + 2 * r), outline=COL[k] + (int(120 + 110 * pul),), width=9)
        lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(1.2)), (int(x - r - 10), int(y - r - 10)))
    txt = CORTO[k]
    f = fuente(24, 900)
    tw = d.textlength(txt, font=f)
    yy = y - 18
    d.rounded_rectangle((x - tw / 2 - 14, yy, x + tw / 2 + 14, yy + 36), radius=18, fill=COL[k] + (240,))
    d.text((x - tw / 2, yy + 4), txt, font=f, fill=(15, 15, 18) if k != "grok" else (15, 15, 18))
    lab = None
    if hab:
        lab = hab
    elif activo:
        lab = "RESPONDE" if tur[1] == "RESPONDE" else "LE TOCA"
    if lab:
        f2 = fuente(18, 900)
        tw2 = d.textlength(lab, font=f2)
        d.rounded_rectangle((x - tw2 / 2 - 10, yy + 40, x + tw2 / 2 + 10, yy + 66), radius=13, fill=(18, 18, 22, 235))
        d.text((x - tw2 / 2, yy + 43), lab, font=f2, fill=COL[k])

def subt(lz, s, t, cx=W / 2, y1=1050, globo=False, etiqueta=True):
    """'NOMBRE · HABLA' y el texto que se va escribiendo al ritmo de la voz."""
    q = s["quien"]
    pal = s["texto"].split()
    d = ImageDraw.Draw(lz)
    f = fuente(44, 700, maq=True)
    ancho = 900 if globo else 1100
    lns = lineas_texto(d, pal, f, ancho)
    vis = palabras_vistas(s, t, len(pal))
    idx, k0 = [], 0
    for ln in lns:
        idx.append((k0, ln)); k0 += len(ln)
    act = max(0, vis - 1)
    li = next((j for j, (k0, ln) in enumerate(idx) if k0 <= act < k0 + len(ln)), len(idx) - 1)
    ini = min(max(0, li - li % 2), max(0, len(idx) - 2))
    mostrar = idx[ini:ini + 2]
    alto = 60 * len(mostrar)
    y0 = y1 - alto - 24
    a = ease((t - s["t0"]) / 0.15)
    if globo:
        x0, x1 = cx - ancho / 2 - 36, cx + ancho / 2 + 36
        sombra(lz, (x0, y0 - 10, x1, y1), r=34, a=int(90 * a), blur=12)
        d.rounded_rectangle((x0, y0 - 10, x1, y1), radius=34, fill=(250, 250, 246, int(240 * a)), outline=COL[q] + (255,),
                            width=4)
        for k_, r_ in ((0, 16), (1, 10)):
            d.ellipse((cx - r_ + 300, y0 - 40 - k_ * 34 - r_, cx + r_ + 300, y0 - 40 - k_ * 34 + r_),
                      fill=(250, 250, 246, int(240 * a)), outline=COL[q] + (255,), width=3)
    if etiqueta and q != "narrador":
        lab = f"{CORTO[q]} · {APODO[q]} · {'PIENSA' if s.get('piensa') else 'RESPONDE' if s.get('respuesta') else 'HABLA'}"
        fl = fuente(25, 900)
        tw = d.textlength(lab, font=fl)
        yl = y0 - (70 if globo else 50)
        d.rounded_rectangle((cx - tw / 2 - 18, yl, cx + tw / 2 + 18, yl + 40), radius=20, fill=(18, 18, 22, int(230 * a)))
        d.text((cx - tw / 2, yl + 6), lab, font=fl, fill=COL[q] + (int(255 * a),))
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        frase = " ".join(ln[:n])
        x = cx - d.textlength(" ".join(ln), font=f) / 2
        y = y0 + 6 + j * 60
        if globo:
            d.text((x, y), frase, font=f, fill=(25, 25, 30, int(255 * a)))
        else:
            d.text((x, y), frase, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=4, stroke_fill=(0, 0, 0))

def cartel_canto(lz, s, t):
    rel = t - s["t0"]
    if rel < 0:
        return
    sc = 0.6 + 0.4 * salir(rel / 0.22)
    txt = s["canto"] if s["canto"].startswith("EL ") else f"¡{s['canto']}!"
    f = fuente(118 if len(txt) < 16 else 92, 900)
    capa = Image.new("RGBA", (1500, 300), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    tw = d.textlength(txt, font=f)
    col = COL[s["quien"]]
    d.text((750 - tw / 2, 40), txt, font=f, fill=(255, 255, 255), stroke_width=7,
           stroke_fill=tuple(int(c * 0.25) for c in col))
    d.rounded_rectangle((750 - tw / 2, 205, 750 - tw / 2 + tw * min(1, rel / 0.3), 217), radius=6, fill=col)
    capa = capa.resize((int(1500 * sc), int(300 * sc)), Image.LANCZOS)
    lz.alpha_composite(capa, (int(W / 2 - capa.width / 2), int(900 - capa.height / 2)))
    d2 = ImageDraw.Draw(lz)
    verbo = "RESPONDE" if s["canto"] in ("QUIERO", "NO QUIERO") else "CANTA"
    lab = f"{CORTO[s['quien']]} · {APODO[s['quien']]} · {verbo}"
    fl = fuente(25, 900)
    tw = d2.textlength(lab, font=fl)
    d2.rounded_rectangle((W / 2 - tw / 2 - 18, 752, W / 2 + tw / 2 + 18, 792), radius=20, fill=(18, 18, 22, 230))
    d2.text((W / 2 - tw / 2, 758), lab, font=fl, fill=col)

def cartel_centro(lz, lineas, rel, dur_s, y=470):
    """Un cartel en el medio de la mesa (baza, envido, puntos). lineas = [(texto, color, tamaño)]."""
    a = ease(rel / 0.18) * (1 - ease((rel - dur_s + 0.2) / 0.2))
    if a <= 0:
        return
    sc = 0.85 + 0.15 * salir(rel / 0.25)
    capa = Image.new("RGBA", (W, 400), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    alto = sum(int(z * 1.25) for _, _, z in lineas) + 40
    ancho = max(d.textlength(tx, font=fuente(z, 900)) for tx, _, z in lineas) + 90
    y0 = 200 - alto / 2
    d.rounded_rectangle((W / 2 - ancho / 2, y0, W / 2 + ancho / 2, y0 + alto), radius=28, fill=(16, 15, 19, 235))
    yy = y0 + 20
    for tx, col, z in lineas:
        texto_c(d, W / 2, yy, tx, fuente(z, 900), col)
        yy += int(z * 1.25)
    if sc != 1:
        capa = capa.resize((int(W * sc), int(400 * sc)), Image.LANCZOS)
    ar = np.array(capa); ar[..., 3] = (ar[..., 3] * a).astype(np.uint8)
    lz.alpha_composite(Image.fromarray(ar), (int(W / 2 - capa.width / 2), int(y - capa.height / 2)))

_anot = {}
def anotador(p):
    k = (p["A"], p["B"])
    if k in _anot:
        return _anot[k]
    w, h = 300, 400
    rng = np.random.default_rng(7)
    base = np.full((h, w, 3), (246, 241, 228), np.float32) + rng.normal(0, 4, (h, w, 1))
    im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=12, fill=255)
    im.putalpha(m)
    d = ImageDraw.Draw(im)
    tinta = (30, 34, 48)
    for i, eq in enumerate("AB"):
        cx = 78 + i * 144
        for j, q in enumerate(EQUIPOS[eq]):
            nom = CORTO[q]
            tw = d.textlength(nom, font=fuente(21, 900))
            d.text((cx - tw / 2, 10 + j * 24), nom, font=fuente(21, 900), fill=COL[q] if q != "grok" else (90, 90, 100))
    d.line((150, 66, 150, h - 30), fill=tinta, width=3)
    d.line((16, 66, w - 16, 66), fill=tinta, width=3)
    d.line((22, 66 + 3 * 52 + 18, w - 22, 66 + 3 * 52 + 18), fill=tinta, width=2)     # malas arriba, buenas abajo
    rj = np.random.default_rng(3)
    def palitos(cx, cy, n):
        s = 34
        x0, y0 = cx - s / 2, cy - s / 2
        lados = [((x0, y0), (x0, y0 + s)), ((x0, y0), (x0 + s, y0)), ((x0 + s, y0), (x0 + s, y0 + s)),
                 ((x0, y0 + s), (x0 + s, y0 + s)), ((x0, y0), (x0 + s, y0 + s))]
        for j in range(n):
            a, b = lados[j]
            jit = rj.normal(0, 1.1, 4)
            d.line((a[0] + jit[0], a[1] + jit[1], b[0] + jit[2], b[1] + jit[3]), fill=tinta, width=4)
    for i, eq in enumerate("AB"):
        cx = 78 + i * 144
        for g in range(6):
            n = min(5, max(0, p[eq] - 5 * g))
            if n:
                palitos(cx, 66 + 30 + g * 52 + (18 if g >= 3 else 0), n)
    _anot[k] = im
    return im

def carta_rot(nombre, w, ang, flip=1.0):
    im = carta(nombre, w)
    if flip < 0.999:
        im = im.resize((max(1, int(im.width * flip)), im.height), Image.BICUBIC)
    return im.rotate(ang, resample=Image.BICUBIC, expand=True)

# ------------------------------------------------------------------ cuadro
def seg_en(t):
    lo, hi = 0, len(SEGS) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if SEGS[mid]["t0"] <= t:
            lo = mid
        else:
            hi = mid - 1
    return SEGS[lo]

def habla_de(s, t):
    if "i" in s and s["quien"] != "narrador" and s["voz0"] <= t <= s["t1"] - 0.1:
        return "PIENSA" if s.get("piensa") else "HABLA"
    return None

def cenital(s, t, est):
    n = s["mano_n"]
    return foto(cen(n, est), marco=True)

def vuelo_carta(lz, s, t):
    """La carta que tira: sale de la mano del jugador (boca abajo), gira y cae en su lugar."""
    u = (t - s["t_tiro"]) / s["d_vuelo"]
    if not (0 <= u < 1):
        return
    k = s["quien"]
    i = len([1 for q, _ in TIRADAS[s["mano_n"]][:s["est"]] if q == k])
    (x1, y1), yaw = lugar_jugada(k, i)
    x0, y0 = lugar_mano(k)
    e = ease(u)
    x = x0 + (x1 - x0) * e
    y = y0 + (y1 - y0) * e
    wfin = 0.24 * esc_z(0.779)
    w = int(wfin * (0.75 + 0.25 * e) * (1 + 0.4 * math.sin(math.pi * u)))
    ang = yaw + 160 * (1 - e)
    fl = math.cos(math.pi * min(1, u * 1.25))
    nombre = "dorso" if fl > 0 else s["tira"]
    im = carta_rot(nombre, w, ang, max(0.05, abs(fl)))
    sombra(lz, (x - w * 0.45 + 18 * math.sin(math.pi * u), y - w * 0.7 + 22 * math.sin(math.pi * u),
                x + w * 0.45 + 18 * math.sin(math.pi * u), y + w * 0.7 + 22 * math.sin(math.pi * u)), r=8, a=70, blur=10)
    lz.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def reparto(lz, s, t):
    n = s["mano_n"]
    m = MANOS[n]
    mz, yw = mazo_de(m["reparte"])
    xm, ym = proj(mz[0], mz[1], 0.81)
    i0 = ORDEN.index(m["mano"])
    for j in range(12):
        k = ORDEN[(i0 + j) % 4]
        t_ini = s["t0"] + 0.75 + j * 0.11
        u = (t - t_ini) / 0.36
        if u < 0:
            continue
        x1, y1 = lugar_mano(k)
        x1 += (j // 4 - 1) * 14
        e = ease(min(u, 1))
        x = xm + (x1 - xm) * e
        y = ym + (y1 - ym) * e
        w = int(56 * (1 + 0.25 * math.sin(math.pi * min(u, 1))))
        im = carta_rot("dorso", w, yw + (GEO[k][0] - 90 - yw) * e + 30 * (j % 3 - 1))
        lz.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)))

def hud(lz, s, t, pts, sillas=True):
    if "t_tiro" in s and t < s["t_tiro"] + s["d_vuelo"]:
        s = dict(s, turno=(s["quien"], "TIRA"))      # mientras vuela la carta, el turno es del que tira
    jug = jugadas_en(s, t)
    hab = habla_de(s, t)
    q_h = s["quien"] if hab else None
    barra(lz, s, t, pts)
    for k in ORDEN:
        esquina(lz, k, s, t, jug, hab if q_h == k else None)
    if sillas:
        for k in ORDEN:
            etiqueta_silla(lz, k, s, t, hab if q_h == k else None)

def cuadro(nf):
    t = nf / FPS
    s = seg_en(t)
    tl = t - s["t0"]
    D = s["t1"] - s["t0"]
    tp = s["tipo"]
    pts = s["pts_nuevos"] if s.get("pts_nuevos") and tl > 0.5 else s["pts"]
    flash = 0
    if tp == "cierre":
        return cierre(s, t)
    if s.get("intro") and s.get("rotulo"):
        q = s["quien"]
        base = foto(cu(q, "n", boca(s, t)))
        lz = zoom(base, 1.03 + 0.04 * tl / D).convert("RGBA")
        rotulo(lz, s, t)
        subt(lz, s, t, etiqueta=False)
        return fin(lz, t)
    if s.get("intro"):
        base = foto(cen(1, "pre"), marco=True)
        lz = zoom(base, 1.0 + 0.03 * tl / D).convert("RGBA")
        s_hud = dict(s, mano_n=None, turno=None)
        barra(lz, s_hud, t, pts)
        if "pie" in s["texto"]:
            m = MANOS[1]
            for eq, q in m["pies"].items():
                x, y = lugar_silla(q)
                d = ImageDraw.Draw(lz)
                pill(d, x, y - 18, f"{CORTO[q]} · PIE", fuente(26, 900), (15, 15, 18), (240, 200, 90), centro=True)
        subt(lz, s, t, y1=1060)
        return fin(lz, t)
    plano = s.get("plano", "cenital")
    if tp in ("linea",) and plano == "cu":
        q = s["quien"]
        if s.get("piensa"):
            base = foto(cu(q, "piensa", 0))
            z = 1.04 + 0.03 * tl / D
            lz = zoom(base, z, dx=5 * math.sin(t * 0.8), dy=3 * math.sin(t * 0.6 + 0.7)).convert("RGBA")
            v = Image.new("RGBA", lz.size, (20, 30, 70, 55))
            lz.alpha_composite(v)
        else:
            cara = cara_de(s)
            b = boca(s, t)
            if cara in ("sonrisa", "sorpresa", "piensa"):
                key = (cara, 0) if not b else ("n", 1)
            else:
                key = (cara, b)
            base = foto(cu(q, *key))
            z = 1.02 + 0.03 * tl / D
            dx = 0
            if s.get("canto"):
                z += 0.08 * max(0, 1 - tl / 0.25)
                flash = tl < 2 / FPS
                if tl < 0.3:
                    dx = np.random.uniform(-10, 10) * (1 - tl / 0.3)
            lz = zoom(base, z, dx=dx).convert("RGBA")
            if flash:
                lz.alpha_composite(Image.new("RGBA", lz.size, (255, 255, 255, 70)))
        hud(lz, s, t, pts, sillas=False)
        if s.get("piensa"):
            subt(lz, s, t, cx=W / 2, y1=1050, globo=True)
        elif s.get("canto") and not s.get("respuesta"):
            cartel_canto(lz, s, t)
        else:
            subt(lz, s, t)
        return fin(lz, t)
    # cenital
    est = s["est"]
    if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"]:
        est = s["est1"]
    if tp == "reparto":
        est = "pre" if tl < D - 0.12 else 0
    base = cenital(s, t, est)
    z = 1.0
    lz = base.copy().convert("RGBA")
    if "tira" in s:
        vuelo_carta(lz, s, t)
    if tp == "reparto":
        reparto(lz, s, t)
    hud(lz, s, t, pts)
    if tp == "reparto":
        m = MANOS[s["mano_n"]]
        cartel_centro(lz, [(f"MANO {m['n']}", (255, 255, 255), 64),
                           (f"reparte {CORTO[m['reparte']]}  ·  es mano {CORTO[m['mano']]}", (225, 225, 230), 34),
                           (f"el envido lo canta el pie: {CORTO[m['pies']['A']]} o {CORTO[m['pies']['B']]}",
                            (240, 200, 90), 28)], tl, min(D, 1.9), y=560)
    elif tp == "baza":
        if s["gana"] == "parda":
            cartel_centro(lz, [(f"{s['n']}ª BAZA: PARDA", (240, 200, 90), 54)], tl, D, y=560)
        else:
            g = s["jugador"]
            jug = TIRADAS[s["mano_n"]][:s["est"]]
            # aro en la carta que ganó
            i = len([1 for q, c in jug if q == g]) - 1
            (xc, yc), _ = lugar_jugada(g, i)
            pul = 0.5 + 0.5 * math.sin(tl * 9)
            d = ImageDraw.Draw(lz)
            d.ellipse((xc - 78, yc - 78, xc + 78, yc + 78), outline=COL[g] + (int(160 + 95 * pul),), width=7)
            cartel_centro(lz, [(f"{s['n']}ª BAZA PARA {NOM_EQ[s['gana']]}", (255, 255, 255), 46),
                               (f"la ganó {CORTO[g]}", COL[g], 32)], tl, D, y=880)
    elif tp == "tanto_gana":
        q = s["quien"]
        cartel_centro(lz, [(f"EL ENVIDO ES DE {CORTO[q]}", COL[q], 54), (f"con {s['tanto']}", (255, 255, 255), 36)],
                      tl, D, y=560)
    elif tp == "puntos":
        eq = s["eq"]
        m = MANOS[s["mano_n"]]
        otro = {"A": "Claude y Gemini", "B": "ChatGPT y Grok"}["B" if eq == "A" else "A"]
        if s["por"] == "envido":
            por = "por la falta envido" if "FALTA" in s["envido"] else "por el envido"
            if "NO QUERIDO" in s["envido"]:
                por = f"porque {otro} no quisieron el envido"
        elif "no quiso" in m["motivo"]:
            por = f"porque {otro} " + m["motivo"].replace("no quiso", "no quisieron")
        elif s["juego"]:
            por = "ganaron el " + {"TRUCO": "truco", "RETRUCO": "retruco", "VALE CUATRO": "vale cuatro"}[s["juego"]]
        else:
            por = "ganaron la mano"
        an = anotador(s["pts_nuevos"] if tl > 0.5 else s["pts"])
        a = ease(tl / 0.25) * (1 - ease((tl - D + 0.2) / 0.2))
        if a > 0:
            ar = np.array(an); ar[..., 3] = (ar[..., 3] * a).astype(np.uint8)
            x0, y0 = W / 2 - 150, 190
            sombra(lz, (x0, y0, x0 + 300, y0 + 400), r=12, a=int(120 * a), blur=14)
            lz.alpha_composite(Image.fromarray(ar), (int(x0), y0))
        cartel_centro(lz, [(f"+{s['pts_nuevos'][eq] - s['pts'][eq]} PARA {NOM_EQ[eq]}", (255, 255, 255), 48), (por, (225, 225, 230), 30)],
                      tl, D, y=720)
    if tp in ("linea", "narra"):
        if s.get("canto"):
            cartel_canto(lz, s, t)
        else:
            subt(lz, s, t, y1=1060, etiqueta=tp == "linea")
    return fin(lz, t)

def rotulo(lz, s, t):
    q, l2, l1 = s["rotulo"]
    rel = t - s["t0"]
    a = ease((rel - 0.2) / 0.35) * (1 - ease((rel - (s["t1"] - s["t0"]) + 0.3) / 0.25))
    if a <= 0:
        return
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x, y = 110 - 70 * (1 - a), 560
    col = COL[q]
    d.rectangle((x, y, x + 12, y + 160), fill=col)
    d.text((x + 36, y - 8), l2, font=fuente(96, 900), fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0))
    d.text((x + 40, y + 108), l1, font=fuente(44, 800), fill=col, stroke_width=3, stroke_fill=(0, 0, 0))
    eq = EQUIPO[q]
    d.text((x + 40, y + 168), "equipo de " + " y ".join(CORTO[z].capitalize() if z != "gpt" else "ChatGPT"
                                                         for z in EQUIPOS[eq]), font=fuente(30, 700),
           fill=(235, 235, 235), stroke_width=2, stroke_fill=(0, 0, 0))
    al = np.array(capa); al[..., 3] = (al[..., 3] * a).astype(np.uint8)
    lz.alpha_composite(Image.fromarray(al))

def cierre(s, t):
    tl = t - s["t0"]
    g = EQUIPOS[P["ganador"]]
    izq = foto(cu(g[0], "sonrisa", 0)); der = foto(cu(g[1], "sonrisa", 0))
    lz = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for j, im in enumerate((izq, der)):
        c = im.crop((480, 0, 1440, 1080)).convert("RGBA")
        salto = int(-30 * abs(math.sin(tl * 5))) if tl < 2.2 else 0
        lz.alpha_composite(c, (j * 960, salto + 15))
    d = ImageDraw.Draw(lz)
    d.rectangle((957, 0, 963, H), fill=(15, 15, 18))
    k = ease(tl / 0.3)
    f = fuente(96, 900)
    texto_c(d, W / 2, 110, f"GANAN {NOM_EQ[P['ganador']]}", f, (255, 255, 255, int(255 * k)), 6)
    fin_ = P["final"]
    texto_c(d, W / 2, 240, f"{fin_[P['ganador']]} a {min(fin_.values())}  ·  con una falta envido", fuente(56, 800),
            (240, 200, 90, int(255 * k)), 4)
    txt = "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"
    f = fuente(24, 600)
    tw = d.textlength(txt, font=f)
    d.rounded_rectangle((W / 2 - tw / 2 - 16, 1000, W / 2 + tw / 2 + 16, 1038), radius=18, fill=(0, 0, 0, 190))
    d.text((W / 2 - tw / 2, 1006), txt, font=f, fill=(225, 225, 230))
    return fin(lz, t)

def fin(lz, t):
    if t < 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.4)))))
    if t > TOTAL - 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * min(1, (t - TOTAL + 0.4) / 0.4)))))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio
def audio():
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
        if "i" in s:
            v = leer_voz(s["i"])
            if v is not None:
                v = v * (0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-6))        # las 5 voces al mismo nivel
                v = np.tanh(v * 1.1) / np.tanh(1.1)
                mezclar(voz, oscuro(v) * 0.85 if s.get("piensa") else v, s["voz0"], 10 ** (2.5 / 20))
    SON = os.path.join(K, "sonidos")
    def son(nombre):
        with wave.open(os.path.join(SON, nombre)) as w:
            x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            if w.getnchannels() == 2:
                x = x.reshape(-1, 2).mean(axis=1)
        return x / (np.abs(x).max() + 1e-6)
    carta_s, roce, golpe = son("carta.wav"), son("roce.wav"), son("golpe.wav")
    for s in SEGS:
        if "tira" in s:
            mezclar(pista, roce * 0.25, s["t_tiro"])
            mezclar(pista, carta_s * 0.6, s["t_tiro"] + s["d_vuelo"] - 0.03)
        if s["tipo"] == "reparto":
            for j in range(12):
                mezclar(pista, carta_s * 0.2, s["t0"] + 0.75 + j * 0.11 + 0.3)
        if s.get("canto"):
            mezclar(pista, golpe * 0.5, s["t0"])
            mezclar(pista, golpe * 0.4, s["t0"] + 0.13)
    # música: guitarra criolla muy suave (Karplus-Strong), lenta, todo el video; baja cuando alguien habla
    def cuerda(f, d_=2.4):
        n = int(d_ * SR); p = int(SR / f)
        buf = rng.uniform(-1, 1, p).astype(np.float32)
        buf = pb(buf, 3)[:p] if p > 3 else buf
        out = np.empty(n, np.float32)
        for i in range(n):
            out[i] = buf[i % p]
            buf[i % p] = 0.5 * (buf[i % p] + buf[(i + 1) % p]) * 0.997
        return out
    acordes = [[110, 164.8, 220, 261.6, 329.6], [146.8, 220, 293.7, 349.2, 440], [98, 146.8, 196, 246.9, 293.7],
               [130.8, 196, 261.6, 329.6, 392], [87.3, 130.8, 174.6, 220, 261.6], [146.8, 220, 293.7, 349.2, 440],
               [82.4, 123.5, 164.8, 207.7, 246.9], [82.4, 123.5, 164.8, 207.7, 246.9]]
    patron = [0, 2, 3, 4, 1, 3, 2, 4]
    _ks, paso, k, tt = {}, 60 / 76 / 2, 0, 0.3
    while tt < TOTAL:
        f = acordes[(k // 8) % len(acordes)][patron[k % 8]]
        if f not in _ks:
            _ks[f] = cuerda(f)
        mezclar(musica, _ks[f], tt, (0.34 if k % 8 == 0 else 0.2) * rng.uniform(0.85, 1.0))
        k += 1; tt += paso * rng.uniform(0.97, 1.03)
    musica = pb(musica, 6)                       # más apagada
    env = pb(np.abs(voz), int(0.08 * SR))
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6) if (env > 1e-4).any() else env
    duck = pb(1 - 0.6 * np.clip(env * 1.5, 0, 1), int(0.2 * SR))
    musica = musica / (np.abs(musica).max() + 1e-6) * 0.07
    pista += voz + musica * duck
    pista *= np.clip((TOTAL - np.arange(N) / SR) / 0.4, 0, 1)
    pista = pista / (np.abs(pista).max() + 1e-6) * 0.89
    wav = SALIDA + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((pista[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())
    return wav

# ------------------------------------------------------------------ salida
if __name__ == "__main__":
    CTRL = os.path.join(os.path.dirname(os.path.abspath(SALIDA)), "control")
    os.makedirs(CTRL, exist_ok=True)
    print(f"{TOTAL:.1f} s, {len(SEGS)} segmentos", flush=True)
    solo = os.environ.get("SOLO")
    if solo:
        for x in solo.split(","):
            cuadro(int(float(x) * FPS)).save(f"{CTRL}/t{float(x):07.2f}.jpg", quality=88)
        sys.exit()
    if os.environ.get("HOJA"):
        for s in SEGS:
            n = int(((s["t0"] + s["t1"]) / 2) * FPS)
            cuadro(n).resize((480, 270)).save(f"{CTRL}/{n:06d}.jpg", quality=85)
        sys.exit()
    partes = int(os.environ.get("PARTES", "3"))
    NF = int(TOTAL * FPS)
    wav = audio()
    # el video en partes, en paralelo, y después se pegan
    import multiprocessing as mp
    def hacer(p):
        a, b = NF * p // partes, NF * (p + 1) // partes
        out = f"{SALIDA}.p{p}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                               "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write(cuadro(n).tobytes())
        ff.stdin.close(); ff.wait()
        return out
    with mp.get_context("fork").Pool(partes) as pool:
        outs = pool.map(hacer, range(partes))
    lista = SALIDA + ".txt"
    open(lista, "w").write("".join(f"file '{os.path.abspath(o)}'\n" for o in outs))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SALIDA],
                   check=True)
    for o in outs + [lista, wav]:
        os.remove(o)
    print("OK", SALIDA, f"{TOTAL:.1f} s")
