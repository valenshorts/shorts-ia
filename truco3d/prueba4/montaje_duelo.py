"""Partido mano a mano (22/12, "Opus 5.6 vs Opus 5.5"): montaje a 60 fps sobre los renders de render_duelo.py.

Copia de montaje_santi5.py (el de la sexta prueba, aprobado el 19/12) con lo de a dos:
- Un panel por jugador (5.6 a la izquierda, 5.5 a la derecha), dos columnas de cartas jugadas y anotador a 15.
- Lo que piensan va en primera persona: las cartas del que piensa adelante y el rival enfrente.
- "Me voy al mazo": las cartas del que se va quedan boca abajo en su panel.

  PARTIDO=opus1 R6=/tmp/rd python3 montaje_duelo.py <voces> <salida.mp4>
  SOLO=12.5,80 ...   solo esos cuadros, a control/      HOJA=1 ...   un cuadro por segmento, a control/
  TRAMO=30,45 ...    solo ese pedazo, con su audio      PLAN=1 ...   dura cuánto y dónde arranca cada mano
"""
import json, math, os, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
K = os.path.dirname(AQUI)
REPO = os.path.dirname(K)
sys.path.insert(0, AQUI)
from guion_duelo import EV, P, ganador_baza
from render_duelo import alta, giro, cu, cam_alta, GIRO_N, GIRO_FPS, ESCALA, OUT as R6, pov, orden_reparto
from partido4 import rank

VOCES, SALIDA = sys.argv[1], sys.argv[2]
CARTAS = os.path.join(K, "cartas")
FUENTES = os.path.join(AQUI, "fuentes")
# VERT=1: vertical de verdad (1080x1920) sobre los renders verticales (render_duelo.py VERT=1); lo usa short_duelo.py
VERT = bool(os.environ.get("VERT"))
W, H, FPS, SR = (1080, 1920, 60, 48000) if VERT else (1920, 1080, int(os.environ.get("FPSV", 60)), 48000)
COL = {"claude": (242, 126, 70), "gpt": (176, 132, 255), "narrador": (255, 255, 255)}
APODO = {"claude": "EL NUEVO", "gpt": "EL VETERANO", "narrador": "EL RELATOR"}
CORTO = {"claude": "OPUS 5.6", "gpt": "OPUS 5.5"}
EQUIPOS = {"A": ("claude",), "B": ("gpt",)}
NOM_EQ = {"A": "OPUS 5.6", "B": "OPUS 5.5"}
# 25/12: los nombres y colores de cada partido salen de su archivo de líneas; DUO=1 = motor visual nuevo (truco3d/duo), con
# tiempos para que la mano llegue de verdad a la carta y la deje en la mesa
import guion_duelo as _GD
COL.update(getattr(_GD.G, "COL", {})); APODO.update(getattr(_GD.G, "APODO", {})); CORTO.update(getattr(_GD.G, "CORTO", {}))
NOM_EQ = {"A": CORTO["claude"], "B": CORTO["gpt"]}
DUO = bool(os.environ.get("DUO"))
ORDEN = ["claude", "gpt"]
MANOS = {m["n"]: m for m in P["manos"]}
ORDINAL = {1: "PRIMERA", 2: "SEGUNDA", 3: "TERCERA"}

# ------------------------------------------------------------------ geometría y cámaras (las de escena_duelo.py)
JUG = {"claude": (180, 1.32, .95), "gpt": (0, 1.32, .95)}
MESA_Z = 0.775
TAPA = 0.77
CW, CH = 0.24 * ESCALA, 0.37 * ESCALA
CAMS = {"ALTA": ((-2.0, -2.5, 3.1), (-0.02, 0.06, 0.80), 23), "ALTA2": ((2.05, -2.45, 3.1), (0.02, 0.06, 0.80), 23),
        "VERT": ((-1.55, -1.7, 4.5), (0.0, 0.03, 0.72), 21), "VERT2": ((1.6, -1.65, 4.5), (0.0, 0.03, 0.72), 21)}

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
        self.f = lens / 36 * max(W, H)      # el sensor de 36 mm va en el lado largo

    def __call__(self, p):
        d = np.asarray(p, float) - self.loc
        z = d @ self.fw
        return np.array([W / 2 + self.f * (d @ self.rt) / z, H / 2 - self.f * (d @ self.up) / z]), z

CAM = {n: Cam(n) for n in CAMS}

def lugar_jugada(k, i):
    if ESCALA < 1:
        return Pw(k, 0.19 + 0.065 * i, TAPA + 0.003 + 0.0012 * i, 0.03 * (i - 1)), math.radians(JUG[k][0] - 90 + (i - 1) * 7)
    return Pw(k, 0.3 + 0.075 * i, MESA_Z + 0.004 + 0.003 * i, 0.035 * (i - 1)), math.radians(JUG[k][0] - 90 + (i - 1) * 7)

def lugar_mano(k):
    if ESCALA < 1:
        return Pw(k, JUG[k][1] - 0.5, TAPA + 0.14, 0.2)
    return Pw(k, JUG[k][1] - 0.5, 0.87, 0.2)

def cabeza(k):
    return Pw(k, JUG[k][1], 1.98)

def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])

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

# ------------------------------------------------------------------ zona segura de TikTok y Shorts (pedido 20/12)
# Medida sobre una captura de TikTok de Valentín (iPhone): el video llena el alto y se recorta ~47 px por lado; los
# botones (perfil, like, comentar, guardar, compartir) ocupan la derecha desde x=880 entre y=900 y y=1750; abajo van
# el nombre y la descripción (desde y=1650) y arriba las pestañas (hasta y=235).
SEG_IZQ, SEG_DER, SEG_ARR, SEG_ABA = 60, 1020, 235, 1650
BOTONES = (880, 900, W, 1750)
CX = (SEG_IZQ + BOTONES[0]) / 2 if VERT else W / 2     # centro de lo que va centrado en vertical
FUERA_ZONA = []                                          # textos fuera de la zona segura (validar_vertical los frena)

def en_zona(r):
    """r = (x0, y0, x1, y1). ¿Queda entero dentro de la zona segura y lejos de los botones?"""
    x0, y0, x1, y1 = r
    if x0 < SEG_IZQ or x1 > SEG_DER or y0 < SEG_ARR or y1 > SEG_ABA:
        return False
    bx0, by0, bx1, by1 = BOTONES
    return x1 <= bx0 or y1 <= by0 or y0 >= by1

def texto_borde(d, xy, txt, f, fill, borde=3, sombra=True):
    x, y = xy
    if VERT and txt.strip() and (len(fill) < 4 or fill[3] > 20):
        r = (x - borde, y - borde, x + d.textlength(txt, font=f) + borde, y + f.size + borde)
        if not en_zona(r):
            FUERA_ZONA.append((txt, tuple(int(v) for v in r)))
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

