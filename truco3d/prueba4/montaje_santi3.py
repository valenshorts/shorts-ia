"""Partido de a 4, a 30, estilo Santi (17/12, tercera vuelta): montaje a 60 fps sobre los renders de render_partido.py.

  python3 montaje_santi3.py <voces> <salida.mp4>             # todo
  SOLO=12.5,80 python3 montaje_santi3.py <voces> <salida>    # solo esos cuadros, a control/
  HOJA=1 python3 montaje_santi3.py <voces> <salida>          # un cuadro por segmento, a control/

Pedidos de Valentín del 17/12 21:39 (con 8 capturas del video de Santi y un recorte del reparto):
- Sin barra arriba. Arriba a la izquierda las cartas jugadas en 4 columnas, con el ícono de cada uno arriba; arriba a
  la derecha un anotador chico con palitos. A los costados, las cartas de cada pareja: Claude y Gemini a la izquierda,
  ChatGPT y Grok a la derecha, con el apodo arriba.
- Letra pixelada, limpia: "APODO - HABLA/PIENSA" chiquito con el nombre en su color y el texto blanco con borde negro.
  Lo que piensan va entre paréntesis. Nada de carteles grandes.
- Al que le toca, un recuadro y sus cartas encendidas; las de los demás, oscurecidas. La carta que gana la baza, con
  un recuadro y más brillo (no círculos). "primera mano", no "1ª baza".
- Tomas altas en diagonal (como la 7ª captura) para la mesa; primeros planos para lo que dicen.
- Reparto como el recorte: la cámara gira alrededor de la mesa mientras vuelan las cartas, y cada carta aparece en
  el panel de su dueño. 60 fps; las cartas que se tiran vuelan con perspectiva y suave.
- Sin música: de fondo, charla de vecinos lejos (hecha con nuestras propias voces, al revés y apagadas).
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(AQUI)
REPO = os.path.dirname(K)
sys.path.insert(0, AQUI)
from guion_partido import EV, P, EQUIPO
from render_partido import alta, giro, cu, cam_alta, mazo as mazo_de, GIRO_N, OUT as R6

VOCES, SALIDA = sys.argv[1], sys.argv[2]
CARTAS = os.path.join(K, "cartas")
FUENTES = os.path.join(AQUI, "fuentes")
W, H, FPS, SR = 1920, 1080, 60, 48000
COL = {"claude": (238, 122, 66), "gpt": (52, 206, 150), "gemini": (110, 156, 255), "grok": (200, 200, 210),
       "narrador": (255, 255, 255)}
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO", "gemini": "LA MEMORIOSA", "grok": "EL PICANTE",
         "narrador": "EL RELATOR"}
CORTO = {"claude": "CLAUDE", "gpt": "GPT", "gemini": "GEMINI", "grok": "GROK"}
EQUIPOS = {"A": ("claude", "gemini"), "B": ("gpt", "grok")}
NOM_EQ = {"A": "CLAUDE Y GEMINI", "B": "GPT Y GROK"}
ORDEN = ["claude", "gpt", "gemini", "grok"]
MANOS = {m["n"]: m for m in P["manos"]}
ORDINAL = {1: "PRIMERA", 2: "SEGUNDA", 3: "TERCERA"}

# ------------------------------------------------------------------ geometría y cámaras (las de escena4.py)
JUG = {"claude": (180, 1.32, .95), "gpt": (-90, 1.08, .66), "gemini": (0, 1.32, .95), "grok": (90, 1.08, .66)}
MESA_Z = 0.775
CW, CH = 0.24, 0.37
CAMS = {"ALTA": ((-2.15, -2.45, 3.35), (0.0, 0.08, 0.72), 27), "ALTA2": ((2.25, -2.35, 3.35), (0.0, 0.08, 0.72), 27)}

def Pw(k, r=None, z=0.0, lat=0.0):
    th = math.radians(JUG[k][0])
    r = JUG[k][1] if r is None else r
    return np.array([r * math.cos(th) - lat * math.sin(th), r * math.sin(th) + lat * math.cos(th), z])

class Cam:
    def __init__(self, nombre):
        loc, mira, lens = CAMS[nombre]
        self.loc = np.array(loc, float)
        f = np.array(mira, float) - self.loc
        self.fw = f / np.linalg.norm(f)
        r = np.cross(self.fw, [0, 0, 1.0]); self.rt = r / np.linalg.norm(r)
        self.up = np.cross(self.rt, self.fw)
        self.f = lens / 36 * W

    def __call__(self, p):
        d = np.asarray(p, float) - self.loc
        z = d @ self.fw
        return np.array([W / 2 + self.f * (d @ self.rt) / z, H / 2 - self.f * (d @ self.up) / z]), z

CAM = {n: Cam(n) for n in CAMS}

def lugar_jugada(k, i):
    return Pw(k, 0.3 + 0.075 * i, MESA_Z + 0.004 + 0.003 * i, 0.035 * (i - 1)), math.radians(JUG[k][0] - 90 + (i - 1) * 7)

def lugar_mano(k):
    return Pw(k, JUG[k][1] - 0.5, 0.87, 0.2)

def cabeza(k):
    return Pw(k, JUG[k][1], 1.98)

def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1.0, 0, 0], [0, c, -s], [0, s, c]])

# ------------------------------------------------------------------ utilidades
_fc = {}
def fuente(nombre, s):
    k = (nombre, s)
    if k not in _fc:
        archivo = {"silk": "Silkscreen-Regular.ttf", "silkb": "Silkscreen-Bold.ttf", "vt": "VT323-Regular.ttf"}[nombre]
        _fc[k] = ImageFont.truetype(os.path.join(FUENTES, archivo), s)
    return _fc[k]

def ease(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)

def ease_out(x):
    x = min(max(x, 0), 1)
    return 1 - (1 - x) ** 3

def salir(x):
    x = min(max(x, 0), 1)
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def texto_borde(d, xy, txt, f, fill, borde=3, sombra=True):
    x, y = xy
    if sombra:
        d.text((x + 2, y + 3), txt, font=f, fill=(0, 0, 0, 170), stroke_width=borde, stroke_fill=(0, 0, 0, 170))
    d.text((x, y), txt, font=f, fill=fill, stroke_width=borde, stroke_fill=(0, 0, 0, 255))

_cartas = {}
def carta(n, w):
    k = (n, w)
    if k not in _cartas:
        im = Image.open(f"{CARTAS}/{n}.png").convert("RGBA")
        h = int(round(w * 1.54))
        im = im.resize((w, h), Image.LANCZOS)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=max(3, w // 12), fill=255)
        im.putalpha(Image.fromarray(np.minimum(np.array(im.getchannel("A")), np.array(m))))
        _cartas[k] = im
    return _cartas[k]

_tono = {}
def tono(n, w, f):
    """La carta más oscura (f < 1) o más brillante (f > 1)."""
    k = (n, w, round(f, 2))
    if k not in _tono:
        a = np.array(carta(n, w)).astype(np.float32)
        if f >= 1:
            a[..., :3] = a[..., :3] + (255 - a[..., :3]) * (f - 1)
        else:
            a[..., :3] *= f
        _tono[k] = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    return _tono[k]

_img = {}
def foto(ruta):
    if ruta not in _img:
        if len(_img) > 60:
            _img.clear()
        if os.path.exists(ruta):
            im = Image.open(ruta).convert("RGB")
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
        else:
            im = Image.new("RGB", (W, H), (70, 70, 76))
            ImageDraw.Draw(im).text((60, 460), os.path.basename(ruta), font=fuente("silk", 40), fill=(220, 220, 220))
        _img[ruta] = im
    return _img[ruta]

def zoom(im, z, cx=0.5, cy=0.5, dx=0.0, dy=0.0):
    if abs(z - 1) < 1e-4 and not dx and not dy:
        return im.copy()
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2 + dx, 0), W - w)
    y0 = min(max(cy * H - h / 2 + dy, 0), H - h)
    return im.resize((W, H), Image.BICUBIC, box=(x0, y0, x0 + w, y0 + h))

def con_alfa(im, a):
    if a >= 0.999:
        return im
    ar = np.array(im); ar[..., 3] = (ar[..., 3] * max(0, a)).astype(np.uint8)
    return Image.fromarray(ar)

# ------------------------------------------------------------------ íconos (la cara de cada uno, del primer plano)
_ico = {}
def icono(k, s):
    if (k, s) not in _ico:
        im = foto(cu(k, "n", 0)).crop((585, 125, 1335, 875)).resize((s * 3, s * 3), Image.LANCZOS).convert("RGBA")
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).ellipse((4, 4, im.width - 5, im.height - 5), fill=255)
        im.putalpha(m)
        im = im.resize((s, s), Image.LANCZOS)
        out = Image.new("RGBA", (s + 6, s + 6), (0, 0, 0, 0))
        ImageDraw.Draw(out).ellipse((0, 0, s + 5, s + 5), fill=(255, 255, 255, 255))
        out.alpha_composite(im, (3, 3))
        _ico[(k, s)] = out
    return _ico[(k, s)]

def parlante(d, x, y, s=1.0, fill=(255, 255, 255, 255), t=0.0):
    """Ícono de parlante pixelado (habla), con ondas que laten."""
    p = lambda a, b: (x + a * s, y + b * s)
    d.rectangle((*p(0, 6), *p(6, 14)), fill=fill)
    d.polygon([p(6, 6), p(13, 0), p(13, 20), p(6, 14)], fill=fill)
    for j, r in enumerate((6, 11)):
        if (int(t * 6) + j) % 3 != 2:
            d.arc((*p(16 - r, 10 - r), *p(16 + r, 10 + r)), -45, 45, fill=fill, width=max(2, int(3 * s)))

# ------------------------------------------------------------------ voces
tiempos = json.load(open(f"{VOCES}/tiempos.json")) if os.path.exists(f"{VOCES}/tiempos.json") else {}

def dur(e):
    t = tiempos.get(str(e["i"]))
    if t:
        return t["dur"]
    return 0.35 + 0.32 * len(e["texto"].split()) + 0.15 * e["texto"].count(",")

def leer_voz(i, carpeta=None):
    ruta = f"{carpeta or VOCES}/{int(i):02d}.wav"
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

# ------------------------------------------------------------------ plan: segmentos con el estado de la mesa
TRUCOS = ("TRUCO", "QUIERO RETRUCO", "QUIERO VALE CUATRO")
NIVEL = {"TRUCO": "TRUCO", "QUIERO RETRUCO": "RETRUCO", "QUIERO VALE CUATRO": "VALE CUATRO"}
D_REPARTO = GIRO_N / 12 + 0.25          # el giro se renderizó a 12 cuadros por segundo

def cara_de(e):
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
est = 0
st = {}

def siguiente(i0):
    """Quién tiene que actuar después del evento i0: responde a un canto o tira una carta."""
    for e in EV[i0 + 1:]:
        if e.get("mano") != EV[i0].get("mano") or e["tipo"] in ("puntos", "cierre"):
            return None
        if st.get("pend") and (e.get("respuesta") or e.get("canto")):
            return e["quien"]
        if "tira" in e:
            return e["quien"]
    return None

for i, e in enumerate(EV):
    tp = e["tipo"]
    s = dict(e, idx=i, t0=t, pts=dict(pts), mano_n=mano, est=est)
    if tp == "reparto":
        mano = e["mano"]; est = 0
        st = dict(pend=None, juego="", noq="", env=[], env_q=None)
        s.update(mano_n=mano, est=0, d=D_REPARTO)
    elif tp == "tira":
        s.update(d=1.0, t_tiro=t + 0.08, d_vuelo=0.5)
    elif tp in ("linea", "narra"):
        dv = dur(e)
        pre = 0.12
        if "tira" in e:
            s.update(t_tiro=t + 0.08, d_vuelo=0.5, plano="alta")
            s["d"] = max(1.0, pre + dv + 0.35)
        elif tp == "narra" or (e.get("intro") and e.get("plano")):
            s["plano"] = "intro" if e.get("intro") else "alta"
            s["d"] = pre + dv + 0.45
        elif e.get("piensa"):
            s["plano"] = "alta"
            s["d"] = pre + dv + 0.45
        else:
            s["plano"] = "cu"
            s["d"] = pre + dv + 0.3
        if e.get("rotulo"):
            s["d"] = max(s["d"], 2.4)
        s["voz0"] = t + pre
        s["dv"] = dv
    elif tp == "baza":
        s["d"] = 1.1
    elif tp == "tanto_gana":
        s["d"] = 1.3
    elif tp == "puntos":
        s["d"] = 1.5
        s["pts_nuevos"] = dict(e["marcador"])
        # por qué
        if e["por"] == "envido":
            c = st["env"][-1] if st["env"] else "ENVIDO"
            s["motivo"] = (c if st["env_q"] else c + " NO QUERIDO")
        elif st["noq"]:
            s["motivo"] = NIVEL[st["noq"]] + " NO QUERIDO"
        elif st["juego"]:
            s["motivo"] = st["juego"]
        else:
            s["motivo"] = "LA MANO"
    elif tp == "cierre":
        s["d"] = 3.2
    # estado de cantos
    c = None if e.get("respuesta") else e.get("canto")
    if c:
        if c.startswith("QUIERO "):          # "quiero retruco" acepta lo anterior
            st["juego"] = {"QUIERO RETRUCO": "TRUCO", "QUIERO VALE CUATRO": "RETRUCO"}[c]
        if "ENVIDO" in c:
            st["env"].append(c)
        st["pend"] = c
    if e.get("respuesta"):
        p_ = st.get("pend")
        if p_ in TRUCOS:
            if e["respuesta"] == "quiero":
                st["juego"] = NIVEL[p_]
            else:
                st["noq"] = p_
        elif p_ and "ENVIDO" in p_:
            st["env_q"] = e["respuesta"] == "quiero"
        st["pend"] = None
    s["turno"] = siguiente(i) if mano else None
    s["d"] = round(s["d"] * FPS) / FPS
    s["t1"] = t + s["d"]
    if "tira" in e:
        s["est1"] = est + 1
        est += 1
    if tp == "puntos":
        pts = dict(e["marcador"])
    SEGS.append(s)
    t = s["t1"]
TOTAL = t

TIRADAS = {}
for s in SEGS:
    if "tira" in s:
        TIRADAS.setdefault(s["mano_n"], []).append((s["quien"], s["tira"]))
BAZAS = {}
for s in SEGS:
    if s["tipo"] == "baza":
        BAZAS.setdefault(s["mano_n"], []).append(s)

def jugadas_en(s, t):
    n = s["est"]
    if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"]:
        n += 1
    return TIRADAS.get(s["mano_n"], [])[:n]

def en_mano(s, t):
    """Lo que ya salió de cada mano (la carta deja el panel cuando la tira, no cuando cae)."""
    n = s["est"] + (1 if "tira" in s and t >= s["t_tiro"] else 0)
    return {c for _, c in TIRADAS.get(s["mano_n"], [])[:n]}

# ------------------------------------------------------------------ envolventes para la boca y palabras
ENV = {}
for s in SEGS:
    if "i" in s:
        v = leer_voz(s["i"])
        if v is not None:
            paso = SR // 24
            n = len(v) // paso
            rms = np.sqrt(np.mean(v[:n * paso].reshape(n, paso) ** 2, axis=1))
            ENV[s["i"]] = rms / (rms.max() + 1e-6)

def boca(s, t):
    rel = t - s["voz0"]
    if rel < 0 or s.get("piensa"):
        return 0
    env = ENV.get(s["i"])
    if env is not None:
        k = int(rel * 24)
        return int(k < len(env) and env[k] > 0.22)
    return int(rel < s["dv"] and (int(rel * 24) // 3) % 3 != 2)

def palabras_vistas(s, t, n):
    rel = t - s["voz0"]
    if rel < 0:
        return 0
    ws = tiempos.get(str(s["i"]), {}).get("palabras")
    if ws and len(ws) == n:
        return sum(1 for w in ws if w[0] <= rel + 0.05)
    return min(n, int(rel / max(0.2, s["dv"] / n)) + 1)

def habla_de(s, t):
    if "i" in s and s["quien"] != "narrador" and s["voz0"] - 0.05 <= t <= s["t1"] - 0.05:
        return "PIENSA" if s.get("piensa") else "CANTA" if (s.get("canto") and not s.get("respuesta")) else "HABLA"
    return None

def activo_de(s, t):
    """El que juega ahora: el que habla o tira; si no, al que le toca."""
    if s["tipo"] in ("linea", "tira") and s["quien"] in COL and s["quien"] != "narrador":
        return s["quien"]
    return s.get("turno")

# ------------------------------------------------------------------ HUD: paneles de cada pareja
CP = 100                     # ancho de las cartas de los paneles
PANEL = {"claude": ("izq", 0), "gemini": ("izq", 1), "gpt": ("der", 0), "grok": ("der", 1)}

def caja_panel(k):
    lado, fila = PANEL[k]
    w = 3 * CP + 2 * 8
    x0 = 26 if lado == "izq" else W - 26 - w
    y0 = 452 + fila * 238
    return x0, y0, w

def panel(lz, k, s, t, quedan, act, hab, pop=None):
    """Apodo con el ícono y las cartas que le quedan, boca arriba."""
    d = ImageDraw.Draw(lz)
    x0, y0, w = caja_panel(k)
    lado = PANEL[k][0]
    f = fuente("silkb", 22)
    lab = APODO[k]
    ico = icono(k, 40)
    tw = d.textlength(lab, font=f)
    if lado == "izq":
        xi, xt = x0, x0 + ico.width + 10
    else:
        xi, xt = x0 + w - ico.width, x0 + w - ico.width - 10 - tw
    yc = y0 + 54
    hc = int(round(CP * 1.54))
    if act == k:      # recuadro de turno: cuadrado, del color del jugador, que late apenas
        pul = 0.5 + 0.5 * math.sin(t * 6)
        pad = 9
        bx = (x0 - pad, y0 - pad, x0 + w + pad, yc + hc + pad)
        capa = Image.new("RGBA", (bx[2] - bx[0] + 30, bx[3] - bx[1] + 30), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rectangle((15, 15, capa.width - 16, capa.height - 16), outline=COL[k] + (int(110 + 60 * pul),), width=10)
        lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(6)), (bx[0] - 15, bx[1] - 15))
        d.rectangle(bx, fill=(0, 0, 0, 90))
        d.rectangle(bx, outline=COL[k] + (255,), width=4)
    lz.alpha_composite(ico, (int(xi), int(y0)))
    texto_borde(d, (xt, y0 + 9), lab, f, COL[k] + (255,), borde=2)
    if hab and hab != "PIENSA":
        xp = xt + tw + 12 if lado == "izq" else xt - 36
        parlante(d, xp, y0 + 11, 1.0, (255, 255, 255, 255), t)
    oscuro = act is not None and act != k
    m = MANOS[s["mano_n"]]
    cartas = [c for c in m["cartas"][k] if c in quedan]
    for i, c in enumerate(cartas):
        xx = x0 + i * (CP + 8) if lado == "izq" else x0 + w - (len(cartas) - i) * (CP + 8) + 8
        im = tono(c, CP, 0.3) if oscuro else carta(c, CP)
        if pop and c in pop:
            u = pop[c]
            sc = 0.6 + 0.4 * salir(u)
            im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
            im2 = con_alfa(im2, ease(u / 0.4))
            lz.alpha_composite(im2, (int(xx + (im.width - im2.width) / 2), int(yc + (im.height - im2.height) / 2)))
        else:
            lz.alpha_composite(im, (int(xx), int(yc)))

# ------------------------------------------------------------------ HUD: cartas jugadas arriba a la izquierda
CJ = 84
def jugadas_hud(lz, s, t, jug, baza_viva=None):
    d = ImageDraw.Draw(lz)
    n = s["mano_n"]
    bz = BAZAS.get(n, [])
    hechas = [b for b in bz if b["t0"] <= t]           # bazas ya resueltas
    x0, y0 = 22, 16
    for j, k in enumerate(ORDEN):
        cx = x0 + j * (CJ + 18)
        ico = icono(k, 34)
        lz.alpha_composite(ico, (int(cx + CJ / 2 - ico.width / 2), y0))
    por = {k: [] for k in ORDEN}
    for idx, (q, c) in enumerate(jug):
        por[q].append((idx // 4, c))
    for j, k in enumerate(ORDEN):
        cx = x0 + j * (CJ + 18)
        for b, c in por[k]:
            y = y0 + 50 + b * 46
            res = hechas[b] if b < len(hechas) else None
            gano = res is not None and res["gana"] != "parda" and res["jugador"] == k
            # la carta que ganó una baza ya cerrada: recuadro y brillo; el resto de esa baza, apagado
            if res is None:
                im = carta(c, CJ)
            elif gano:
                vivo = res is baza_viva
                im = tono(c, CJ, 1.12 if vivo else 1.0)
            else:
                im = tono(c, CJ, 0.5)
            lz.alpha_composite(im, (int(cx), int(y)))
            if gano:
                vivo = res is baza_viva
                pul = 0.5 + 0.5 * math.sin((t - res["t0"]) * 10) if vivo else 0
                hc = im.height
                pad = 3
                if vivo:
                    capa = Image.new("RGBA", (CJ + 40, hc + 40), (0, 0, 0, 0))
                    ImageDraw.Draw(capa).rectangle((14, 14, CJ + 25, hc + 25), outline=(255, 236, 140, int(150 + 80 * pul)),
                                                   width=8)
                    lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(5)), (int(cx - 20), int(y - 20)))
                d.rectangle((cx - pad, y - pad, cx + CJ + pad - 1, y + hc + pad - 1), outline=(255, 236, 140, 255), width=4)

# ------------------------------------------------------------------ HUD: anotador arriba a la derecha
AW, AH = 214, 392
AX, AY = W - 24 - AW, 16
_anot_base = None
def anotador(lz, p, p_ant=None, u=1.0):
    """Anotador de papel con palitos (de a 5, en cuadraditos), malas arriba y buenas abajo, y los totales."""
    global _anot_base
    if _anot_base is None:
        rng = np.random.default_rng(7)
        base = np.full((AH, AW, 3), (244, 238, 222), np.float32) + rng.normal(0, 3, (AH, AW, 1))
        im = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert("RGBA")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, AW - 1, AH - 1), outline=(40, 40, 46), width=3)
        tinta = (40, 44, 56)
        for i, eq in enumerate("AB"):
            cx = AW / 4 + i * AW / 2
            for j, q in enumerate(EQUIPOS[eq]):
                ic = icono(q, 26)
                im.alpha_composite(ic, (int(cx - ic.width + (j * ic.width) - 2 + j * 4), 10))
        d.line((AW / 2, 50, AW / 2, AH - 44), fill=tinta, width=3)
        d.line((10, 48, AW - 10, 48), fill=tinta, width=3)
        d.line((16, 48 + 3 * 44 + 10, AW - 16, 48 + 3 * 44 + 10), fill=tinta, width=2)
        d.line((10, AH - 42, AW - 10, AH - 42), fill=tinta, width=2)
        _anot_base = im
    im = _anot_base.copy()
    d = ImageDraw.Draw(im)
    tinta = (34, 36, 48, 255)
    rj = np.random.default_rng(3)
    def palitos(cx, cy, n, nuevos_desde, u):
        sz = 28
        x0, y0 = cx - sz / 2, cy - sz / 2
        lados = [((x0, y0), (x0, y0 + sz)), ((x0, y0), (x0 + sz, y0)), ((x0 + sz, y0), (x0 + sz, y0 + sz)),
                 ((x0, y0 + sz), (x0 + sz, y0 + sz)), ((x0, y0), (x0 + sz, y0 + sz))]
        for j in range(n):
            a, b = lados[j]
            jit = rj.normal(0, 0.9, 4)
            if j >= nuevos_desde:       # los palitos nuevos se dibujan de a uno
                k = (j - nuevos_desde)
                v = min(max(u * 6 - k * 0.6, 0), 1)
                if v <= 0:
                    continue
                b = (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)
            d.line((a[0] + jit[0], a[1] + jit[1], b[0] + jit[2], b[1] + jit[3]), fill=tinta, width=4)
    for i, eq in enumerate("AB"):
        cx = AW / 4 + i * AW / 2
        antes = (p_ant or p)[eq]
        for g in range(6):
            nn = min(5, max(0, p[eq] - 5 * g))
            na = min(5, max(0, antes - 5 * g))
            if nn:
                palitos(cx, 48 + 26 + g * 44 + (12 if g >= 3 else 0), nn, na if p_ant else 5, u)
        num = str(p[eq])
        f = fuente("vt", 40)
        tw = d.textlength(num, font=f)
        d.text((cx - tw / 2, AH - 42), num, font=f, fill=(30, 30, 36))
    # sombra suave y adentro
    sh = Image.new("RGBA", (AW + 40, AH + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((20, 22, AW + 20, AH + 22), fill=(0, 0, 0, 110))
    lz.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (AX - 20, AY - 20))
    lz.alpha_composite(im, (AX, AY))

def aviso(lz, lineas, rel, dur_s, x=None, y=AY + AH + 16, der=True):
    """Texto chico pixelado (baza, envido, puntos), sin cartel: blanco con borde negro."""
    a = ease(rel / 0.15) * (1 - ease((rel - dur_s + 0.18) / 0.18))
    if a <= 0:
        return
    d = ImageDraw.Draw(lz)
    yy = y
    for txt, col, z in lineas:
        f = fuente("silkb", z)
        tw = d.textlength(txt, font=f)
        xx = (W - 26 - tw) if der and x is None else (x if x is not None else 26)
        dy = int(8 * (1 - ease_out(rel / 0.25)))
        texto_borde(d, (xx, yy + dy), txt, f, col + (int(255 * a),), borde=3)
        yy += int(z * 1.35)

# ------------------------------------------------------------------ subtítulos pixelados
def lineas_texto(d, palabras, f, ancho):
    out, cur = [], []
    for p in palabras:
        if cur and d.textlength(" ".join(cur + [p]), font=f) > ancho:
            out.append(cur); cur = []
        cur.append(p)
    if cur:
        out.append(cur)
    return out

def subt(lz, s, t, etiqueta=True, y1=1052):
    """'APODO - HABLA' chiquito (nombre en su color) y el texto que se escribe al ritmo de la voz."""
    q = s["quien"]
    texto = s["texto"]
    if s.get("piensa"):
        texto = f"({texto})"
    canto = s.get("canto") and not s.get("respuesta")
    pal = texto.split()
    d = ImageDraw.Draw(lz)
    f = fuente("vt", 62 if canto else 50)
    lns = lineas_texto(d, pal, f, 1160)
    vis = palabras_vistas(s, t, len(pal))
    idx, k0 = [], 0
    for ln in lns:
        idx.append((k0, ln)); k0 += len(ln)
    act = max(0, vis - 1)
    li = next((j for j, (k0, ln) in enumerate(idx) if k0 <= act < k0 + len(ln)), len(idx) - 1)
    ini = min(max(0, li - li % 2), max(0, len(idx) - 2))
    mostrar = idx[ini:ini + 2]
    paso = int(f.size * 0.92)
    y0 = y1 - paso * len(mostrar)
    a = ease((t - s["t0"]) / 0.12)
    if etiqueta and q != "narrador":
        verbo = habla_de(s, t) or ("PIENSA" if s.get("piensa") else "HABLA")
        fl = fuente("silkb", 20)
        lab1, lab2 = APODO[q], f" - {verbo}"
        tw = d.textlength(lab1 + lab2, font=fl)
        xl, yl = W / 2 - tw / 2, y0 - 30
        texto_borde(d, (xl, yl), lab1, fl, COL[q] + (int(255 * a),), borde=2)
        texto_borde(d, (xl + d.textlength(lab1, font=fl), yl), lab2, fl, (255, 255, 255, int(255 * a)), borde=2)
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        frase = " ".join(ln[:n])
        x = W / 2 - d.textlength(" ".join(ln), font=f) / 2
        texto_borde(d, (x, y0 + j * paso), frase, f, (255, 255, 255, int(255 * a)), borde=4)

# ------------------------------------------------------------------ cartas que vuelan, con perspectiva
def _coefs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))

def carta_3d(lz, cam, centro, R, nombre):
    """Dibuja una carta (CW x CH) con centro y rotación R en el mundo, proyectada con la cámara."""
    loc = np.array([[-CW / 2, -CH / 2, 0], [CW / 2, -CH / 2, 0], [CW / 2, CH / 2, 0], [-CW / 2, CH / 2, 0]])
    pts = [cam(centro + R @ p)[0] for p in loc]
    normal = R @ np.array([0, 0, 1.0])
    de_frente = (cam.loc - centro) @ normal > 0
    im = carta("dorso" if (nombre == "dorso" or not de_frente) else nombre, 160)
    if not de_frente:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0, y0 = int(min(xs)) - 2, int(min(ys)) - 2
    x1, y1 = int(max(xs)) + 3, int(max(ys)) + 3
    if x1 - x0 < 2 or y1 - y0 < 2 or x1 < 0 or y1 < 0 or x0 > W or y0 > H:
        return
    src = [(0, im.height), (im.width, im.height), (im.width, 0), (0, 0)]       # abajo-izq, abajo-der, arriba...
    dst = [(p[0] - x0, p[1] - y0) for p in pts]
    try:
        c = _coefs(dst, src)
    except np.linalg.LinAlgError:
        return
    out = im.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, tuple(c), Image.BICUBIC)
    sh = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sh.putalpha(out.getchannel("A").point(lambda v: v * 0.35))
    lz.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (x0 + 10, y0 + 14))
    lz.alpha_composite(out, (x0, y0))

def vuelo_carta(lz, cam, s, t, mz=(1.0, 0.5, 0.5)):
    """La carta sale de la mano del jugador, gira en el aire y cae boca arriba en su lugar."""
    u = (t - s["t_tiro"]) / s["d_vuelo"]
    if not (0 <= u < 1):
        return
    k = s["quien"]
    i = len([1 for q, _ in TIRADAS[s["mano_n"]][:s["est"]] if q == k])
    dest, yaw = lugar_jugada(k, i)
    ini = lugar_mano(k)
    e = 1 - (1 - u) ** 2.2                       # sale rápido y frena al caer
    pos = ini + (dest - ini) * e + np.array([0, 0, 0.32 * math.sin(math.pi * min(1, u * 1.05))])
    th = math.radians(JUG[k][0])
    pitch = math.radians(72) * (1 - e) + math.pi * (1 - min(1, u * 1.6)) * 0     # de parada a acostada
    R = rot_z(yaw + math.radians(150) * (1 - e) ** 1.5) @ rot_x(-pitch)
    # mientras está en el aire muestra el dorso hasta la mitad y después la cara
    nombre = s["tira"]
    if u < 0.45:
        R = R @ rot_x(math.pi * (1 - u / 0.45))
    carta_3d(lz, _cam_zoom(cam, mz), pos, R, nombre)

class _CamZ:
    """La cámara con el zoom/encuadre del cuadro aplicado (para dibujar encima de la toma ya recortada)."""
    def __init__(self, cam, z, x0, y0):
        self.cam, self.z, self.x0, self.y0, self.loc = cam, z, x0, y0, cam.loc

    def __call__(self, p):
        q, d = self.cam(p)
        return np.array([(q[0] - self.x0) * self.z, (q[1] - self.y0) * self.z]), d

def _cam_zoom(cam, mz):
    z, cx, cy = mz
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return _CamZ(cam, z, x0, y0)

# ------------------------------------------------------------------ giro del reparto: 36 cuadros llevados a 60 fps
def giro_dir(n):
    return f"{R6}/gi_m{n}"

def preparar_giros():
    for n in MANOS:
        dst = giro_dir(n)
        if os.path.exists(f"{dst}/listo"):
            continue
        if not all(os.path.exists(giro(n, f)) for f in range(GIRO_N)):
            continue
        os.makedirs(dst, exist_ok=True)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", f"{R6}/g_m{n}_%02d.png",
                        "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                               "scale=1920:1080:flags=lanczos",
                        "-q:v", "2", f"{dst}/f%04d.jpg"], check=True)
        open(f"{dst}/listo", "w").write("ok")

def cuadro_giro(n, tl):
    dst = giro_dir(n)
    if os.path.exists(f"{dst}/listo"):
        nf = len([f for f in os.listdir(dst) if f.endswith(".jpg")])
        k = min(nf, max(1, int(tl * 60) + 1))
        return foto(f"{dst}/f{k:04d}.jpg")
    # sin el giro hecho: el cuadro renderizado más cercano, o la toma alta
    f = min(GIRO_N - 1, int(tl * 12))
    if os.path.exists(giro(n, f)):
        return foto(giro(n, f))
    return foto(alta(n, 0))

def llegada_reparto(n):
    """Cuándo cae cada carta en el giro (para que aparezca en el panel de su dueño)."""
    m = MANOS[n]
    i0 = ORDEN.index(m["mano"])
    out = {}
    for j in range(12):
        k = ORDEN[(i0 + j % 4) % 4]
        idx = j // 4
        rt = (j + 1.5) / 13
        f = 3 + (GIRO_N - 8) * rt
        out[m["cartas"][k][idx]] = (k, f / 12)
    return out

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

def hud(lz, s, t, pts, p_ant=None, u=1.0, pop=None, quedan=None, jug=None, baza_viva=None):
    hab = habla_de(s, t)
    act = activo_de(s, t)
    jug = jugadas_en(s, t) if jug is None else jug
    if quedan is None:
        fuera = en_mano(s, t)
        quedan = {c for k in ORDEN for c in MANOS[s["mano_n"]]["cartas"][k] if c not in fuera}
    jugadas_hud(lz, s, t, jug, baza_viva)
    anotador(lz, pts, p_ant, u)
    for k in ORDEN:
        panel(lz, k, s, t, quedan, act, hab if s["quien"] == k else None, pop)

def toma_alta(s, t, tl, D):
    """La toma alta de la mano, con el estado de la mesa; empuja despacio (o hacia el que piensa)."""
    n = s["mano_n"]
    est = s["est"] + (1 if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"] else 0)
    cam = CAM[cam_alta(n)]
    base = foto(alta(n, est))
    if s.get("piensa"):
        (hx, hy), _ = cam(Pw(s["quien"], None, 1.3))
        u = ease(tl / max(D, 0.5))
        z = 1.0 + 0.16 * u
        cx = 0.5 + (hx / W - 0.5) * u * 0.9
        cy = 0.5 + (hy / H - 0.5) * u * 0.9
    else:
        z, cx, cy = 1.0 + 0.012 * math.sin(t * 0.35) + 0.012, 0.5, 0.5
    return zoom(base, z, cx, cy).convert("RGBA"), cam, (z, cx, cy)

def parlante_cabeza(lz, cam, mz, k, t):
    (x, y), _ = _cam_zoom(cam, mz)(cabeza(k))
    d = ImageDraw.Draw(lz)
    sc = 2.2
    capa = Image.new("RGBA", (90, 70), (0, 0, 0, 0))
    dc = ImageDraw.Draw(capa)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
        parlante(dc, 14 + dx, 13 + dy, sc, (0, 0, 0, 255), t)
    parlante(dc, 14, 13, sc, (255, 255, 255, 255), t)
    lz.alpha_composite(capa, (int(x - 45), int(y - 60)))

def cuadro(nf):
    t = nf / FPS
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    s = seg_en(t)
    tl = t - s["t0"]
    D = s["t1"] - s["t0"]
    tp = s["tipo"]
    p_ant, u_p = None, 1.0
    pts = s["pts"]
    if s.get("pts_nuevos"):
        pts, p_ant, u_p = s["pts_nuevos"], s["pts"], ease((tl - 0.15) / 0.9)
    if tp == "cierre":
        return cierre(s, t, ov)
    if s.get("intro"):
        return intro(s, t, tl, D, ov)
    n = s["mano_n"]
    if tp == "reparto":
        lz = cuadro_giro(n, tl).copy().convert("RGBA")
        lleg = llegada_reparto(n)
        pop = {c: (tl - ta) / 0.35 for c, (k, ta) in lleg.items() if 0 <= tl - ta < 0.35}
        quedan = {c for c, (k, ta) in lleg.items() if tl >= ta}
        hud(ov, dict(s, turno=None), t, pts, pop=pop, quedan=quedan, jug=[])
        aviso(ov, [(f"MANO {n}  -  REPARTE {CORTO[MANOS[n]['reparte']]}", (255, 255, 255), 22)], tl, D)
        return fin(lz, t, ov)
    plano = s.get("plano", "alta")
    if tp == "linea" and plano == "cu":
        q = s["quien"]
        cara = cara_de(s)
        b = boca(s, t)
        key = ((cara, 0) if not b else ("n", 1)) if cara in ("sonrisa", "sorpresa", "piensa") else (cara, b)
        base = foto(cu(q, *key))
        z = 1.02 + 0.03 * tl / D
        dx, flash = 0, False
        if s.get("canto") and not s.get("respuesta"):
            z += 0.09 * max(0, 1 - tl / 0.22)
            flash = tl < 3 / FPS
            if tl < 0.3:
                dx = 12 * math.sin(tl * 90) * (1 - tl / 0.3)
        lz = zoom(base, z, dx=dx).convert("RGBA")
        if flash:
            lz.alpha_composite(Image.new("RGBA", lz.size, (255, 255, 255, 60)))
        hud(ov, s, t, pts)
        subt(ov, s, t)
        return fin(lz, t, ov)
    # toma alta
    lz, cam, mz = toma_alta(s, t, tl, D)
    if "tira" in s:
        vuelo_carta(lz, cam, s, t, mz)
    hab = habla_de(s, t)
    if hab and s["quien"] in JUG and not s.get("piensa"):
        parlante_cabeza(lz, cam, mz, s["quien"], t)
    viva = s if tp == "baza" else None
    hud(ov, s, t, pts, p_ant, u_p, baza_viva=viva)
    if tp == "baza":
        if s["gana"] == "parda":
            aviso(ov, [(f"{ORDINAL[s['n']]} MANO: PARDA", (255, 236, 140), 26)], tl, D, x=26, y=300, der=False)
        else:
            g = s["jugador"]
            aviso(ov, [(f"{ORDINAL[s['n']]} MANO:", (255, 255, 255), 22), (f"{NOM_EQ[s['gana']]}", COL[g], 26)],
                  tl, D, x=26, y=300, der=False)
    elif tp == "tanto_gana":
        q = s["quien"]
        aviso(ov, [("ENVIDO PARA", (255, 255, 255), 22), (f"{CORTO[q]} CON {s['tanto']}", COL[q], 26)], tl, D)
    elif tp == "puntos":
        eq = s["eq"]
        suma = s["pts_nuevos"][eq] - s["pts"][eq]
        col = COL[EQUIPOS[eq][0]]
        aviso(ov, [(s["motivo"], (255, 255, 255), 22), (f"+{suma} {NOM_EQ[eq]}", col, 26)], tl, D)
    if tp in ("linea", "narra"):
        subt(ov, s, t, etiqueta=tp == "linea")
    return fin(lz, t, ov)

def intro(s, t, tl, D, ov):
    if s.get("rotulo"):
        q = s["quien"]
        base = foto(cu(q, "n", boca(s, t)))
        lz = zoom(base, 1.03 + 0.04 * tl / D).convert("RGBA")
        rotulo(lz, s, t)
        subt(ov, s, t, etiqueta=False)
        return fin(lz, t, ov)
    base = cuadro_giro(1, 0)
    lz = zoom(base, 1.0 + 0.05 * tl / D).convert("RGBA")
    anotador(ov, {"A": 0, "B": 0})
    subt(ov, s, t, etiqueta=False)
    return fin(lz, t, ov)

def rotulo(lz, s, t):
    q, l2, l1 = s["rotulo"]
    rel = t - s["t0"]
    a = ease((rel - 0.15) / 0.3) * (1 - ease((rel - (s["t1"] - s["t0"]) + 0.3) / 0.25))
    if a <= 0:
        return
    capa = Image.new("RGBA", lz.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    x, y = 110 - 60 * (1 - ease(a)), 600
    ico = icono(q, 96)
    capa.alpha_composite(ico, (int(x), int(y)))
    texto_borde(d, (x + 120, y - 6), l1, fuente("silkb", 64), COL[q] + (255,), borde=4)
    texto_borde(d, (x + 124, y + 70), l2, fuente("silkb", 30), (255, 255, 255, 255), borde=3)
    eq = EQUIPO[q]
    texto_borde(d, (x + 124, y + 114), "PAREJA: " + NOM_EQ[eq], fuente("silk", 24), (230, 230, 235, 255), borde=3)
    lz.alpha_composite(con_alfa(capa, a))

def cierre(s, t, ov):
    tl = t - s["t0"]
    g = EQUIPOS[P["ganador"]]
    lz = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    for j, q in enumerate(g):
        c = foto(cu(q, "sonrisa", 0)).crop((480, 0, 1440, 1080)).convert("RGBA")
        salto = int(-26 * abs(math.sin(tl * 5))) if tl < 1.8 else 0
        lz.alpha_composite(c, (j * 960, salto + 15))
    ImageDraw.Draw(lz).rectangle((957, 0, 963, H), fill=(15, 15, 18))
    d = ImageDraw.Draw(ov)
    k = ease(tl / 0.25)
    f = fuente("silkb", 78)
    txt = f"GANAN {NOM_EQ[P['ganador']]}"
    texto_borde(d, (W / 2 - d.textlength(txt, font=f) / 2, 90), txt, f, (255, 255, 255, int(255 * k)), borde=6)
    fin_ = P["final"]
    txt = f"{fin_[P['ganador']]} A {min(fin_.values())}"
    f = fuente("silkb", 56)
    texto_borde(d, (W / 2 - d.textlength(txt, font=f) / 2, 196), txt, f, (255, 236, 140, int(255 * k)), borde=5)
    txt = "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"
    f = fuente("silk", 22)
    texto_borde(d, (W / 2 - d.textlength(txt, font=f) / 2, 1022), txt, f, (230, 230, 235, 255), borde=3)
    return fin(lz, t, ov)

def fin(lz, t, ov=None):
    if ov is not None:
        lz.alpha_composite(ov)
    if t < 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.4)))))
    if t > TOTAL - 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * min(1, (t - TOTAL + 0.4) / 0.4)))))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio (estéreo)
def pb(x, k):
    c = np.cumsum(np.insert(x, 0, 0)); y = (c[k:] - c[:-k]) / k
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)

def murmullo(N, semilla):
    """Charla de vecinos lejos: muchas voces nuestras de videos anteriores, al revés, con otra altura, apagadas y
    con eco. Se oye gente hablando, pero no se entiende ninguna palabra."""
    rng = np.random.default_rng(semilla)
    carpetas = [os.path.join(REPO, "demo", "truco", c, "voces") for c in ("prueba5_partido", "prueba4_2v2", "partido5")]
    clips = []
    for c in carpetas:
        if os.path.isdir(c):
            for f in sorted(os.listdir(c)):
                if f.endswith(".wav"):
                    clips.append(os.path.join(c, f))
    out = np.zeros(N, np.float32)
    if not clips:
        return out
    cache = {}
    for voz in range(9):
        tt = rng.uniform(0, 3)
        tono_ = rng.uniform(0.82, 1.12)
        vol = rng.uniform(0.5, 1.0)
        while tt * SR < N:
            ruta = clips[rng.integers(len(clips))]
            if ruta not in cache:
                with wave.open(ruta) as w:
                    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
                    if w.getnchannels() == 2:
                        a = a.reshape(-1, 2).mean(axis=1)
                    sr = w.getframerate()
                cache[ruta] = (a, sr)
            a, sr = cache[ruta]
            a = a[::-1]
            m = int(len(a) * SR / sr / tono_)
            a = np.interp(np.arange(m) * (len(a) - 1) / max(1, m - 1), np.arange(len(a)), a).astype(np.float32)
            a = a / (np.sqrt(np.mean(a ** 2)) + 1e-6) * 0.1 * vol
            i0 = int(tt * SR); i1 = min(N, i0 + len(a))
            out[i0:i1] += a[:i1 - i0]
            tt += len(a) / SR + rng.uniform(0.2, 2.5)
    out = pb(pb(out, 14), 10)                      # apagado, como de lejos
    rev = np.zeros_like(out)                       # eco de patio
    for dl, g in ((0.031, 0.5), (0.053, 0.4), (0.087, 0.32), (0.131, 0.25), (0.197, 0.18)):
        k = int(dl * SR)
        rev[k:] += out[:-k] * g
    out = out * 0.6 + pb(rev, 6)
    return out

def audio():
    N = int((TOTAL + 0.5) * SR)
    voz, pista = np.zeros(N, np.float32), np.zeros(N, np.float32)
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
            mezclar(pista, roce * 0.22, s["t_tiro"])
            mezclar(pista, carta_s * 0.6, s["t_tiro"] + s["d_vuelo"] - 0.03)
        if s["tipo"] == "reparto":
            for c, (k, ta) in llegada_reparto(s["mano_n"]).items():
                mezclar(pista, carta_s * 0.22, s["t0"] + ta - 0.04)
        if s.get("canto") and not s.get("respuesta"):
            mezclar(pista, golpe * 0.35, s["voz0"] - 0.05)
    pista += voz
    # fondo: charla de vecinos, un poco distinta a cada lado; baja un poco cuando hablan
    env = pb(np.abs(voz), int(0.08 * SR))
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6) if (env > 1e-4).any() else env
    duck = pb(1 - 0.45 * np.clip(env * 1.5, 0, 1), int(0.25 * SR))
    L, R = murmullo(N, 11), murmullo(N, 23)
    for x in (L, R):
        x *= 0.035 / (np.sqrt(np.mean(x ** 2)) + 1e-6)
    est = np.stack([pista + L * duck, pista + R * duck], axis=1)
    est *= np.clip((TOTAL - np.arange(N) / SR) / 0.4, 0, 1)[:, None]
    est *= np.clip(np.arange(N) / SR / 0.4, 0, 1)[:, None]
    est = est / (np.abs(est).max() + 1e-6) * 0.89
    wav = SALIDA + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((est[:int(TOTAL * SR)] * 32767).astype(np.int16).tobytes())
    return wav

# ------------------------------------------------------------------ salida
if __name__ == "__main__":
    CTRL = os.path.join(os.path.dirname(os.path.abspath(SALIDA)), "control")
    os.makedirs(CTRL, exist_ok=True)
    print(f"{TOTAL:.1f} s, {len(SEGS)} segmentos", flush=True)
    preparar_giros()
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
    if os.environ.get("SOLO_AUDIO"):
        print(audio()); sys.exit()
    partes = int(os.environ.get("PARTES", "4"))
    NF = int(TOTAL * FPS)
    wav = audio()
    import multiprocessing as mp
    def hacer(p):
        a, b = NF * p // partes, NF * (p + 1) // partes
        out = f"{SALIDA}.p{p}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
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