_bord = {}
def bordeada(im, col, ancho=2):
    """La carta con un borde fino redondeado alrededor (blanco = en juego, gris = apagada)."""
    k = (id(im), col, ancho)
    if k not in _bord:
        out = Image.new("RGBA", (im.width + 2 * ancho, im.height + 2 * ancho), (0, 0, 0, 0))
        ImageDraw.Draw(out).rounded_rectangle((0, 0, out.width - 1, out.height - 1), radius=max(4, im.width // 10),
                                              fill=col + (255,))
        out.alpha_composite(im, (ancho, ancho))
        _bord[k] = (im, out)
    return _bord[k][1]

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
        # aro blanco finito (1,5 px), como los de Santi: se dibuja a 4x y se achica
        q = 4
        S = (s + 3) * q
        caja = (244, 380, 836, 972) if VERT else (585, 125, 1335, 875)     # la cara en el primer plano
        cara = foto(cu(k, "n", 0)).crop(caja).resize((S, S), Image.LANCZOS).convert("RGBA")
        out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(out).ellipse((0, 0, S - 1, S - 1), fill=(255, 255, 255, 255))
        m = Image.new("L", (S, S), 0)
        ImageDraw.Draw(m).ellipse((int(1.5 * q), int(1.5 * q), S - 1 - int(1.5 * q), S - 1 - int(1.5 * q)), fill=255)
        out.paste(cara, (0, 0), m)
        _ico[(k, s)] = out.resize((s + 3, s + 3), Image.LANCZOS)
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
# Ritmo (Valentín, 22/12). Por defecto "vivo", el de los PRÓXIMOS videos: para gente acostumbrada a ver shorts, sin aire
# muerto y con cortes seguidos, pero que se sienta un partido real (nadie habla acelerado). RITMO=medio es el del largo de
# opus1 (10:06) y RITMO=agil el que le pareció exagerado (8:26; quedó en los shorts de opus1).
RITMO = os.environ.get("RITMO", "vivo")
assert RITMO in ("vivo", "medio", "agil"), RITMO
def rit(medio, agil):
    return {"medio": medio, "agil": agil, "vivo": medio + 0.6 * (agil - medio)}[RITMO]
if RITMO != "medio":
    GIRO_FPS = 60
D_REPARTO = GIRO_N / GIRO_FPS + 0.2
D_CIERRE = rit(8.5, 8.0)
if DUO:
    D_REPARTO = 2.75
D_TIRO = 0.80 if DUO else 0.33          # 18/12 (6): 10 cuadros del tiro 3D a 30 fps

def cara_de(e):
    if e.get("respuesta") == "no_quiero" or "son_buenas" in e or e.get("mazo"):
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
pts = dict(P.get("inicio") or {"A": 0, "B": 0})
mano = None
est = 0
st = {}

def siguiente(i0):
    """Quién tiene que actuar después del evento i0: responde a un canto o tira una carta."""
    for e in EV[i0 + 1:]:
        if e.get("mano") != EV[i0].get("mano") or e["tipo"] in ("puntos", "cierre") or e.get("mazo"):
            return None
        if st.get("pend") and (e.get("respuesta") or e.get("canto")):
            return e["quien"]
        if "tira" in e or e.get("canto"):
            return e["quien"]
    return None

for i, e in enumerate(EV):
    tp = e["tipo"]
    s = dict(e, idx=i, t0=t, pts=dict(pts), mano_n=mano, est=est)
    if tp == "reparto":
        mano = e["mano"]; est = 0
        st = dict(pend=None, juego="", noq="", env=[], env_q=None, mazo=None)
        s.update(mano_n=mano, est=0, d=D_REPARTO)
    elif tp == "tira":
        s.update(d=1.02 if DUO else rit(0.7, 0.6), t_tiro=t + 0.08, d_vuelo=D_TIRO)
    elif tp in ("linea", "narra"):
        dv = dur(e)
        pre = rit(0.09, 0.06)
        if "tira" in e:
            s.update(t_tiro=t + 0.08, d_vuelo=D_TIRO, plano="alta")
            s["d"] = max(1.02 if DUO else rit(0.92, 0.85), pre + dv + rit(0.24, 0.12))
        elif tp == "narra" or (e.get("intro") and e.get("plano")):
            s["plano"] = "intro" if e.get("intro") else "mesa" if e.get("antes") else "alta"
            s["d"] = pre + dv + rit(0.32, 0.2)
            if e.get("solapa"):          # 30/12 (Mundial): el relator habla mientras juegan. Las jugadas mudas que siguen corren debajo de su voz; la charla espera
                libre = 0.0
                for x in EV[i + 1:]:
                    if x["tipo"] in ("linea", "narra"): break
                    libre += {"tira": 1.02, "baza": rit(0.9, 0.7), "puntos": rit(1.4, 1.25), "reparto": D_REPARTO}.get(x["tipo"], 0)
                s["d"] = max(1.65 if os.environ.get("DESDE") and t == 0 else 0.12, s["d"] - libre)          # DESDE: la cámara viene de otra mesa y no se reparte hasta que llega
        elif e.get("piensa"):
            s["plano"] = "pov"
            s["d"] = pre + dv + rit(0.22, 0.1)
        elif e.get("muestra"):
            s["plano"] = "alta"
            s["d"] = max(2.6 if DUO else rit(2.3, 2.0), pre + dv + rit(0.95, 0.7))          # que se lleguen a ver las cartas
        else:
            s["plano"] = "cu"
            s["d"] = pre + dv + rit(0.2, 0.1)
        if e.get("rotulo"):
            s["d"] = max(s["d"], 2.4)
        s["voz0"] = t + pre
        s["dv"] = dv
    elif tp == "baza":
        s["d"] = rit(0.9, 0.7)
    elif tp == "tanto_gana":
        s["d"] = rit(1.15, 1.0)
    elif tp == "puntos":
        s["d"] = rit(1.4, 1.25)
        s["pts_nuevos"] = dict(e["marcador"])
        # por qué
        if e["por"] == "envido":
            c = st["env"][-1] if st["env"] else "ENVIDO"
            s["motivo"] = (c if st["env_q"] else c + " NO QUERIDO")
        elif st["noq"]:
            s["motivo"] = NIVEL[st["noq"]] + " NO QUERIDO"
        elif st.get("mazo"):
            s["motivo"] = f"{CORTO[st['mazo']]} SE FUE AL MAZO"
        elif st["juego"]:
            s["motivo"] = st["juego"]
        else:
            s["motivo"] = "LA MANO"
    elif tp == "cierre":
        s["d"] = D_CIERRE
    s["mazo_de"] = st.get("mazo")         # el que ya se fue al mazo en esta mano
    if e.get("mazo"):
        st["mazo"] = e["quien"]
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

# los puntos seguidos (envido y después truco) son un solo tramo: el resalte y el empuje de cámara no se cortan
for j, s in enumerate(SEGS):
    if s["tipo"] == "puntos":
        a = j
        while a > 0 and SEGS[a - 1]["tipo"] == "puntos":
            a -= 1
        b = j
        while b + 1 < len(SEGS) and SEGS[b + 1]["tipo"] == "puntos":
            b += 1
        s["tramo"] = (SEGS[a]["t0"], SEGS[b]["t1"])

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
    """El que juega ahora: el que habla o tira; si no, al que le toca. Mientras habla el relator, ninguno: "¡se lo ganó por uno!" con el otro iluminado se entiende al revés (31/12)."""
    if s["tipo"] == "narra": return None
    if s["tipo"] in ("linea", "tira") and s["quien"] in COL and s["quien"] != "narrador":
        return s["quien"]
    return s.get("turno")

# ------------------------------------------------------------------ HUD: paneles de cada pareja
CP = 88 if VERT else 100     # ancho de las cartas de los paneles
PANEL = {"claude": "izq", "gpt": "der"}

PARL_W = 30                  # ancho del ícono de parlante (ondas incluidas)

def caja_panel(k):
    w = 3 * CP + 2 * 8
    if VERT:     # abajo de los subtítulos, uno de cada lado y lejos de los botones de TikTok
        return (86 if PANEL[k] == "izq" else BOTONES[0] - 40 - w), 1250, w
    x0 = 26 if PANEL[k] == "izq" else W - 26 - w
    y0 = 372
    return x0, y0, w

def panel(lz, k, s, t, quedan, act, hab, pop=None):
    """Apodo con el ícono y las cartas que le quedan, boca arriba."""
    d = ImageDraw.Draw(lz)
    x0, y0, w = caja_panel(k)
    lado = PANEL[k]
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
    xp_slot = xt + tw + 12 if lado == "izq" else xt - 12 - PARL_W     # lugar del parlante: siempre dentro del recuadro
    m = MANOS[s["mano_n"]]
    cartas = [c for c in m["cartas"][k] if c in quedan]
    if act == k:      # recuadro de turno: cuadrado, del color del jugador, que late apenas
        pul = 0.5 + 0.5 * math.sin(t * 6)
        pad = 9
        abajo = yc + hc if cartas else y0 + 40          # sin cartas en la mano: el recuadro abraza solo el nombre
        bx = (int(min(x0, xp_slot)) - pad, y0 - pad, int(math.ceil(max(x0 + w, xp_slot + PARL_W))) + pad, abajo + pad)
        capa = Image.new("RGBA", (bx[2] - bx[0] + 30, bx[3] - bx[1] + 30), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rectangle((15, 15, capa.width - 16, capa.height - 16), outline=COL[k] + (int(110 + 60 * pul),), width=10)
        lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(6)), (bx[0] - 15, bx[1] - 15))
        d.rectangle(bx, fill=(0, 0, 0, 90))
        d.rectangle(bx, outline=COL[k] + (255,), width=4)
    lz.alpha_composite(ico, (int(xi), int(y0)))
    texto_borde(d, (xt, y0 + 9), lab, f, COL[k] + (255,), borde=2)
    if hab and hab != "PIENSA":
        if act == k:
            assert bx[0] <= xp_slot and xp_slot + PARL_W <= bx[2], f"parlante fuera del recuadro de {k}"
        parlante(d, xp_slot, y0 + 11, 1.0, (255, 255, 255, 255), t)
    oscuro = act is not None and act != k
    if s.get("mazo_de") == k or (s.get("mazo") and s["quien"] == k and t > s["voz0"] + 0.4 * s["dv"]):
        cartas = ["dorso"] * len(cartas)        # se fue al mazo: las cartas quedan boca abajo
    for i, c in enumerate(cartas):
        xx = x0 + i * (CP + 8) if lado == "izq" else x0 + w - (len(cartas) - i) * (CP + 8) + 8
        im = bordeada(tono(c, CP, 0.4), (96, 96, 100)) if oscuro else bordeada(carta(c, CP), (255, 255, 255))
        if pop and c in pop:
            u = pop[c]
            sc = 0.6 + 0.4 * salir(u)
            im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BICUBIC)
            im2 = con_alfa(im2, ease(u / 0.4))
            lz.alpha_composite(im2, (int(xx + (im.width - im2.width) / 2), int(yc + (im.height - im2.height) / 2)))
        else:
            lz.alpha_composite(im, (int(xx), int(yc)))

# ------------------------------------------------------------------ HUD: cartas jugadas arriba a la izquierda
CJ = 76 if VERT else 84
def lider(baza):
    """La carta que ganó esa mano. Con una sola tirada, o si es parda, ninguna."""
    if len(baza) < 2:
        return None
    eq, _ = ganador_baza(baza)
    if eq is None:
        return None
    top = max(rank(c) for _, c in baza)
    return next((q, c) for q, c in baza if rank(c) == top)

def jugadas_hud(lz, s, t, jug, baza_viva=None):
    """Arriba a la izquierda, una columna por jugador. Como Santi: la carta que va ganando cada mano, blanca y con
    brillo; las demás de esa mano, grises y oscurecidas."""
    x0, y0 = (W - 76 - (2 * (CJ + 18) - 18), 250) if VERT else (26, 16)
    for j, k in enumerate(ORDEN):
        cx = x0 + j * (CJ + 18)
        ico = icono(k, 32)
        lz.alpha_composite(ico, (int(cx + CJ / 2 - ico.width / 2), y0))
    bazas = [jug[i:i + 2] for i in range(0, len(jug), 2)]
    col = {k: j for j, k in enumerate(ORDEN)}
    for b, bz in enumerate(bazas):
        gana = lider(bz)
        for q, c in bz:
            cx = x0 + col[q] * (CJ + 18)
            y = y0 + 48 + b * 46
            if gana and (q, c) == gana:
                vivo = baza_viva is not None and baza_viva.get("n") == b + 1
                pul = 0.5 + 0.5 * math.sin((t - baza_viva["t0"]) * 10) if vivo else 0
                im = bordeada(tono(c, CJ, 1.08 + 0.06 * pul), (255, 255, 255), 3)
                capa = Image.new("RGBA", (im.width + 36, im.height + 36), (0, 0, 0, 0))
                ImageDraw.Draw(capa).rounded_rectangle((12, 12, im.width + 23, im.height + 23), radius=10,
                                                       outline=(255, 255, 255, int(110 + 90 * pul)), width=6)
                lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(5)), (int(cx - 21), int(y - 21)))
                lz.alpha_composite(im, (int(cx - 3), int(y - 3)))
            elif len(bz) == 1 and gana is None:
                lz.alpha_composite(bordeada(carta(c, CJ), (255, 255, 255)), (int(cx - 2), int(y - 2)))
            else:
                lz.alpha_composite(bordeada(tono(c, CJ, 0.42), (96, 96, 100)), (int(cx - 2), int(y - 2)))

# ------------------------------------------------------------------ HUD: anotador arriba a la derecha
AW, AH = 186, 236
AX, AY = (70, 250) if VERT else (W - 22 - AW, 14)
PAPEL = (238, 231, 208)
TINTA = (28, 28, 32)
_anot_base = None
def anotador(lz, p, p_ant=None, u=1.0, resalta=None, brillo=0.0):
    """Como el de Santi: papel crema angosto, la cara de cada uno arriba, cuadraditos de a 5 (cuatro lados y la diagonal)
    y los totales chiquitos abajo. A 15: tres cuadraditos por jugador, sin raya de malas y buenas (pedido 16/12)."""
    global _anot_base
    if _anot_base is None:
        im = Image.new("RGBA", (AW, AH), PAPEL + (255,))
        d = ImageDraw.Draw(im)
        d.rectangle((AW - 4, 4, AW - 1, AH - 1), fill=(196, 188, 164, 255))       # canto del papel
        d.rectangle((4, AH - 4, AW - 1, AH - 1), fill=(196, 188, 164, 255))
        for i, eq in enumerate("AB"):
            cx = AW / 4 + i * AW / 2 - 2
            ia = icono(EQUIPOS[eq][0], 34)
            im.alpha_composite(ia, (int(cx - ia.width / 2), 7))
        d.line((AW / 2 - 2, 50, AW / 2 - 2, AH - 38), fill=TINTA + (255,), width=2)
        _anot_base = im
    im = _anot_base.copy()
    d = ImageDraw.Draw(im)
    tinta = TINTA + (255,)
    if resalta and brillo > 0:          # la columna de la pareja que suma, teñida con su color
        i_ = "AB".index(resalta)
        col_ = COL[EQUIPOS[resalta][0]]
        capa_ = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(capa_).rectangle((6 + i_ * (AW / 2 - 2), 46, (i_ + 1) * (AW / 2 - 2) - 2, AH - 6),
                                       fill=col_ + (int(70 * brillo),))
        im.alpha_composite(capa_)
    def cuadradito(cx, cy, n, desde, u):
        sz = 28
        x0, y0 = cx - sz / 2, cy - sz / 2
        lados = [((x0, y0), (x0, y0 + sz)), ((x0, y0), (x0 + sz, y0)), ((x0 + sz, y0), (x0 + sz, y0 + sz)),
                 ((x0, y0 + sz), (x0 + sz, y0 + sz)), ((x0, y0), (x0 + sz, y0 + sz))]
        for j in range(n):
            a, b = lados[j]
            if j >= desde:       # los palitos nuevos se dibujan de a uno
                v = min(max(u * 6 - (j - desde) * 0.6, 0), 1)
                if v <= 0:
                    continue
                b = (a[0] + (b[0] - a[0]) * v, a[1] + (b[1] - a[1]) * v)
            d.line((a[0], a[1], b[0], b[1]), fill=tinta, width=3)
    for i, eq in enumerate("AB"):
        cx = AW / 4 + i * AW / 2 - 2
        antes = (p_ant or p)[eq]
        for g in range(3):
            nn = min(5, max(0, p[eq] - 5 * g))
            na = min(5, max(0, antes - 5 * g))
            if nn:
                cuadradito(cx, 50 + 25 + g * 42, nn, na if p_ant else 5, u)
        if p_ant and p_ant[eq] != p[eq]:        # el número sube de a uno
            num = str(int(round(p_ant[eq] + (p[eq] - p_ant[eq]) * min(1.0, max(0.0, u)))))
            f = fuente("silkb", 26)
        else:
            num = str(p[eq])
            f = fuente("silk", 24)
        tw = d.textlength(num, font=f)
        d.text((cx - tw / 2, AH - 33), num, font=f, fill=TINTA + (255,))
    sh = Image.new("RGBA", (AW + 40, AH + 40), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle((20, 22, AW + 20, AH + 22), fill=(0, 0, 0, 90))
    lz.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)), (AX - 20, AY - 20))
    lz.alpha_composite(im, (AX, AY))

def aviso(lz, lineas, rel, dur_s, x=None, y=None, der=False):
    """Texto chico pixelado (baza, envido, puntos), sin cartel: blanco con borde negro."""
    a = ease(rel / 0.15) * (1 - ease((rel - dur_s + 0.18) / 0.18))
    if a <= 0:
        return
    d = ImageDraw.Draw(lz)
    yy = y if y is not None else (1075 if VERT else 270)
    for txt, col, z in lineas:
        f = fuente("silkb", z)
        tw = d.textlength(txt, font=f)
        borde_x = 76 if VERT else 26
        der = der and not VERT
        xx = (W - borde_x - tw) if der and x is None else (x if x is not None else borde_x)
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

Y_SUBT = 1205                            # base del último renglón de subtítulos en vertical
ANCHO_SUBT = 760 if VERT else 1160      # vertical: el texto no llega a la columna de botones de TikTok y Shorts
CX_SUBT = CX                              # centro de los subtítulos (vertical: corrido a la izquierda)

def rect_panel(k):
    """Lo máximo que ocupa el panel de k: nombre, 3 cartas, recuadro de turno con su brillo y el parlante."""
    x0, y0, w = caja_panel(k)
    hc = int(round(CP * 1.54))
    extra = PARL_W + 12            # el parlante puede salir del lado del nombre
    lado = PANEL[k]
    g = 9 + 12                     # pad del recuadro + lo que se ve del brillo
    xa = x0 - g - (0 if lado == "izq" else extra)
    xb = x0 + w + g + (extra if lado == "izq" else 0)
    return (xa, y0 - g, xb, y0 + 54 + hc + g)

def _pisa(a, b, margen=0):
    return not (a[2] + margen <= b[0] or b[2] + margen <= a[0] or a[3] + margen <= b[1] or b[3] + margen <= a[1])

def validar_vertical(desde, hasta, cortes=()):
    """Pedido de Valentín (20/12): que nunca más se pisen los paneles ni quede un texto cortado en los shorts.
    Frena el render si algo de esto falla."""
    assert VERT
    errores = []
    rs = {k: rect_panel(k) for k in PANEL}
    ks = list(PANEL)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if _pisa(rs[a], rs[b], margen=10):
                errores.append(f"los paneles de {a} y {b} se pisan: {rs[a]} / {rs[b]}")
    for k, r in rs.items():
        if not en_zona(r):
            errores.append(f"el panel de {k} sale de la zona segura de TikTok y Shorts: {r}")
    for nombre, r in (("anotador", (AX, AY, AX + AW, AY + AH)),
                      ("cartas jugadas", (W - 76 - (2 * (CJ + 18) - 18), 250, W - 76, 250 + 40 + int(CJ * 1.54) + 2 * 40))):
        if not en_zona(r):
            errores.append(f"el {nombre} sale de la zona segura de TikTok y Shorts: {r}")
    # subtítulos: dos renglones de la letra más grande, con la etiqueta encima
    fz = fuente("vt", 68)
    paso = int(fz.size * 0.92)
    y1 = Y_SUBT
    zona_sub = (CX_SUBT - ANCHO_SUBT / 2, y1 - 2 * paso - 30, CX_SUBT + ANCHO_SUBT / 2, y1 + 12)
    if not en_zona(zona_sub):
        errores.append(f"los subtítulos salen de la zona segura de TikTok y Shorts: {zona_sub}")
    for k, r in rs.items():
        if _pisa(zona_sub, r, margen=4):
            errores.append(f"los subtítulos pisan el panel de {k}")
    d = ImageDraw.Draw(Image.new("RGBA", (W, H)))
    def adentro(t):
        return desde <= t <= hasta and not any(c0 <= t < c1 for c0, c1 in cortes)
    for s in SEGS:
        if s["tipo"] not in ("linea", "tira") or not s.get("texto") or s["quien"] not in COL:
            continue
        if not (adentro(s["t0"] + 0.01) or adentro(s["t1"] - 0.01)):
            continue
        if not (adentro(s["t0"] + 0.01) and adentro(s["t1"] - 0.05)):
            errores.append(f"la línea queda cortada por el principio o el final del short: {s['texto']!r}")
            continue
        texto = f"({s['texto']})" if s.get("piensa") else s["texto"]
        pal = texto.split()
        f = fuente("vt", 68 if (s.get("canto") and not s.get("respuesta")) else 58)
        for ln in lineas_texto(d, pal, f, ANCHO_SUBT):
            if d.textlength(" ".join(ln), font=f) > ANCHO_SUBT:
                errores.append(f"un renglón no entra: {' '.join(ln)!r}")
        if "voz0" in s and palabras_vistas(s, s["t1"] - 0.05, len(pal)) < len(pal):
            errores.append(f"el texto no termina de escribirse antes de que se vaya: {texto!r}")
    assert not errores, "Control de interfaz vertical:\n- " + "\n- ".join(errores)
    return True

CX_POV, ANCHO_POV = (CX, ANCHO_SUBT) if VERT else (740, 900)        # en primera persona el texto va a la izquierda de las cartas del que piensa

def subt(lz, s, t, etiqueta=True, y1=None):
    """'APODO - HABLA' chiquito (nombre en su color) y el texto que se escribe al ritmo de la voz."""
    q = s["quien"]
    texto = s["texto"]
    if not texto: return          # muestra las cartas callado (Mundial)
    if s.get("piensa"):
        texto = f"({texto})"
    canto = s.get("canto") and not s.get("respuesta")
    pal = texto.split()
    d = ImageDraw.Draw(lz)
    y1 = (Y_SUBT if VERT else 1066 if s.get("plano") == "pov" else 1052) if y1 is None else y1
    cx, ancho = (CX_POV, ANCHO_POV) if s.get("plano") == "pov" else (CX, ANCHO_SUBT)
    f = fuente("vt", (68 if canto else 58) if VERT else (62 if canto else 50))
    lns = lineas_texto(d, pal, f, ancho)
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
        xl, yl = cx - tw / 2, y0 - 30
        texto_borde(d, (xl, yl), lab1, fl, COL[q] + (int(255 * a),), borde=2)
        texto_borde(d, (xl + d.textlength(lab1, font=fl), yl), lab2, fl, (255, 255, 255, int(255 * a)), borde=2)
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        frase = " ".join(ln[:n])
        x = cx - d.textlength(" ".join(ln), font=f) / 2
        texto_borde(d, (x, y0 + j * paso), frase, f, (255, 255, 255, int(255 * a)), borde=4)

# ------------------------------------------------------------------ cartas que vuelan, con perspectiva
def _coefs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))

def carta_3d(lz, cam, centro, R, nombre, alto=None, a=1.0):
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
    if alto is None:
        sh.putalpha(out.getchannel("A").point(lambda v: v * 0.35))
        lz.alpha_composite(sh.filter(ImageFilter.GaussianBlur(5)), (x0 + 10, y0 + 14))
    else:     # la sombra se acerca y se marca a medida que la carta baja
        k = alto / 0.13
        sh.putalpha(out.getchannel("A").point(lambda v: v * (0.45 - 0.2 * k) * a))
        lz.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2 + 6 * k)), (x0 + int(3 + 26 * k), y0 + int(4 + 34 * k)))
    lz.alpha_composite(con_alfa(out, a), (x0, y0))

def vuelo_carta(lz, cam, s, t, mz=(1.0, 0.5, 0.5)):
    """Como Santi: la carta aparece boca arriba apenas arriba de su lugar, con su sombra, y cae (sin vuelo ni vuelta);
    un giro chiquito mientras baja."""
    u = (t - s["t_tiro"]) / s["d_vuelo"]
    if not (0 <= u < 1):
        return
    k = s["quien"]
    i = len([1 for q, _ in TIRADAS[s["mano_n"]][:s["est"]] if q == k])
    dest, yaw = lugar_jugada(k, i)
    e = u * u                                        # cae (acelera)
    alto = 0.13 * (1 - e)
    R = rot_z(yaw + math.radians(9) * (1 - e))
    carta_3d(lz, _cam_zoom(cam, mz), dest + np.array([0, 0, alto]), R, s["tira"], alto=alto, a=min(1, u / 0.18))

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

# ------------------------------------------------------------------ giro del reparto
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
        # render nativo a 30 fps y 1080p: cada cuadro se muestra dos veces, sin interpolar (nada se deforma)
        for f in range(GIRO_N):
            Image.open(giro(n, f)).convert("RGB").save(f"{dst}/f{f + 1:04d}.jpg", quality=94)
        open(f"{dst}/listo", "w").write("ok")

def cuadro_giro(n, tl):
    dst = giro_dir(n)
    if os.path.exists(f"{dst}/listo"):
        nf = len([f for f in os.listdir(dst) if f.endswith(".jpg")])
        k = min(nf, max(1, int(tl * GIRO_FPS) + 1))
        return foto(f"{dst}/f{k:04d}.jpg")
    # sin el giro hecho: el cuadro renderizado más cercano, o la toma alta
    f = min(GIRO_N - 1, int(tl * GIRO_FPS))
    if os.path.exists(giro(n, f)):
        return foto(giro(n, f))
    return foto(alta(n, 0))

def llegada_reparto(n):
    """Cuándo cae cada carta en el giro (para que aparezca en el panel de su dueño)."""
    m = MANOS[n]
    ordr = orden_reparto(n)
    out = {}
    for j in range(6):
        k = ordr[j % 2]
        idx = j // 2
        rt = (j + 1.5) / 7
        f = GIRO_N // 12 + (GIRO_N - GIRO_N // 6) * rt
        out[m["cartas"][k][idx]] = (k, f / GIRO_FPS)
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

D_MUESTRA = 0.6

def tiro_js(n, k):
    return f"{R6}/tiro_m{n}_{k}.json"

def mesa_js(n):
    return f"{R6}/muestra_m{n}.json"

def mesa_still(n):
    return f"{R6}/mesa_m{n}.png"

_SM = {}
def seg_muestra(n):
    if n not in _SM:
        _SM[n] = next((x for x in SEGS if x.get("mano_n") == n and x.get("muestra") and x.get("tipo") != "cierre"), None)
    return _SM[n]

_MASK = {}
def parche(base, js, u):
    """Pega el cuadro del recorte renderizado en 3D (tiro o muestra) sobre la toma, con el borde fundido."""
    d = json.load(open(js))
    N = d["frames"]
    f = min(N - 1, max(0, int(u * N)))
    ruta = js[:-5] + f"_{f:02d}.png"
    if not os.path.exists(ruta):
        return base
    im = Image.open(ruta).convert("RGB")
    if im.size != (d["x1"] - d["x0"], d["y1"] - d["y0"]):
        im = im.resize((d["x1"] - d["x0"], d["y1"] - d["y0"]), Image.LANCZOS)
    if im.size not in _MASK:
        m = Image.new("L", im.size, 0)
        b = 22
        ImageDraw.Draw(m).rectangle((b, b, im.width - 1 - b, im.height - 1 - b), fill=255)
        _MASK[im.size] = m.filter(ImageFilter.GaussianBlur(b / 2))
    out = base.copy()
    out.paste(im, (d["x0"], d["y0"]), _MASK[im.size])
    return out

def zoom_muestra(s, cam, zb, xb, u):
    q = s["quien"]
    r, lat = max(JUG[q][2] - 0.30, 0.42), -0.1
    if os.path.exists(mesa_js(s["mano_n"])):        # 18/12 (6b): el lugar que eligió el render (sin nada que tape)
        d = json.load(open(mesa_js(s["mano_n"])))
        r, lat = d.get("r", r), d.get("lat", lat)
    (hx, hy), _ = cam(Pw(q, r, TAPA, lat))
    z = zb + 0.72 * u              # bien cerca: que se lean las dos cartas del tanto
    return z, xb + (hx / W - xb) * u * 0.95, 0.5 + (hy / H - 0.5) * u * 0.95

def toma_alta(s, t, tl, D):
    """La toma alta de la mano, con el estado de la mesa; empuja despacio (o hacia el que piensa)."""
    n = s["mano_n"]
    est = s["est"] + (1 if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"] else 0)
    cam = CAM[cam_alta(n)]
    base = foto(alta(n, est))
    sm = seg_muestra(n)
    if "tira" in s and 0 <= t - s["t_tiro"] < s["d_vuelo"] and os.path.exists(tiro_js(n, s["est"] + 1)):
        # 18/12 (6): la carta tirada es 3D (sombra y luz reales), cuadro por cuadro, pegada sobre la toma alta
        base = parche(base, tiro_js(n, s["est"] + 1), (t - s["t_tiro"]) / s["d_vuelo"])
    elif sm is not None and os.path.exists(mesa_js(n)) and SEGS.index(s) >= SEGS.index(sm):
        u_m = (t - sm["t0"] - 0.05) / D_MUESTRA
        if s is sm and u_m < 1:
            if u_m >= 0:
                base = parche(base, mesa_js(n), u_m)
        else:
            base = foto(mesa_still(n))
    # deriva lenta y continua (depende del tiempo del video, no del segmento): la mesa nunca queda quieta
    zb = (1.015 + 0.015 * math.sin(t * 0.8)) if VERT else (1.04 + 0.033 * math.sin(t * rit(0.55, 0.8)))
    xb = 0.5 + 0.012 * math.sin(t * rit(0.35, 0.5))
    if s.get("muestra"):         # se acerca a las dos cartas del tanto, separadas en la mesa
        z, cx, cy = zoom_muestra(s, cam, zb, xb, ease(tl / max(D, 0.5)))
    elif s["tipo"] == "puntos" and sm is not None and SEGS.index(s) > SEGS.index(sm):
        # si viene pegado a la muestra, vuelve suave a la mesa entera (el "+1" no queda arriba de una boina)
        pegado = SEGS[SEGS.index(s) - 1] is sm or SEGS[SEGS.index(s) - 1].get("tramo") == s["tramo"]
        u = 1 - ease(min(max((t - s["tramo"][0]) / 0.7, 0), 1)) if pegado else 0.0
        z, cx, cy = zoom_muestra(sm, cam, zb, xb, u)
    elif s["tipo"] == "puntos":    # al contar los puntos la cámara sigue empujando despacio: nada queda congelado
        a, b = s["tramo"]
        u = ease((t - a) / max(b - a, 0.5))
        z = zb + 0.05 * u
        cx, cy = xb + 0.03 * u, 0.5 - 0.02 * u
    else:
        z, cx, cy = zb, xb, 0.5
    return zoom(base, z, cx, cy).convert("RGBA"), cam, (z, cx, cy)

def corte_pensamiento(s):
    """22/12 (Valentín: "hay tomas que se quedan muy quietas"): si el pensamiento es largo, al empezar una frase o una
    palabra del medio se corta de la primera persona a la cara del que piensa. None si es corto."""
    if s["dv"] < rit(3.8, 2.6):
        return None
    ws = tiempos.get(str(s["i"]), {}).get("palabras") or []
    c = [(abs(w[0] / s["dv"] - 0.55) - (0.2 if ws[j - 1][2][-1] in ".,:" else 0), w[0]) for j, w in enumerate(ws)
         if j and 0.35 < w[0] / s["dv"] < 0.75]
    return s["voz0"] + (min(c)[1] if c else 0.55 * s["dv"]) - 0.04

def toma_pov(s, t, tl, D):
    """Primera persona del que piensa: sus cartas adelante, lo tirado en la mesa y el rival enfrente."""
    n, est, q = s["mano_n"], s["est"], s["quien"]
    tc = corte_pensamiento(s)
    if tc is not None and t >= tc:
        u = (t - tc) / max(s["t1"] - tc, 0.5)
        pose = "ceja" if s["idx"] + 1 < len(EV) and EV[s["idx"] + 1].get("canto") else "n"
        return zoom(foto(cu(q, pose, 0)), 1.03 + rit(0.06, 0.09) * u, 0.5, 0.42).convert("RGBA")
    ruta = pov(n, est, q)
    return zoom(foto(ruta if os.path.exists(ruta) else alta(n, est)), 1.0 + rit(0.05, 0.07) * min(1, tl / max((tc or s["t1"]) - s["t0"], 0.5)), 0.5, 0.42).convert("RGBA")

def parlante_cabeza(lz, cam, mz, k, t):
    cz = _cam_zoom(cam, mz)
    (x, y), _ = cz(cabeza(k))
    if y > H * 0.25:      # los de adelante: al costado de la cabeza, así no cae sobre el que está detrás
        (xh, yh), _ = cz(Pw(k, JUG[k][1], 1.62))
        afuera = 150 if xh > W / 2 else -150
        ocupado = [(x0 - 40, y0 - 20, x0 + w + 40, y0 + 230) for x0, y0, w in (caja_panel(q) for q in JUG)]
        ocupado += [(W - 260, 0, W, 520 if VERT else 270), (0, 0, 260, 500 if VERT else 330)]          # anotador y cartas jugadas
        def libre(px, py):
            r = (px - 45, py - 60, px + 45, py + 10)
            return all(r[2] < a or r[0] > c or r[3] < b or r[1] > e for a, b, c, e in ocupado)
        for dx in (afuera, -afuera):            # nunca encima de un recuadro de nombre (pedido 18/12)
            if libre(xh + dx, yh + 40):
                x, y = xh + dx, yh + 40
                break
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
    if s.get("intro") or s.get("plano") == "mesa":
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
        z = 1.02 + rit(0.05, 0.07) * tl / D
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
    if tp == "linea" and plano == "pov":
        lz = toma_pov(s, t, tl, D)
        hud(ov, s, t, pts)
        subt(ov, s, t)
        return fin(lz, t, ov)
    # toma alta
    lz, cam, mz = toma_alta(s, t, tl, D)
    if "tira" in s and not os.path.exists(tiro_js(n, s["est"] + 1)):
        vuelo_carta(lz, cam, s, t, mz)
    hab = habla_de(s, t)
    if hab and s["quien"] in JUG and not s.get("piensa"):
        parlante_cabeza(lz, cam, mz, s["quien"], t)
    viva = s if tp == "baza" else None
    hud(ov, s, t, pts, p_ant, u_p, baza_viva=viva)
    if tp == "baza":
        if s["gana"] == "parda":
            aviso(ov, [(f"{ORDINAL[s['n']]} PARDA", (255, 236, 140), 26)], tl, D, der=False)
        else:
            g = s["jugador"]
            aviso(ov, [(f"{ORDINAL[s['n']]} PARA", (255, 255, 255), 22), (f"{NOM_EQ[s['gana']]}", COL[g], 26)],
                  tl, D, der=False)
    elif tp == "tanto_gana":
        q = s["quien"]
        aviso(ov, [("ENVIDO PARA", (255, 255, 255), 22), (f"{CORTO[q]} CON {s['tanto']}", COL[q], 26)], tl, D)
    if s.get("muestra") and not os.path.exists(mesa_js(n)):
        muestra_cartas(lz, ov, s, t)
    if tp in ("linea", "narra"):
        subt(ov, s, t, etiqueta=tp == "linea")
    if tp == "puntos":
        lz.alpha_composite(ov)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        resalte_puntos(lz, ov, s, t, pts, p_ant, u_p)
    return fin(lz, t, ov)

def muestra_cartas(lz, ov, s, t):
    """El que ganó el envido muestra sus cartas: se ven en la mesa (la cámara se acerca) y grandes en pantalla,
    con lo que dice ("28 en mesa")."""
    rel = t - s["voz0"] + 0.1
    fin_ = s["t1"] - 0.3
    a = ease(rel / 0.3) * (1 - ease((t - fin_) / 0.3))
    if a <= 0:
        return
    lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(80 * a))))
    q = s["quien"]
    cw = 150
    ims = [bordeada(carta(c, cw), (255, 255, 255), 3) for c in s["muestra"]]
    tot = sum(im.width for im in ims) + 24 * (len(ims) - 1)
    sc = 0.8 + 0.2 * salir(min(1, rel / 0.35))
    x = CX - tot * sc / 2
    y = 330
    for j, im in enumerate(ims):
        im2 = im.resize((int(im.width * sc), int(im.height * sc)), Image.BICUBIC)
        sh = Image.new("RGBA", (im2.width + 40, im2.height + 40), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle((20, 24, im2.width + 20, im2.height + 24), fill=(0, 0, 0, int(120 * a)))
        ov.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)), (int(x - 20), int(y - 20)))
        ov.alpha_composite(con_alfa(im2.rotate((j - 0.5) * -6, Image.BICUBIC, expand=True), a), (int(x), int(y)))
        x += (im.width + 24) * sc
    d = ImageDraw.Draw(ov)
    f = fuente("silkb", 44)
    txt = f"{s['tanto']} EN MESA"
    texto_borde(d, (CX - d.textlength(txt, font=f) / 2, y - 74), txt, f, COL[q] + (int(255 * a),), borde=4)

def resalte_puntos(lz, ov, s, t, pts, p_ant, u_p):
    """Al contar los puntos: el resto de la pantalla se oscurece, el anotador brilla con el color de la pareja que
    suma, el número sube y al lado dice cuánto y quién (pedido 18/12)."""
    a, b = s["tramo"]
    k = ease((t - a) / 0.25) * (1 - ease((t - (b - 0.3)) / 0.3))
    eq = s["eq"]
    col = COL[EQUIPOS[eq][0]]
    # oscuro alrededor, con el anotador a la vista
    capa = Image.new("RGBA", (W, H), (0, 0, 0, int(150 * k)))
    ImageDraw.Draw(capa).rectangle((AX - 14, AY - 10, AX + AW + 14, AY + AH + 14), fill=(0, 0, 0, 0))
    lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(10)))
    pul = 0.5 + 0.5 * math.sin((t - a) * 7)
    halo = Image.new("RGBA", (AW + 80, AH + 80), (0, 0, 0, 0))
    ImageDraw.Draw(halo).rectangle((30, 30, AW + 50, AH + 50), outline=col + (int((150 + 70 * pul) * k),), width=10)
    ov.alpha_composite(halo.filter(ImageFilter.GaussianBlur(9)), (AX - 40, AY - 40))
    anotador(ov, pts, p_ant, u_p, resalta=eq, brillo=k)
    # cuánto y quién, al lado del anotador
    tl = t - s["t0"]
    D = s["t1"] - s["t0"]
    sig_p = s is not SEGS[-1] and SEGS[SEGS.index(s) + 1]["tipo"] == "puntos"
    al = ease(tl / 0.22) * (1 if not sig_p else 1 - ease((tl - (D - 0.15)) / 0.15)) * k
    if al <= 0:
        return
    d = ImageDraw.Draw(ov)
    dx = 40 * (1 - ease(tl / 0.3))
    xr = AX - 30 + dx
    f1, f2, f3 = fuente("silkb", 76), fuente("silkb", 26), fuente("silk", 22)
    t1 = f"+{s['suma']}"
    t2 = NOM_EQ[eq]
    # 19/12 (Valentín): se tiene que distinguir si fue querido o no ("FALTA ENVIDO NO QUERIDA", "TRUCO NO QUERIDO")
    t3 = s.get("motivo", "") or ("ENVIDO" if s["por"] == "envido" else "LA MANO")
    if t3.startswith("FALTA ENVIDO NO QUERIDO"):
        t3 = t3.replace("NO QUERIDO", "NO QUERIDA")
    if VERT:     # el anotador está a la izquierda: el texto va a su derecha
        for tx, f_, dy, c_, b_ in ((t1, f1, 24, col, 5), (t2, f2, 122, (255, 255, 255), 3), (t3, f3, 160, (255, 236, 140), 3)):
            texto_borde(d, (AX + AW + 34 - dx, AY + dy), tx, f_, c_ + (int(255 * al),), borde=b_)
        return
    texto_borde(d, (xr - d.textlength(t1, font=f1), AY + 24), t1, f1, col + (int(255 * al),), borde=5)
    texto_borde(d, (xr - d.textlength(t2, font=f2), AY + 122), t2, f2, (255, 255, 255, int(255 * al)), borde=3)
    texto_borde(d, (xr - d.textlength(t3, font=f3), AY + 160), t3, f3, (255, 236, 140, int(255 * al)), borde=3)

def intro(s, t, tl, D, ov):
    if s.get("rotulo"):
        q = s["quien"]
        base = foto(cu(q, "n", boca(s, t)))
        lz = zoom(base, 1.03 + 0.04 * tl / D).convert("RGBA")
        rotulo(lz, s, t)
        subt(ov, s, t, etiqueta=False)
        return fin(lz, t, ov)
    base = cuadro_giro(s.get("mano", 1), 0)
    lz = zoom(base, 1.0 + 0.05 * tl / D).convert("RGBA")
    anotador(ov, s["pts"])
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
    x, y = 110 - 60 * (1 - ease(a)), 770 if os.environ.get("DUO") else 600       # en el mano a mano, debajo de la cara
    ico = icono(q, 96)
    capa.alpha_composite(ico, (int(x), int(y)))
    texto_borde(d, (x + 120, y - 6), l1, fuente("silkb", 64), COL[q] + (255,), borde=4)
    texto_borde(d, (x + 124, y + 70), l2, fuente("silkb", 30), (255, 255, 255, 255), borde=3)
    lz.alpha_composite(con_alfa(capa, a))

T_PREGUNTA = 3.6
def cierre(s, t, ov):
    """Final: festejo de los que ganaron (con papelitos y música propia) y después la pregunta para comentar."""
    tl = t - s["t0"]
    OY = 0
    g = EQUIPOS[P["ganador"]]
    fin_ = P["final"]
    cred = "Cartas: Basquetteur / Wikimedia Commons (CC BY-SA 3.0)"
    if tl < T_PREGUNTA:
        # cartel de la victoria (rehecho 18/12): la mesa de fondo, desenfocada, y encima los dos que ganaron en
        # retratos redondos con el color de cada uno, el nombre de la pareja y el resultado en una franja prolija
        base = foto(alta(P["manos"][-1]["n"], 0)).filter(ImageFilter.GaussianBlur(10))
        lz = Image.blend(base, Image.new("RGB", (W, H), (8, 8, 12)), 0.62).convert("RGBA")
        d = ImageDraw.Draw(ov)
        eqg = P["ganador"]
        eqp = "A" if eqg == "B" else "B"
        k0 = ease(tl / 0.35)
        f = fuente("silk", 28)
        txt = "FIN DEL PARTIDO"
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, OY + 92 + 12 * (1 - k0)), txt, f,
                    (255, 236, 140, int(230 * k0)), borde=2)
        for j, q in enumerate(g):          # retratos que entran de a uno
            a = ease((tl - 0.15 - 0.15 * j) / 0.4)
            if a <= 0:
                continue
            r = 150
            cara = foto(cu(q, "sonrisa", 0)).crop((960 - 400, 0, 960 + 400, 800)).resize((2 * r, 2 * r), Image.LANCZOS)
            masc = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(masc).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            circ = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
            circ.paste(cara.convert("RGBA"), (0, 0), masc)
            cx = CX
            cy = OY + 345 + 30 * (1 - a)
            halo = Image.new("RGBA", (2 * r + 80, 2 * r + 80), (0, 0, 0, 0))
            ImageDraw.Draw(halo).ellipse((26, 26, 2 * r + 54, 2 * r + 54), outline=COL[q] + (int(200 * a),), width=12)
            ov.alpha_composite(halo.filter(ImageFilter.GaussianBlur(10)), (int(cx - r - 40), int(cy - r - 40)))
            ov.alpha_composite(con_alfa(circ, a), (int(cx - r), int(cy - r)))
            ImageDraw.Draw(ov).ellipse((cx - r, cy - r, cx + r, cy + r), outline=COL[q] + (int(255 * a),), width=6)
            fn = fuente("silkb", 30)
            texto_borde(d, (cx - d.textlength(CORTO[q], font=fn) / 2, cy + r + 16), CORTO[q], fn,
                        COL[q] + (int(255 * a),), borde=3)
        a = ease((tl - 0.55) / 0.4)
        if a > 0:
            f = fuente("silkb", 70)
            txt = f"GANÓ {NOM_EQ[eqg]}"
            texto_borde(d, (CX - d.textlength(txt, font=f) / 2, OY + 590 + 16 * (1 - a)), txt, f,
                        (255, 255, 255, int(255 * a)), borde=5)
        a = ease((tl - 0.85) / 0.4)
        if a > 0:          # el resultado: una franja con las dos parejas
            bw, bh, by = 940, 92, OY + 712
            bx = CX - bw / 2
            franja = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            df = ImageDraw.Draw(franja)
            df.rectangle((0, 0, bw - 1, bh - 1), fill=(14, 14, 20, int(215 * a)))
            df.rectangle((0, 0, 7, bh - 1), fill=COL[EQUIPOS[eqg][0]] + (int(255 * a),))
            df.rectangle((bw - 8, 0, bw - 1, bh - 1), fill=COL[EQUIPOS[eqp][0]] + (int(255 * a),))
            ov.alpha_composite(franja, (int(bx), by))
            fa, fb = fuente("silkb", 54), fuente("silk", 24)
            for lado, eq_ in ((0, eqg), (1, eqp)):
                num = str(fin_[eq_])
                nom = NOM_EQ[eq_]
                c_ = (255, 255, 255, int(255 * a)) if eq_ == eqg else (175, 175, 185, int(255 * a))
                if lado == 0:
                    texto_borde(d, (bx + 30, by + 30), nom, fb, c_, borde=2)
                    texto_borde(d, (CX - 34 - d.textlength(num, font=fa), by + 14), num, fa, c_, borde=3)
                else:
                    texto_borde(d, (bx + bw - 30 - d.textlength(nom, font=fb), by + 30), nom, fb, c_, borde=2)
                    texto_borde(d, (CX + 34, by + 14), num, fa, c_, borde=3)
            texto_borde(d, (CX - d.textlength("-", font=fa) / 2, by + 14), "-", fa, (255, 236, 140, int(255 * a)),
                        borde=3)
        f = fuente("silk", 22)
        texto_borde(d, (CX - d.textlength(cred, font=f) / 2, OY + 1022), cred, f, (230, 230, 235, 255), borde=3)
        if tl > T_PREGUNTA - 0.25:        # se funde a la pregunta
            ov.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * ease((tl - T_PREGUNTA + 0.25) / 0.25)))))
        return fin(lz, t, ov)
    u = tl - T_PREGUNTA
    base = foto(alta(P["manos"][-1]["n"], 0)).filter(ImageFilter.GaussianBlur(14))
    lz = Image.blend(base, Image.new("RGB", (W, H), (0, 0, 0)), 0.55).convert("RGBA")
    d = ImageDraw.Draw(ov)
    k = ease(u / 0.3)
    f = fuente("silkb", 74)
    txt = "¿QUIÉN JUGÓ MEJOR?"
    texto_borde(d, (CX - d.textlength(txt, font=f) / 2, 120 + 30 * (1 - k)), txt, f, (255, 255, 255, int(255 * k)),
                borde=6)
    for j, q in enumerate(ORDEN):          # las dos caras van saliendo de a una, con su apodo
        a = ease((u - 0.25 - 0.16 * j) / 0.3)
        if a <= 0:
            continue
        sz = 260
        ico = icono(q, sz)
        sc = 0.6 + 0.4 * salir(min(1, a))
        im = ico.resize((int(ico.width * sc), int(ico.height * sc)), Image.LANCZOS)
        cx, cy0 = CX + (j - 0.5) * 520, 470
        late = 6 * math.sin(u * 4 + j) if u > 1.4 else 0
        lz.alpha_composite(con_alfa(im, a), (int(cx - im.width / 2), int(cy0 - im.height / 2 + late)))
        f2 = fuente("silkb", 30)
        ap = APODO[q]
        texto_borde(d, (cx - d.textlength(ap, font=f2) / 2, cy0 + 155), ap, f2, COL[q] + (int(255 * a),), borde=3)
        f3 = fuente("silk", 24)
        nm = CORTO[q]
        texto_borde(d, (cx - d.textlength(nm, font=f3) / 2, cy0 + 199), nm, f3, (230, 230, 235, int(255 * a)), borde=3)
    a = ease((u - 1.3) / 0.3)
    if a > 0:
        f = fuente("silkb", 44)
        txt = "DEJÁ TU VOTO EN LOS COMENTARIOS"
        y = 790 + 8 * math.sin(u * 5)
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, y), txt, f, (255, 236, 140, int(255 * a)), borde=5)
        f = fuente("silk", 30)
        txt = "¿Querés la revancha? Suscribite y la jugamos."
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, 870), txt, f, (240, 240, 245, int(255 * ease((u - 1.9) / 0.3))),
                    borde=3)
    f = fuente("silk", 22)
    texto_borde(d, (CX - d.textlength(cred, font=f) / 2, 1022), cred, f, (230, 230, 235, 255), borde=3)
    return fin(lz, t, ov)

def fin(lz, t, ov=None):
    if ov is not None:
        lz.alpha_composite(ov)
    if P.get("clip"): return lz.convert("RGB")          # una mano del Mundial va pegada a otras: sin fundidos
    if t < 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * (1 - t / 0.4)))))
    if t > TOTAL - 0.4:
        lz.alpha_composite(Image.new("RGBA", lz.size, (0, 0, 0, int(255 * min(1, (t - TOTAL + 0.4) / 0.4)))))
    return lz.convert("RGB")

# ------------------------------------------------------------------ audio (estéreo)
def pb(x, k):
    c = np.cumsum(np.insert(np.asarray(x, np.float64), 0, 0)); y = (c[k:] - c[:-k]) / k   # float64: en float32 se pierde el fondo después de unos minutos
    return np.concatenate([y, np.zeros(k - 1)]).astype(np.float32)

def patio(N, desfase):
    """Fondo de patio argentino (pedido 18/12): el ambiente con pajaritos que se generó en ElevenLabs, en loop con
    fundido entre vueltas; cada lado arranca en otro punto para que no suene igual."""
    ruta = os.path.join(REPO, "demo", "truco", "sonidos", "patio_pajaros.mp3")
    assert os.path.exists(ruta), "falta el fondo de patio (demo/truco/sonidos/patio_pajaros.mp3)"
    crudo = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                           capture_output=True, check=True).stdout
    a = np.frombuffer(crudo, np.int16).astype(np.float32) / 32768
    fx = int(1.5 * SR)                                  # fundido de 1,5 s en cada empalme
    paso = len(a) - fx
    out = np.zeros(N + len(a), np.float32)
    rampa = np.ones(len(a), np.float32)
    rampa[:fx] = np.linspace(0, 1, fx)
    rampa[-fx:] = np.linspace(1, 0, fx)
    i = -int(desfase * SR) % paso - paso
    while i < N:
        j0 = max(0, i)
        out[j0:i + len(a)] += (a * rampa)[j0 - i:]
        i += paso
    return out[:N]

def chasquido_puntos():
    """El sonidito del anotador: un toque de madera suave y dos notas cortas, que suben (sutil, siempre igual)."""
    n = int(0.55 * SR)
    tt = np.arange(n) / SR
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(9)
    k = int(0.03 * SR)
    out[:k] += pb(rng.normal(0, 1, k).astype(np.float32), 6) * np.exp(-np.arange(k) / (0.006 * SR)) * 0.5
    for t0, f in ((0.0, 1318.5), (0.09, 1975.5)):
        i0 = int(t0 * SR)
        u = tt[: n - i0]
        out[i0:] += (np.sin(2 * np.pi * f * u) + 0.3 * np.sin(4 * np.pi * f * u)) * np.exp(-u / 0.11) * 0.5
    return out / (np.abs(out).max() + 1e-6)

def musica_menu(dur):
    """18/12 (6): de fondo en el final va la música del menú del sitio de truco (la que generó Valentín), en loop."""
    ruta = os.path.join(REPO, "demo", "truco", "sonidos", "musica_menu.mp3")
    assert os.path.exists(ruta), "falta demo/truco/sonidos/musica_menu.mp3"
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", ruta, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    x = np.frombuffer(raw, np.float32).copy()
    n = int(dur * SR)
    if len(x) < n:                       # loop con un fundido corto en la unión
        xf = int(0.3 * SR)
        out = x.copy()
        while len(out) < n:
            r = np.linspace(0, 1, xf, dtype=np.float32)
            out[-xf:] = out[-xf:] * (1 - r) + x[:xf] * r
            out = np.concatenate([out, x[xf:]])
        x = out
    x = x[:n]
    return x / (np.abs(x).max() + 1e-6)

FONDO = 0.035          # volumen del ambiente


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
                v = v * (0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-6))        # todas las voces al mismo nivel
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
    # 31/12 (Mundial, desde el episodio 2): efectos de la mesa hechos con earshot, varias tomas de cada uno para que dos cartas seguidas no suenen iguales
    MESA = os.path.join(SON, "mesa"); mundial = P.get("clip") and os.environ.get("EPISODIO", "") not in ("", "guion_ep1", "guion_muestra") and os.path.isdir(MESA); turno = {}
    def toma_(k, de):
        if not mundial: return de
        L_ = sorted(f for f in os.listdir(MESA) if f.startswith(k + "_")); i_ = turno.get(k, sum(map(ord, os.environ.get("PARTIDO", "")))); turno[k] = i_ + 1; return son("mesa/" + L_[i_ % len(L_)])
    adel = lambda x: int(np.abs(x).argmax()) / SR if mundial else 0.03          # el golpe de la carta cae justo cuando apoya
    CHASQ = chasquido_puntos()
    for s in SEGS:
        if "tira" in s:
            mezclar(pista, toma_("roce", roce) * (0.10 if mundial else 0.22), s["t_tiro"])
            c_ = toma_("carta", carta_s); mezclar(pista, c_ * (0.5 if mundial else 0.6), s["t_tiro"] + s["d_vuelo"] - adel(c_))
        if s["tipo"] == "reparto":
            for c, (k, ta) in llegada_reparto(s["mano_n"]).items():
                c_ = toma_("carta", carta_s); mezclar(pista, c_ * (0.18 if mundial else 0.22), s["t0"] + ta - 0.01 - adel(c_))
        if s.get("canto") and not s.get("respuesta"):
            mezclar(pista, toma_("golpe", golpe) * (0.28 if mundial else 0.35), s["voz0"] - (0.16 if mundial else 0.05))
        if s["tipo"] == "puntos":            # cuando sube el número del anotador
            mezclar(pista, CHASQ * 0.16, s["t0"] + 0.15)
    # música propia en el final (pedido 18/12)
    c = next((x for x in SEGS if x["tipo"] == "cierre"), dict(t0=1e6))
    m = musica_menu(D_CIERRE + 0.6)
    # más baja (pedido 18/12): por debajo de las voces, entra y sale con fundidos, sin saltos
    m *= np.clip(np.arange(len(m)) / (0.6 * SR), 0, 1)
    m *= np.clip((len(m) - np.arange(len(m))) / (1.8 * SR), 0, 1)
    m *= 0.05 / (np.sqrt(np.mean(m[m != 0] ** 2)) + 1e-6)
    mezclar(pista, m, c["t0"] - 0.15)
    if P.get("clip"): globals()["PARTES"] = (voz.copy(), pista.copy())          # la voz y los efectos por separado, para mundial/mezcla.py
    pista += voz
    # fondo: patio con pajaritos (no murmullo), un poco distinto a cada lado; baja cuando hablan
    env = pb(np.abs(voz), int(0.08 * SR))
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6) if (env > 1e-4).any() else env
    duck = pb(1 - 0.5 * np.clip(env * 1.5, 0, 1), int(0.25 * SR))
    L, R = patio(N, 0.0), patio(N, 7.3)
    for x in (L, R):
        x *= FONDO / (np.sqrt(np.mean(x ** 2)) + 1e-6)
    est = np.stack([pista + L * duck, pista + R * duck], axis=1)
    if P.get("clip"): return pista          # el Mundial mezcla todo junto en mundial/armar.py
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
    if os.environ.get("PLAN"):
        for s in SEGS:
            if s["tipo"] in ("reparto", "cierre"):
                print(f"{int(s['t0'] // 60)}:{s['t0'] % 60:04.1f}", s["tipo"], s.get("mano", ""), s["pts"])
        sys.exit()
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
    if os.environ.get("TRAMO"):            # prueba: solo un tramo "a,b" en segundos, con su audio
        a, b = (float(x) for x in os.environ["TRAMO"].split(","))
        wav = audio()
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-ss", str(a), "-t", str(b - a), "-i", wav,
                               "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
                               "-c:a", "aac", "-shortest", SALIDA], stdin=subprocess.PIPE)
        for nf in range(int(a * FPS), int(b * FPS)):
            ff.stdin.write(cuadro(nf).tobytes())
        ff.stdin.close(); ff.wait(); os.remove(wav)
        sys.exit()
    partes = int(os.environ.get("PARTES", "4"))
    NF = int(TOTAL * FPS)

    def parte(p):
        return f"{SALIDA}.p{p:02d}.mp4"

    def hacer(p):
        a, b = NF * p // partes, NF * (p + 1) // partes
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                               "-pix_fmt", "yuv420p", parte(p)], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write(cuadro(n).tobytes())
        ff.stdin.close()
        assert ff.wait() == 0, f"ffmpeg falló en la parte {p}"

    import multiprocessing as mp
    # SOLO_PARTES=4,5 hace nada más esas partes (varias máquinas a la vez); UNIR=1 junta las que ya están y les pone el audio
    lista = [int(x) for x in os.environ["SOLO_PARTES"].split(",")] if os.environ.get("SOLO_PARTES") else range(partes)
    if not os.environ.get("UNIR"):
        with mp.get_context("fork").Pool(min(len(lista), os.cpu_count())) as pool:
            pool.map(hacer, lista)
    if os.environ.get("SOLO_PARTES"):
        sys.exit()
    wav = audio()
    txt = SALIDA + ".txt"
    open(txt, "w").write("".join(f"file '{os.path.abspath(parte(p))}'\n" for p in range(partes)))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", txt, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SALIDA],
                   check=True)
    for f in [parte(p) for p in range(partes)] + [txt, wav]:
        os.remove(f)
    print("OK", SALIDA, f"{TOTAL:.1f} s")
