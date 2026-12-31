"""Partido de a 6 (20/12, "yanquis contra el resto del mundo"): montaje a 60 fps sobre los renders de render6.py.

Copia de montaje_santi5.py (el de la sexta prueba, aprobado) con lo de a 6:
- Paneles de a tres por equipo (los yanquis a la izquierda, el resto del mundo a la derecha).
- Pica pica: cartel "PICA PICA 1 DE 3 - DEEPSEEK CONTRA GEMINI"; solo los dos que juegan tienen las cartas en su panel;
  en el segundo y el tercer mano a mano no se reparte de nuevo (las cartas ya estaban).
- Señas: primer plano de la cara del que hace la seña, con lo que quiere decir abajo ("SEÑA: ANCHO DE ESPADA") y,
  si un rival la ve, "LA VIO QWEN" con su cara.

  CARPETA_VOCES=a6_partido GUION=lineas_a6 PARTIDO=a6_partido.json R6=/tmp/r6x python3 montaje6.py <voces> <salida.mp4>

Antes (montaje_santi5.py): Partido de a 4, a 30, estilo Santi (18/12, cuarta vuelta).

Pedidos de Valentín del 18/12 01:11 (con capturas del video de Santi), además de los de abajo:
- Aros blancos de las caras finitos, como los de Santi.
- Toma en primera persona cuando un compañero le habla al otro: las cartas del que escucha adelante, el compañero
  enfrente, y arriba del texto "EL CALCULADOR LE HABLA A LA MEMORIOSA".
- La carta se tira como en Santi: aparece boca arriba apenas arriba de su lugar y cae (sin vuelo ni vuelta).
- Arriba, la carta que va ganando cada mano blanca y brillante; las otras, grises y oscurecidas.
- Anotador como el de Santi: papel crema angosto, caras arriba, cuadraditos de a 5, línea entre malas y buenas,
  totales chiquitos abajo. Pasa de 30 (si van 28 y ganan un vale cuatro, queda 32).
- Al anotar: "+N" con el motivo, y si no fue querido lo dice ("FALTA ENVIDO NO QUERIDA"; pedido 19/12).
- Final con música propia (compuesta acá) y una pregunta para que comenten.

Partido a 30 de a 4 (17/12, tercera vuelta).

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
from guion_partido6 import EV, P, EQUIPO
from render6 import (alta, alta_mazo, giro, cu, cam_alta, mazo as mazo_de, GIRO_N, GIRO_FPS, reparto_t, ESCALA, OUT as R6, pov,
                     sena, con_giro, orden_reparto, hora, fondo, cuerpo, cabeza_img, bocas_de, festejo, lenta, N_FEST, N_LENTA, F_TOMAS)
import guion_partido6 as _guion
from partido6 import ganador_baza, rank, GESTO_CARTA

VOCES, SALIDA = sys.argv[1], sys.argv[2]
CARTAS = os.path.join(K, "cartas")
FUENTES = os.path.join(AQUI, "fuentes")
# 19/12: VERT=1 arma el video en vertical de verdad (1080x1920) sobre los renders verticales (render_partido VERT=1)
VERT = bool(os.environ.get("VERT"))
W, H, FPS, SR = (1080, 1920, 60, 48000) if VERT else (1920, 1080, 60, 48000)
COL = {"claude": (238, 122, 66), "gpt": (52, 206, 150), "gemini": (110, 156, 255), "deepseek": (40, 196, 222),
       "qwen": (180, 125, 255), "mistral": (245, 200, 60), "narrador": (255, 255, 255)}
NOMBRE_REAL = {"claude": "Claude", "gpt": "ChatGPT", "gemini": "Gemini", "deepseek": "DeepSeek", "qwen": "Qwen",
               "mistral": "Mistral"}
APODO = {"claude": "EL CALCULADOR", "gpt": "EL CHAMUYERO", "gemini": "LA MEMORIOSA", "deepseek": "EL GASOLERO",
         "qwen": "LA CALLADITA", "mistral": "EL VENTARRÓN", "narrador": "EL RELATOR"}
CORTO = {"claude": "CLAUDE", "gpt": "GPT", "gemini": "GEMINI", "deepseek": "DEEPSEEK", "qwen": "QWEN", "mistral": "MISTRAL"}
EQUIPOS = {"A": ("claude", "gpt", "gemini"), "B": ("deepseek", "qwen", "mistral")}
NOM_EQ = {"A": "LOS YANQUIS", "B": "EL RESTO DEL MUNDO"}
ORDEN = ["claude", "deepseek", "gpt", "qwen", "gemini", "mistral"]
MANOS = {m["n"]: m for m in P["manos"]}
ORDINAL = {1: "PRIMERA", 2: "SEGUNDA", 3: "TERCERA"}

# ------------------------------------------------------------------ geometría y cámaras (las de escena4.py)
JUG = {"claude": (180, 1.5, 1.15, 0.0), "deepseek": (-90, 1.1, .725, -0.56), "gpt": (-90, 1.1, .725, 0.56),
       "qwen": (0, 1.5, 1.15, 0.0), "gemini": (90, 1.1, .725, -0.56), "mistral": (90, 1.1, .725, 0.56)}
MESA_Z = 0.775
TAPA = 0.77
CW, CH = 0.24 * ESCALA, 0.37 * ESCALA
CAMS = {"ALTA": ((-1.95, -2.35, 5.05), (0.0, 0.1, 0.72), 30), "ALTA2": ((2.05, -2.25, 5.05), (0.0, 0.1, 0.72), 30),
        "VERT": ((-3.0, -0.9, 4.9), (-0.25, -0.05, 0.72), 25), "VERT2": ((3.0, -0.9, 4.9), (0.25, -0.05, 0.72), 25)}

def Pw(k, r=None, z=0.0, lat=0.0):
    th = math.radians(JUG[k][0])
    r = JUG[k][1] if r is None else r
    lat = lat + JUG[k][3]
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
    # 22/12: en ronda, como la mesa (igual que escena6.lugar_jugada)
    s = Pw(k)
    a = math.atan2(s[1], s[0])
    ax, ay = 0.64 + 0.02 * i, 0.28 + 0.02 * i
    z = TAPA + 0.003 + 0.0012 * i if ESCALA < 1 else MESA_Z + 0.004 + 0.003 * i
    pos = np.array([ax * math.cos(a) - math.sin(a) * 0.135 * (i - 1), ay * math.sin(a) + math.cos(a) * 0.135 * (i - 1), z])
    return pos, a - math.pi / 2 + math.radians((i - 1) * 5)

def lugar_mano(k):
    if ESCALA < 1:
        return Pw(k, JUG[k][1] - 0.5, TAPA + 0.14, 0.2)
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
        archivo = {"silk": "Silkscreen-Regular.ttf", "silkb": "PixelNegrita.ttf", "vt": "VT323-Regular.ttf"}[nombre]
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
        caja = (125, 455, 875, 1205) if VERT else (585, 125, 1335, 875)     # la cara en el primer plano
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
D_REPARTO = GIRO_N / GIRO_FPS + 0.25
D_CIERRE = 9.0
D_TIRO = 0.33          # 18/12 (6): 10 cuadros del tiro 3D a 30 fps
D_DUELO = 1.9          # 20/12: cartel del segundo y tercer mano a mano de la pica pica
D_SENA = 1.45          # 20/12: primer plano de cada seña

# 23/12 (Valentín, "mejorá algunas escenas"): la carta que define, en cámara lenta: {(mano, número de carta tirada)}
LENTAS = set(getattr(_guion._g, "LENTAS", ()))
FPS_LENTA = 30
D_LENTA = N_LENTA / FPS_LENTA
D_REAC = 0.95          # cara de otro reaccionando, sin hablar

def cara_de(e):
    if e.get("cara"):
        return e["cara"]
    if e.get("respuesta") == "no_quiero" or "son_buenas" in e:
        return "sudor"
    if e.get("respuesta") == "doble" and not (e.get("envido") or e.get("truco")):
        return "sudor"
    if e.get("canto") or e.get("respuesta") == "quiero":
        return "ceja"
    if e.get("final") and e["quien"] in EQUIPOS[P["ganador"]]:
        return "risa"
    if e.get("final"):
        return "enojo"
    return "n"

def giro_hacia(cam, q, a):
    """Para qué lado gira la cabeza q (mirando a la cámara) cuando le habla a a: -1, 0 o 1."""
    if not a or a not in JUG or cam.startswith(("OTS", "POV")):
        return 0
    K_, A_ = Pw(q), Pw(a)
    C_ = Pw(q, JUG[q][1] - 1.45, 0, 0.3)
    a1 = math.atan2(C_[1] - K_[1], C_[0] - K_[0]); a2 = math.atan2(A_[1] - K_[1], A_[0] - K_[0])
    d = (math.degrees(a2 - a1) + 180) % 360 - 180
    return 0 if abs(d) < 15 else 1 if d > 0 else -1

def enfrente(q):
    return ORDEN[(ORDEN.index(q) + 3) % 6]

_alterna = {}
def camara_cara(e, n):
    if VERT:            # 25/12: en vertical, siempre de frente (por arriba del hombro no entran los dos)
        return "CU_" + e["quien"]
    return _camara_cara(e, n)

def _camara_cara(e, n):
    """Primer plano, o por arriba del hombro del rival: en el pica pica se alternan; en la redonda, si le habla al de enfrente."""
    q = e["quien"]
    if e.get("camara"):
        return f"{e['camara']}_{q}"
    if n and MANOS[n]["duelo"] and q in MANOS[n]["act"]:
        _alterna[n] = _alterna.get(n, 0) + 1
        return ("CU_" if _alterna[n] % 2 else "OTS_") + q
    return ("OTS_" if e.get("hacia") == enfrente(q) else "CU_") + q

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
        # en el segundo y el tercer mano a mano de la pica pica no se reparte: solo el cartel de quién juega
        s.update(mano_n=mano, est=0, d=D_REPARTO if con_giro(mano) else D_DUELO)
    elif tp == "sena":
        s.update(d=D_SENA + (0.75 if e["vio"] else 0.0))
    elif tp == "tira" and (mano, est + 1) in LENTAS:
        s.update(d=D_LENTA + 0.55, t_tiro=t, d_vuelo=D_LENTA, plano="lenta")
    elif tp == "tira":
        s.update(d=0.8, t_tiro=t + 0.08, d_vuelo=D_TIRO)
    elif tp == "reac":
        s.update(d=e.get("d", D_REAC), plano="cu")
    elif tp == "festejo":
        s.update(d=e.get("d", 1.7), plano="fest", quien=EQUIPOS[e["eq"]][0])
    elif tp in ("linea", "narra"):
        dv = dur(e)
        pre = 0.12
        if "tira" in e:
            s.update(t_tiro=t + 0.08, d_vuelo=D_TIRO, plano="alta")
            s["d"] = max(1.0, pre + dv + 0.35)
        elif tp == "narra" or (e.get("intro") and e.get("plano")):
            s["plano"] = "intro" if e.get("intro") else "alta"
            s["d"] = pre + dv + 0.45
        elif e.get("piensa"):
            s["plano"] = "alta"
            s["d"] = pre + dv + 0.45
        elif e.get("muestra"):
            s["plano"] = "alta"
            s["d"] = max(3.0, pre + dv + 1.2)          # que se lleguen a ver las cartas
        elif e.get("fest"):
            s["plano"] = "fest"; s["eq"] = e["fest"]
            s["d"] = pre + dv + 0.4
        elif e.get("a"):
            s["plano"] = "pov"
            s["d"] = pre + dv + 0.35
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
        if e.get("motivo") == "se fueron al mazo":
            # 23/12 (Valentín): en qué estaba la mano cuando se fueron
            s["motivo"] = "AL MAZO EN EL " + st["juego"] if st["juego"] else "AL MAZO SIN CANTAR"
        elif e["por"] == "envido":
            # 24/12 (Valentín): toda la cadena, "ENVIDO + REAL ENVIDO QUERIDO", para que se entienda de dónde salen los puntos
            cad = [c_.upper() for c_ in e["cadena"]]
            if "ENVIDO ENVIDO" in cad:
                assert cad[0] == "ENVIDO"; cad = cad[1:]
            s["motivo"] = " + ".join(cad) + ("" if e["querido"] else " NO") + (" QUERIDA" if cad[-1] == "FALTA ENVIDO" else " QUERIDO")
        elif st["noq"]:
            s["motivo"] = NIVEL[st["noq"]] + " NO QUERIDO"
        elif st["juego"]:
            s["motivo"] = st["juego"] + " QUERIDO"
        else:
            s["motivo"] = "LA MANO"
    elif tp == "cierre":
        s["d"] = D_CIERRE
    # estado de cantos
    c = None if e.get("respuesta") else e.get("canto")
    if c:
        if c.startswith("QUIERO "):          # "quiero retruco" acepta lo anterior
            st["juego"] = {"QUIERO RETRUCO": "TRUCO", "QUIERO VALE CUATRO": "RETRUCO"}[c]
        if c == "ENVIDO Y TRUCO":
            st["env"].append("ENVIDO")
        elif "ENVIDO" in c:
            st["env"].append(c)
        st["pend"] = c
    if e.get("respuesta") == "doble":
        assert st.get("pend") == "ENVIDO Y TRUCO", f"respuesta doble sin 'envido y truco' pendiente (evento {i})"
        st["env_q"] = bool(e["envido"])
        if e["truco"]:
            st["juego"] = "TRUCO"
        else:
            st["noq"] = "TRUCO"
        st["pend"] = None
    elif e.get("respuesta"):
        p_ = st.get("pend")
        if p_ in TRUCOS:
            if e["respuesta"] == "quiero":
                st["juego"] = NIVEL[p_]
            else:
                st["noq"] = p_
        elif p_ and "ENVIDO" in p_:
            st["env_q"] = e["respuesta"] == "quiero"
        st["pend"] = None
    # 23/12: qué toma de cara va (hora, cámara, quién, expresión, para dónde gira) y la del que escucha, si se corta a él
    h_ = hora(mano) if mano else 0
    if s.get("plano") == "cu" or (s.get("intro") and s.get("rotulo")):
        cam_ = camara_cara(e, mano)
        s["toma"] = (h_, cam_, e["quien"], cara_de(e), giro_hacia(cam_, e["quien"], e.get("hacia")))
    elif s.get("plano") == "pov":
        s["toma"] = (h_, f"POV_{e['a']}_{e['quien']}", e["quien"], cara_de(e), 0)
    if e.get("oye"):
        q2, pose2 = e["oye"]
        s["toma2"] = (h_, "CU_" + q2, q2, pose2, giro_hacia("CU_", q2, e["quien"]))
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

def boca3(s, t):
    """Tres aperturas de boca según el volumen de la voz: "0" cerrada, "5" a medio abrir, "1" abierta (a 12 por segundo)."""
    if s.get("piensa") or "voz0" not in s:
        return "0"
    rel = t - s["voz0"]
    if rel < 0 or rel > s["dv"] + 0.1:
        return "0"
    env = ENV.get(s["i"])
    k = int(rel * 12) * 2
    if env is None:
        return ("1", "5", "1", "0", "5")[int(rel * 12) % 5]
    v = float(env[k:k + 2].max()) if k < len(env) else 0.0
    return "1" if v > 0.5 else "5" if v > 0.17 else "0"

def energia(s, t):
    """0 a 1: qué tan fuerte viene hablando (suavizado), para que la cabeza acompañe."""
    env = ENV.get(s.get("i"))
    if env is None or "voz0" not in s:
        return 0.0
    k = int((t - s["voz0"]) * 24)
    if k < 0 or k >= len(env):
        return 0.0
    return float(env[max(0, k - 5):k + 1].mean())

def pestanea(k, t):
    """Pestañeo corto (0,13 s) cada tres segundos y pico, a destiempo entre los seis."""
    per = 3.1 + 0.37 * ORDEN.index(k)
    return (t + 1.3 * ORDEN.index(k)) % per < 0.13

_cab, _silueta = {}, {}
def _cabeza(ruta):
    if ruta not in _cab:
        if len(_cab) > 80:
            _cab.clear()
        im = Image.open(ruta).convert("RGBA")
        esc = W / im.width
        if im.size != (W, H):
            im = im.resize((W, H), Image.LANCZOS)
        px, py = json.load(open(ruta[:-4] + ".json")) if os.path.exists(ruta[:-4] + ".json") else (0, 0)
        bb = im.getchannel("A").point(lambda v: 255 if v > 3 else 0).getbbox() or (0, 0, 2, 2)
        # el borde semitransparente viene oscurecido por el render: se afina un poco
        im.putalpha(im.getchannel("A").point(lambda v: min(255, max(0, int((v - 70) * 255 / 150)))))
        if bb[1] == 0:                        # el sombrero se corta con el borde de arriba: se estira, así al moverse no se ve el corte
            c0 = im.crop(bb); al_ = Image.new("RGBA", (c0.width, c0.height + 40))
            al_.paste(c0.crop((0, 0, c0.width, 1)).resize((c0.width, 40)), (0, 0)); al_.paste(c0, (0, 40))
            _cab[ruta] = (al_, (bb[0], -40, bb[2], bb[3]), (px * esc, py * esc))
            return _cab[ruta]
        _cab[ruta] = (im.crop(bb), bb, (px * esc, py * esc))
    return _cab[ruta]

def z_cara(n):
    """25/12 (shorts): la cara sube lo justo para que el nombre del mentón no quede abajo del subtítulo. Se agranda desde
    el borde de abajo (la mesa queda en su lugar): el nombre termina en y=1206 sin zoom y el rótulo de dos líneas
    arranca en 1126 (redonda) o 1190 (pica pica)."""
    if not VERT:
        return 1.02
    return 1.04 if MANOS[n]["duelo"] else 1.13

def inclinacion(t, fa):
    """25/12 (Valentín: la cabeza de un lado para el otro no es humana): se acomoda cada tanto y queda quieta en el medio."""
    per = 3.4
    j = math.floor(t / per + fa)
    u = min(1.0, (t / per + fa - j) * per / 0.55)
    obj = lambda i: ((i * 7919 + int(fa * 100)) % 13 - 6) / 6
    return obj(j - 1) + (obj(j) - obj(j - 1)) * ease(u)

def con_cabeza(base, toma, b, t, en=0.0, habla=False):
    """Pega la cabeza (renderizada aparte) sobre la toma, girando apenas sobre el cuello: 60 cuadros por segundo de verdad."""
    h, cam_, k, pose, gi = toma
    if b == "0" and pestanea(k, t):
        b = "p"
    if b not in bocas_de(pose):
        b = "0"
    ruta = cabeza_img(h, cam_, k, pose, gi, b)
    out = base.copy()
    if not os.path.exists(ruta):
        ImageDraw.Draw(out).text((500, 500), "FALTA " + os.path.basename(ruta), font=fuente("silk", 30), fill=(255, 60, 60))
        return out
    im, bb, (px, py) = _cabeza(ruta)
    fa = 1.7 * ORDEN.index(k)
    amp = 1.0 if habla else 0.5
    ang = amp * (2.1 * math.sin(t * 1.7 + fa) + 1.1 * math.sin(t * 3.3 + 2.1 * fa))
    if VERT:
        ang = 1.3 * amp * inclinacion(t, fa)
    if pose == "risa":
        ang += 1.6 * math.sin(t * 17)                    # se sacude al reírse
    esc = 1 + 0.012 * en
    dy = (5 * en + 0.8 * math.sin(t * 1.1 + fa) if VERT else -7 * en + 2.5 * math.sin(t * 2.3 + fa)) + (5 * abs(math.sin(t * 17)) if pose == "risa" else 0)
    m = 46
    x0, y0 = max(0, bb[0] - m), max(0, bb[1] - m)
    x1, y1 = min(W, bb[2] + m), min(H, bb[3] + m)
    c, sn = math.cos(math.radians(ang)) / esc, math.sin(math.radians(ang)) / esc
    # de la salida (con origen x0,y0) a la imagen recortada (con origen bb)
    ox, oy = x0 - px, y0 - py - dy
    co = (c, sn, c * ox + sn * oy + px - bb[0], -sn, c, -sn * ox + c * oy + py - bb[1])
    cab = im.transform((x1 - x0, y1 - y0), Image.AFFINE, co, Image.BICUBIC)
    out.paste(cab.convert("RGB"), (x0, y0), cab.getchannel("A"))
    rc = cuerpo(h, cam_, k)                    # el cuello y los hombros van adelante: el pelo pasa por atrás
    if os.path.exists(rc):
        cu_, bc, _ = _cabeza(rc)               # solo la silueta (un píxel más chica, sin borde oscuro): los colores son los de la toma
        if rc not in _silueta:
            _silueta[rc] = cu_.getchannel("A").filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
        out.paste(base.crop(bc), (bc[0], bc[1]), _silueta[rc])
    return out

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
    if s["tipo"] in ("linea", "tira", "sena") and s["quien"] in COL and s["quien"] != "narrador":
        return s["quien"]
    return s.get("turno")

# ------------------------------------------------------------------ HUD: paneles de cada pareja
CP = 62 if VERT else 80      # ancho de las cartas de los paneles (de a 6: más chicas, entran tres por lado)
PANEL = {"claude": ("izq", 0), "gpt": ("izq", 1), "gemini": ("izq", 2),
         "deepseek": ("der", 0), "qwen": ("der", 1), "mistral": ("der", 2)}

PARL_W = 30                  # ancho del ícono de parlante (ondas incluidas)

def medidas(n=None):
    """25/12 (shorts de a 6): en vertical, el pica pica lleva dos paneles grandes en una fila; la redonda, seis chicos en tres."""
    if not VERT:
        return dict(cp=CP, sep=8, yc=48, ico=36, pad=9, brillo=10, ysub=1052)
    if n and MANOS[n]["duelo"]:
        return dict(cp=84, sep=8, yc=48, ico=36, pad=7, brillo=4, ysub=1326, y0=1376, paso=0)
    return dict(cp=44, sep=6, yc=37, ico=26, pad=4, brillo=3, ysub=1262, y0=1290, paso=124)

def caja_panel(k, n=None):
    lado, fila = PANEL[k]
    w = 3 * CP + 2 * 8
    if VERT:     # abajo, lejos de los botones; los recuadros (con su brillo) no se tocan: lo controla validar_vertical
        g = medidas(n)
        w = 3 * g["cp"] + 2 * g["sep"]
        y0 = g["y0"] + fila * g["paso"]
        if n and MANOS[n]["duelo"] and k not in MANOS[n]["act"]:
            y0 = g["y0"] + 198          # el que opina sin jugar: su nombre, abajo de los dos que juegan
        return (70 if lado == "izq" else 870 - w), y0, w
    x0 = 26 if lado == "izq" else W - 26 - w
    y0 = 432 + fila * 205
    return x0, y0, w

def panel(lz, k, s, t, quedan, act, hab, pop=None):
    """Apodo con el ícono y las cartas que le quedan, boca arriba."""
    d = ImageDraw.Draw(lz)
    g_ = medidas(s["mano_n"])
    CP, SEP = g_["cp"], g_["sep"]
    x0, y0, w = caja_panel(k, s["mano_n"])
    lado = PANEL[k][0]
    f = fuente("silkb", globals().get("TAM_NOMBRE", 18) if VERT else 20)
    lab = APODO[k]
    ico = icono(k, g_["ico"])
    # 23/12 (Valentín): al lado del apodo, el nombre entre paréntesis, chiquito, para que la gente se oriente
    f2 = fuente("vt", 26 if VERT else 28)          # esta letra tiene minúsculas: "(Claude)"
    lab_n = f" ({NOMBRE_REAL[k]})" if NOMBRE_REAL[k] else ""
    tw1 = d.textlength(lab, font=f)
    tw = tw1 + d.textlength(lab_n, font=f2)
    if lado == "izq":
        xi, xt = x0, x0 + ico.width + 10
    else:
        xi, xt = x0 + w - ico.width, x0 + w - ico.width - 10 - tw
    yc = y0 + g_["yc"]
    hc = int(round(CP * 1.54))
    dyl = (g_["ico"] - 36) // 2 + (1 if g_["ico"] < 36 else 0)          # el nombre, centrado con el ícono
    xp_slot = xt + tw + 12 if lado == "izq" else xt - 12 - PARL_W     # lugar del parlante: siempre dentro del recuadro
    m = MANOS[s["mano_n"]]
    cartas = [c for c in m["cartas"][k] if c in quedan]
    afuera = m["duelo"] and k not in m["act"] and not (s.get("tipo") == "reparto" and con_giro(s["mano_n"]))   # (24/12: en el cartel del 2do y 3er mano a mano, solo los dos que juegan) pica pica: este mano a mano no lo juega
    if afuera:
        if act != k:
            return                  # 24/12: en el pica pica, los que no juegan no tienen panel (el nombre caía sobre las caras)
        cartas = []
    if act == k:      # recuadro de turno: cuadrado, del color del jugador, que late apenas
        pul = 0.5 + 0.5 * math.sin(t * 6)
        pad = g_["pad"]
        abajo = yc + hc if cartas else y0 + g_["ico"] + 4          # sin cartas en la mano: el recuadro abraza solo el nombre
        bx = (int(min(x0, xp_slot)) - pad, y0 - pad, int(math.ceil(max(x0 + w, xp_slot + PARL_W))) + pad, abajo + pad)
        capa = Image.new("RGBA", (bx[2] - bx[0] + 30, bx[3] - bx[1] + 30), (0, 0, 0, 0))
        dc = ImageDraw.Draw(capa)
        dc.rectangle((15, 15, capa.width - 16, capa.height - 16), outline=COL[k] + (int(110 + 60 * pul),), width=g_["brillo"])
        lz.alpha_composite(capa.filter(ImageFilter.GaussianBlur(6 if g_["brillo"] > 5 else 2)), (bx[0] - 15, bx[1] - 15))
        d.rectangle(bx, fill=(0, 0, 0, 90))
        d.rectangle(bx, outline=COL[k] + (255,), width=4)
    lz.alpha_composite(con_alfa(ico, 0.45) if afuera and act != k else ico, (int(xi), int(y0)))
    texto_borde(d, (xt, y0 + 9 + dyl), lab, f, (COL[k] + (110,)) if afuera and act != k else (COL[k] + (255,)), borde=2)
    texto_borde(d, (xt + tw1, y0 + 6 + dyl), lab_n, f2, tuple(COL[k][:3]) + (110 if afuera and act != k else 255,), borde=2)          # 31/12 (Valentín): el nombre de cada IA con su color, no blanco
    if hab and hab != "PIENSA":
        if act == k:
            assert bx[0] <= xp_slot and xp_slot + PARL_W <= bx[2], f"parlante fuera del recuadro de {k}"
        parlante(d, xp_slot, y0 + 11 + dyl, 1.0, (255, 255, 255, 255), t)
    oscuro = act is not None and act != k
    for i, c in enumerate(cartas):
        xx = x0 + i * (CP + SEP) if lado == "izq" else x0 + w - (len(cartas) - i) * (CP + SEP) + SEP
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
CJ = 64 if VERT else 66
def lider(baza):
    """La carta que va ganando esa mano (o la que ganó). Parda entre parejas: ninguna."""
    if not baza:
        return None
    eq, _ = ganador_baza(baza)
    if eq is None:
        return None
    top = max(rank(c) for _, c in baza)
    return next((q, c) for q, c in baza if rank(c) == top)

def jugadas_hud(lz, s, t, jug, baza_viva=None):
    """Arriba a la izquierda, una columna por jugador. Como Santi: la carta que va ganando cada mano, blanca y con
    brillo; las demás de esa mano, grises y oscurecidas."""
    act = MANOS[s["mano_n"]]["act"]
    cols = [k for k in ORDEN if k in act] if len(act) == 2 else ORDEN
    grande = VERT and len(act) == 2          # 25/12: en el pica pica vertical sobra lugar: cartas más grandes
    CJ, paso = (92, 58) if grande else (globals()["CJ"], 40)
    x0, y0 = (W - 70 - (len(cols) * (CJ + 14) - 14), 250) if VERT else (22, 16)
    for j, k in enumerate(cols):
        cx = x0 + j * (CJ + 14)
        ico = icono(k, 30)
        lz.alpha_composite(ico, (int(cx + CJ / 2 - ico.width / 2), y0))
    na = len(act)
    bazas = [jug[i:i + na] for i in range(0, len(jug), na)]
    col = {k: j for j, k in enumerate(cols)}
    for b, bz in enumerate(bazas):
        gana = lider(bz)
        for q, c in bz:
            cx = x0 + col[q] * (CJ + 14)
            y = y0 + 44 + b * paso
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
AW, AH = 186, 404
AX, AY = (70, 250) if VERT else (W - 22 - AW, 14)
PAPEL = (238, 231, 208)
TINTA = (28, 28, 32)
_anot_base = None
def anotador(lz, p, p_ant=None, u=1.0, resalta=None, brillo=0.0):
    """Como el de Santi: papel crema angosto, la pareja arriba en un círculo, cuadraditos de a 5 (cuatro lados y la
    diagonal), una línea entre las malas y las buenas y los totales chiquitos abajo. Lugar para 7 cuadraditos por si
    se pasa de 30 (si van 28 y ganan un vale cuatro quedan 32)."""
    global _anot_base
    if _anot_base is None:
        im = Image.new("RGBA", (AW, AH), PAPEL + (255,))
        d = ImageDraw.Draw(im)
        d.rectangle((AW - 4, 4, AW - 1, AH - 1), fill=(196, 188, 164, 255))       # canto del papel
        d.rectangle((4, AH - 4, AW - 1, AH - 1), fill=(196, 188, 164, 255))
        for i, eq in enumerate("AB"):
            cx = AW / 4 + i * AW / 2 - 2
            for j_, q_ in enumerate(EQUIPOS[eq]):        # las tres caras del equipo
                ic = icono(q_, 24)
                im.alpha_composite(ic, (int(cx - 39 + j_ * 26), 12))
        d.line((AW / 2 - 2, 50, AW / 2 - 2, AH - 38), fill=TINTA + (255,), width=2)
        ym = 50 + 3 * 40 + 8
        d.line((12, ym, AW - 16, ym), fill=TINTA + (255,), width=2)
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
        sz = 26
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
        for g in range(7):
            nn = min(5, max(0, p[eq] - 5 * g))
            na = min(5, max(0, antes - 5 * g))
            if nn:
                cuadradito(cx, 50 + 21 + g * 40 + (16 if g >= 3 else 0), nn, na if p_ant else 5, u)
        if p_ant and p_ant[eq] != p[eq]:        # el número sube de a uno
            num = str(int(round(p_ant[eq] + (p[eq] - p_ant[eq]) * min(1.0, max(0.0, u)))))
            f = fuente("silkb", 26)
        else:
            num = str(p[eq])
            f = fuente("silk", 24)
        tw = d.textlength(num, font=f)
        d.text((cx - tw / 2, AH - 33 - 2 * getattr(f, "sube", 0)), num, font=f, fill=TINTA + (255,))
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
    yy = y if y is not None else (1060 if VERT else 300)
    for txt, col, z in lineas:
        f = fuente("silkb", z)
        tw = d.textlength(txt, font=f)
        borde_x = 70 if VERT else 26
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

ANCHO_SUBT = 760 if VERT else 1160      # vertical: el texto no llega a la columna de botones de TikTok y Shorts
CX_SUBT = CX                              # centro de los subtítulos (vertical: corrido a la izquierda)

def rect_panel(k, n=None):
    """Lo máximo que ocupa el panel de k: nombre, 3 cartas, recuadro de turno con su brillo y el parlante."""
    g_ = medidas(n)
    x0, y0, w = caja_panel(k, n)
    hc = int(round(g_["cp"] * 1.54))
    # 24/12: el largo de verdad del apodo con el nombre entre paréntesis y el parlante (antes quedaba corto)
    d_ = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    largo = g_["ico"] + 10 + 12 + PARL_W + d_.textlength(APODO[k], font=fuente("silkb", 18 if VERT else 20)) + d_.textlength(f" ({NOMBRE_REAL[k]})", font=fuente("vt", 26 if VERT else 28))
    extra = max(0, math.ceil(largo) - w)
    lado = PANEL[k][0]
    g = g_["pad"] + (12 if g_["brillo"] > 5 else 2)                     # pad del recuadro + lo que se ve del brillo
    xa = x0 - g - (0 if lado == "izq" else extra)
    xb = x0 + w + g + (extra if lado == "izq" else 0)
    if n and VERT and MANOS[n]["duelo"] and k not in MANOS[n]["act"]:
        return (xa, y0 - g, xb, y0 + g_["ico"] + 4 + g)
    return (xa, y0 - g, xb, y0 + g_["yc"] + hc + g)

def _pisa(a, b, margen=0):
    return not (a[2] + margen <= b[0] or b[2] + margen <= a[0] or a[3] + margen <= b[1] or b[3] + margen <= a[1])

def validar_vertical(desde, hasta, cortes=()):
    """Pedido de Valentín (20/12): que nunca más se pisen los paneles ni quede un texto cortado en los shorts.
    Frena el render si algo de esto falla."""
    assert VERT
    errores = []
    manos_ = sorted({x["mano_n"] for x in SEGS if x.get("mano_n") and x["t1"] > desde and x["t0"] < hasta
                     and not any(c0 <= x["t0"] and x["t1"] <= c1 for c0, c1 in cortes)})
    fz = fuente("vt", globals().get("TAM_SUBT", (68, 58))[0])
    paso = int(fz.size * 0.92)
    for n in manos_:
        duelo = MANOS[n]["duelo"]
        rs = {k: rect_panel(k, n) for k in (MANOS[n]["act"] if duelo else PANEL)}
        otros = {x["quien"] for x in SEGS if x.get("mano_n") == n and x["tipo"] == "linea" and x["quien"] in PANEL and x["quien"] not in rs}
        for q in otros:                 # los que opinan sin jugar: de a uno, abajo de los dos paneles
            rs2 = dict(rs); rs2[q] = rect_panel(q, n)
            for k in rs:
                if _pisa(rs2[q], rs[k], margen=0):
                    errores.append(f"mano {n}: el nombre de {q} pisa el panel de {k}: {rs2[q]} / {rs[k]}")
            if not en_zona(rs2[q]):
                errores.append(f"mano {n}: el nombre de {q} sale de la zona segura: {rs2[q]}")
        ks = list(rs)
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                if _pisa(rs[a], rs[b], margen=8 if duelo else 0):
                    errores.append(f"mano {n}: los paneles de {a} y {b} se pisan: {rs[a]} / {rs[b]}")
        for k, r in rs.items():
            if not en_zona(r):
                errores.append(f"mano {n}: el panel de {k} sale de la zona segura de TikTok y Shorts: {r}")
        # subtítulos: dos renglones de la letra más grande, con la etiqueta encima
        y1 = medidas(n)["ysub"]
        zona_sub = (CX_SUBT - ANCHO_SUBT / 2, y1 - 2 * paso - 30, CX_SUBT + ANCHO_SUBT / 2, y1 + 12)
        if not en_zona(zona_sub):
            errores.append(f"los subtítulos salen de la zona segura de TikTok y Shorts: {zona_sub}")
        for k, r in rs.items():
            if _pisa(zona_sub, r, margen=4):
                errores.append(f"mano {n}: los subtítulos pisan el panel de {k}: {zona_sub} / {r}")
    for nombre, r in (("anotador", (AX, AY, AX + AW, AY + AH)),
                      ("cartas jugadas", (W - 70 - (6 * (CJ + 14) - 14), 250, W - 70, 250 + 44 + int(CJ * 1.54) + 2 * 40))):
        if not en_zona(r):
            errores.append(f"el {nombre} sale de la zona segura de TikTok y Shorts: {r}")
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

def subt(lz, s, t, etiqueta=True, y1=None):
    """'APODO - HABLA' chiquito (nombre en su color) y el texto que se escribe al ritmo de la voz."""
    q = s["quien"]
    texto = s["texto"]
    if s.get("piensa"):
        texto = f"({texto})"
    canto = s.get("canto") and not s.get("respuesta")
    pal = texto.split()
    d = ImageDraw.Draw(lz)
    if y1 is None:
        y1 = medidas(s["mano_n"])["ysub"] if s.get("mano_n") else (1262 if VERT else 1052)
    f = fuente("vt", globals().get("TAM_SUBT", (68, 58))[0 if canto else 1] if VERT else (62 if canto else 50))
    lns = lineas_texto(d, pal, f, ANCHO_SUBT)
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
        fl = fuente("silkb", globals().get("TAM_QUIEN", 20))
        lab1, lab2 = APODO[q], f" - {verbo}"
        if s.get("a") and not s.get("piensa"):
            ap = APODO[s["a"]]
            lab2 = " LE HABLA " + ("AL " + ap[3:] if ap.startswith("EL ") else "A " + ap)
        tw = d.textlength(lab1 + lab2, font=fl)
        xl, yl = CX_SUBT - tw / 2, y0 - 10 - fl.size - (3 if "TAM_QUIEN" in globals() else 0)
        texto_borde(d, (xl, yl), lab1, fl, COL[q] + (int(255 * a),), borde=4 if "TAM_QUIEN" in globals() else 2)
        texto_borde(d, (xl + d.textlength(lab1, font=fl), yl), lab2, fl, (255, 255, 255, int(255 * a)), borde=4 if "TAM_QUIEN" in globals() else 2)
    for j, (k0, ln) in enumerate(mostrar):
        n = max(0, min(len(ln), vis - k0))
        if n <= 0:
            continue
        frase = " ".join(ln[:n])
        x = CX_SUBT - d.textlength(" ".join(ln), font=f) / 2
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
        if GIRO_FPS >= 30:
            # render nativo a 30 fps y 1080p: cada cuadro se muestra dos veces, sin interpolar (nada se deforma)
            from PIL import Image as _I
            for f in range(GIRO_N):
                _I.open(giro(n, f)).convert("RGB").save(f"{dst}/f{f + 1:04d}.jpg", quality=94)
            open(f"{dst}/listo", "w").write("ok")
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12", "-i", f"{R6}/g_m{n}_%02d.png",
                        "-vf", "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                               "scale=1920:1080:flags=lanczos",
                        "-q:v", "2", f"{dst}/f%04d.jpg"], check=True)
        open(f"{dst}/listo", "w").write("ok")

def cuadro_giro(n, tl):
    dst = giro_dir(n)
    if os.path.exists(f"{dst}/listo"):
        nf = len([f for f in os.listdir(dst) if f.endswith(".jpg")])
        k = min(nf, max(1, int(tl * (GIRO_FPS if GIRO_FPS >= 30 else 60)) + 1))
        return foto(f"{dst}/f{k:04d}.jpg")
    # sin el giro hecho: el cuadro renderizado más cercano, o la toma alta
    f = min(GIRO_N - 1, int(tl * GIRO_FPS))
    if os.path.exists(giro(n, f)):
        return foto(giro(n, f))
    return foto(alta(n, 0))

def llegada_reparto(n):
    """Cuándo cae cada carta en el giro (para que aparezca en el panel de su dueño). De a 6: 18 cartas."""
    m = MANOS[n]
    ordr = orden_reparto(n)
    out = {}
    for j in range(18):
        k = ordr[j % 6]
        idx = j // 6
        rt = (j + 1.5) / 19
        if GIRO_N == 36:
            f = 3 + (GIRO_N - 8) * rt
        else:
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

D_MUESTRA = 2.0        # 24/12: la mano va, el torso se vuelca, agarra las cartas y las pone (60 cuadros)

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

ESC_PRUEBA = float(os.environ.get("ESC_PRUEBA", "1"))
_MASK = {}
def parche(base, js, u):
    """Pega el cuadro del recorte renderizado en 3D (tiro o muestra) sobre la toma, con el borde fundido."""
    d = json.load(open(js))
    if ESC_PRUEBA != 1:                    # renders de prueba más chicos que 1920x1080
        d.update({q_: int(round(d[q_] * ESC_PRUEBA)) for q_ in ("x0", "y0", "x1", "y1")})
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
        cen = d.get("centro")       # 24/12: el medio entre las dos cartas del tanto (una puede haber quedado donde se jugó)
        lejos = d.get("separadas", 0.0)
    else:
        cen, lejos = None, 0.0
    (hx, hy), _ = cam(np.array(cen) if cen else Pw(q, r, TAPA, lat))
    z = zb + max(0.3, 0.55 - 0.5 * max(0.0, lejos - 0.2)) * u              # bien cerca: que se lean las dos cartas del tanto
    return z, xb + (hx / W - xb) * u * 0.95, 0.5 + (hy / H - 0.5) * u * 0.95

def toma_alta(s, t, tl, D):
    """La toma alta de la mano, con el estado de la mesa; empuja despacio (o hacia el que piensa)."""
    n = s["mano_n"]
    est = s["est"] + (1 if "tira" in s and t >= s["t_tiro"] + s["d_vuelo"] else 0)
    cam = CAM[cam_alta(n)]
    base = foto(alta(n, est))
    am = next((x for x in SEGS if x.get("mano_n") == n and x.get("al_mazo")), None)
    if am is not None and SEGS.index(s) > SEGS.index(am) and os.path.exists(alta_mazo(n)):
        base = foto(alta_mazo(n))          # 22/12: se fueron al mazo, las cartas boca abajo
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
    mz = zoom_alta(s, t, tl, D)
    return zoom(base, *mz).convert("RGBA"), cam, mz

def zoom_alta(s, t, tl, D):
    n = s["mano_n"]
    cam, sm = CAM[cam_alta(n)], seg_muestra(n)
    # deriva lenta y continua (depende del tiempo del video, no del segmento): la mesa nunca queda quieta
    zb = 1.03 + 0.025 * math.sin(t * 0.35)
    xb = 0.5 + 0.012 * math.sin(t * 0.23)
    if s.get("piensa"):
        (hx, hy), _ = cam(Pw(s["quien"], None, 1.3))
        u = ease(tl / max(D, 0.5))
        z = zb + 0.14 * u
        cx = xb + (hx / W - xb) * u * 0.9
        cy = 0.5 + (hy / H - 0.5) * u * 0.9
    elif s.get("muestra"):         # se acerca a las dos cartas del tanto, separadas en la mesa
        z, cx, cy = zoom_muestra(s, cam, zb, xb, ease(tl / max(D, 0.5)))
    elif s["tipo"] == "puntos" and sm is not None and SEGS.index(s) > SEGS.index(sm):
        z, cx, cy = zoom_muestra(sm, cam, zb, xb, 1.0)          # sigue en el mismo lugar: sin salto
    elif s["tipo"] == "puntos":    # al contar los puntos la cámara sigue empujando despacio: nada queda congelado
        a, b = s["tramo"]
        u = ease((t - a) / max(b - a, 0.5))
        z = zb + 0.05 * u
        cx, cy = xb + 0.03 * u, 0.5 - 0.02 * u
    else:
        z, cx, cy = zb, xb, 0.5
    return z, cx, cy

def toma_pov(s, t, tl, D):
    """Primera persona del que escucha: sus cartas adelante y el compañero enfrente, hablándole."""
    n, est, oye, habla = s["mano_n"], s["est"], s["a"], s["quien"]
    z = 1.01 + 0.035 * ease(tl / max(D, 0.5))
    im = con_cabeza(foto(pov(n, est, oye, habla)), s["toma"], boca3(s, t), t, energia(s, t), True)
    return zoom(im, z, 0.5, 0.42).convert("RGBA")

def toma_lenta(s, t, tl):
    """La carta que define, de cerca y en cámara lenta, con franjas de cine y sin nada encima."""
    n, k = s["mano_n"], s["est"] + 1
    f = min(N_LENTA - 1, int(tl * FPS_LENTA))
    lz = zoom(foto(lenta(n, k, f)), 1.0 + 0.03 * max(0.0, tl - D_LENTA)).convert("RGBA")
    al = int((150 if VERT else 92) * ease(tl / 0.25))
    d = ImageDraw.Draw(lz)
    d.rectangle((0, 0, W, al), fill=(0, 0, 0, 255)); d.rectangle((0, H - al, W, H), fill=(0, 0, 0, 255))
    return lz

_LADO_PARL = {}
def lado_parlante(s):
    """24/12: de qué lado de la cabeza va el parlante en toda la línea. Nunca encima de un panel, del anotador ni de
    las cartas jugadas en ningún momento de la toma (la cámara se mueve). Si no hay lugar, no va: ya está el del panel."""
    if s.get("muestra"):
        return None                       # "N en mesa": la mirada va a las cartas; el parlante del panel alcanza
    if s["t0"] in _LADO_PARL:
        return _LADO_PARL[s["t0"]]
    k, D = s["quien"], s["t1"] - s["t0"]
    ocupado = [rect_panel(q, s["mano_n"]) for q in JUG if not VERT or q in MANOS[s["mano_n"]]["act"]] + ([(AX, AY, AX + AW, AY + AH), (540, 230, W, 480), (0, 1130, W, H), (870, 0, W, H)]
                                                       if VERT else [(W - 260, 0, W, 430), (0, 0, 520, 300)])
    lugares = {l: True for l in ("arriba", "afuera", "adentro")}
    for i in range(9):
        t = s["t0"] + D * i / 8
        mz = zoom_alta(s, t, t - s["t0"], D)
        for l in lugares:
            x, y = lugar_parlante(CAM[cam_alta(s["mano_n"])], mz, k, l)
            c = (x - 45, y - 60, x + 45, y + 10)
            if any(_pisa(c, o) for o in ocupado) or c[1] < 4 or c[0] < 4 or c[2] > W - 4:
                lugares[l] = False
    cz = _cam_zoom(CAM[cam_alta(s["mano_n"])], zoom_alta(s, s["t0"], 0, D))
    orden = ["afuera", "arriba"] if cz(cabeza(k))[0][1] > H * 0.25 else ["arriba", "afuera"]
    if not s.get("muestra"):
        orden.append("adentro")          # adentro caería sobre las cartas del tanto
    _LADO_PARL[s["t0"]] = next((l for l in orden if lugares[l]), None)
    return _LADO_PARL[s["t0"]]

def lugar_parlante(cam, mz, k, lado):
    cz = _cam_zoom(cam, mz)
    if lado == "arriba":
        return cz(cabeza(k))[0]
    (xh, yh), _ = cz(Pw(k, JUG[k][1], 1.62))
    dx = 150 if xh > W / 2 else -150
    return xh + (dx if lado == "afuera" else -dx), yh + 40

def parlante_cabeza(lz, cam, mz, s, t):
    lado = lado_parlante(s)
    if lado is None:
        return
    x, y = lugar_parlante(cam, mz, s["quien"], lado)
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
        m = MANOS[n]
        if m["duelo"]:
            a_, b_ = m["act"]
            lin = [(f"PICA PICA {m['duelo']} DE 3", (255, 236, 140), 30), (f"{CORTO[a_]} CONTRA {CORTO[b_]}", (255, 255, 255), 24)]
        else:
            lin = [("REDONDA", (255, 236, 140), 30), (f"REPARTE {CORTO[m['reparte']]}", (255, 255, 255), 22)]
        if not con_giro(n):        # 2do y 3er mano a mano: la mesa como quedó, y el cartel de quién juega
            lz, cam, mz = toma_alta(s, t, tl, D)
            hud(ov, dict(s, turno=None), t, pts)
            aviso(ov, lin, tl, D)
            return fin(lz, t, ov)
        lz = cuadro_giro(n, tl).copy().convert("RGBA")
        lleg = llegada_reparto(n)
        pop = {c: (tl - ta) / 0.35 for c, (k, ta) in lleg.items() if 0 <= tl - ta < 0.35}
        quedan = {c for c, (k, ta) in lleg.items() if tl >= ta}
        hud(ov, dict(s, turno=None), t, pts, pop=pop, quedan=quedan, jug=[])
        aviso(ov, lin, tl, D)   # 22/12: arriba de los paneles (en 470 pisaba al Calculador)
        return fin(lz, t, ov)
    if tp == "sena":
        return cuadro_sena(s, t, tl, D, ov, pts)
    plano = s.get("plano", "alta")
    if plano == "lenta" and tp == "tira":
        return fin(toma_lenta(s, t, tl), t)
    if plano == "fest":
        lz = zoom(foto(festejo(hora(n), s["eq"], int(tl * 24) % N_FEST)), 1.0 + 0.05 * tl / D).convert("RGBA")
        if tp == "linea":
            subt(ov, s, t)
        return fin(lz, t, ov)
    if tp == "reac":
        lz = zoom(con_cabeza(foto(fondo(*s["toma"][:3])), s["toma"], "1" if s["toma"][3] == "risa" else "0", t), z_cara(n) + 0.05 * tl / D, cy=1.0 if VERT else 0.5).convert("RGBA")
        hud(ov, s, t, pts)
        return fin(lz, t, ov)
    if tp == "linea" and plano == "cu":
        q = s["quien"]
        # si la línea es larga, a mitad de camino se ve la cara del que escucha
        corta = "toma2" in s and t > s["voz0"] + 0.55 * s["dv"]
        tm = s["toma2"] if corta else s["toma"]
        base = con_cabeza(foto(fondo(*tm[:3])), tm, "0" if corta else boca3(s, t), t, 0 if corta else energia(s, t), not corta)
        z = z_cara(n) + 0.03 * tl / D
        dx, flash = 0, False
        if s.get("canto") and not s.get("respuesta"):
            z += 0.09 * max(0, 1 - tl / 0.22)
            flash = tl < 3 / FPS
            if tl < 0.3:
                dx = 12 * math.sin(tl * 90) * (1 - tl / 0.3)
        lz = zoom(base, z, cy=1.0 if VERT else 0.5, dx=dx).convert("RGBA")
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
        parlante_cabeza(lz, cam, mz, s, t)
    viva = s if tp == "baza" else None
    hud(ov, s, t, pts, p_ant, u_p, baza_viva=viva)
    if tp == "baza":
        if s["gana"] == "parda":
            aviso(ov, [(f"{ORDINAL[s['n']]} MANO: PARDA", (255, 236, 140), 26)], tl, D, der=False)
        else:
            g = s["jugador"]
            aviso(ov, [(f"{ORDINAL[s['n']]} MANO:", (255, 255, 255), 22), (f"{NOM_EQ[s['gana']]}", COL[g], 26)],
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

def cuadro_sena(s, t, tl, D, ov, pts):
    """20/12 (de a 6): la seña, en primer plano. La cara arranca quieta y hace el gesto; abajo, lo que quiere decir.
    Si un rival la ve, aparece su cara: "LA VIO QWEN"."""
    q, g = s["quien"], s["gesto"]
    ruta = sena(q, g if tl >= 0.22 else "n", hora(s["mano_n"]))
    z = (1.155 if VERT else 1.0) + 0.04 * tl / D          # en vertical, la cara sube: el nombre del mentón queda libre
    if tl >= 0.22 and tl < 0.34:             # el gesto entra con un empujoncito
        z += 0.03 * (1 - (tl - 0.22) / 0.12)
    lz = zoom(foto(ruta), z, cy=1.0 if VERT else 0.5).convert("RGBA")
    hud(ov, s, t, pts)
    d = ImageDraw.Draw(ov)
    a = ease((tl - 0.2) / 0.2) * (1 - ease((tl - D + 0.2) / 0.2))
    if a > 0:
        fl = fuente("silkb", 22)
        lab1, lab2 = APODO[q], (" - HACE UNA SEÑA DE MENTIRA" if s.get("mentira") else " - LE HACE UNA SEÑA A SUS COMPAÑEROS")
        if VERT:
            while d.textlength(lab1 + lab2, font=fl) > ANCHO_SUBT:
                fl = fuente("silkb", fl.size - 1)
        tw = d.textlength(lab1 + lab2, font=fl)
        x, y = CX - tw / 2, 1150 if VERT else 930
        texto_borde(d, (x, y), lab1, fl, COL[q] + (int(255 * a),), borde=2)
        texto_borde(d, (x + d.textlength(lab1, font=fl), y), lab2, fl, (255, 255, 255, int(255 * a)), borde=2)
        f = fuente("vt", 64)
        txt = ("SEÑA: " + GESTO_CARTA[g] + (" (NO LO TIENE)" if s.get("mentira") else "")).upper()
        if VERT:            # que entre lejos de los botones
            while d.textlength(txt, font=f) > ANCHO_SUBT:
                f = fuente("vt", f.size - 2)
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, 1186 if VERT else 966), txt, f, (255, 236, 140, int(255 * a)), borde=4)
    if s.get("vio"):
        av = ease((tl - 0.9) / 0.25) * (1 - ease((tl - D + 0.2) / 0.2))
        if av > 0:
            # 22/12: si la vieron dos, aparecen los dos ("LA VIERON QWEN Y DEEPSEEK")
            vs = s["vio"]
            icos = [icono(r_, 74) for r_ in vs]
            f = fuente("silkb", 30)
            txt = ("LA VIO " if len(vs) == 1 else "LA VIERON ") + " Y ".join(CORTO[r_] for r_ in vs)
            tw = d.textlength(txt, font=f)
            iw = sum(i.width for i in icos) + 8 * (len(icos) - 1)
            x = CX - (iw + 16 + tw) / 2
            if VERT:                             # arriba, al lado del anotador: no tapa los ojos ni las cejas
                x = max(x, AX + AW + 18)
            y = (330 if VERT else 160) + int(10 * (1 - ease_out((tl - 0.9) / 0.3)))
            xi = x
            for ico in icos:
                ov.alpha_composite(con_alfa(ico, av), (int(xi), y)); xi += ico.width + 8
            texto_borde(d, (x + iw + 16, y + 20), txt, f, COL[vs[0]] + (int(255 * av),), borde=3)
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
    capa = Image.new("RGBA", (W, H), (0, 0, 0, int((0 if "SIN_OSCURO" in globals() else 150) * k)))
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
    b1, b2, b3 = globals().get("TAM_MAS", (76, 26, 28)); gr = b1 > 76
    f1, f2, f3 = fuente("silkb", b1), fuente("silkb", b2), fuente("silk", b3)
    t1 = f"+{s['suma']}"
    t2 = NOM_EQ[eq]
    # 19/12 (Valentín): se tiene que distinguir si fue querido o no ("FALTA ENVIDO NO QUERIDA", "TRUCO NO QUERIDO")
    t3 = s.get("motivo", "") or ("ENVIDO" if s["por"] == "envido" else "LA MANO")
    if VERT:     # el anotador está a la izquierda: el texto va a su derecha
        xl, yl = AX + AW + 34 - dx, AY + 300          # 25/12: abajo de las cartas jugadas, que si no las pisa
        texto_borde(d, (xl, yl), t1, f1, col + (int(255 * al),), borde=5)
        while gr and d.textlength(t3, font=f3) > 800 - xl: f3 = fuente("silk", f3.size - 1)
        texto_borde(d, (xl, yl + (134 if gr else 100)), t2, f2, (255, 255, 255, int(255 * al)), borde=4 if gr else 3)
        texto_borde(d, (xl, yl + (182 if gr else 140)), t3, f3, (255, 236, 140, int(255 * al)), borde=4 if gr else 3)
        return
    texto_borde(d, (xr - d.textlength(t1, font=f1), AY + 60), t1, f1, col + (int(255 * al),), borde=5)
    texto_borde(d, (xr - d.textlength(t2, font=f2), AY + 160), t2, f2, (255, 255, 255, int(255 * al)), borde=3)
    texto_borde(d, (xr - d.textlength(t3, font=f3), AY + 200), t3, f3, (255, 236, 140, int(255 * al)), borde=3)

def intro(s, t, tl, D, ov):
    if s.get("rotulo"):
        q = s["quien"]
        base = con_cabeza(foto(fondo(*s["toma"][:3])), s["toma"], boca3(s, t), t, energia(s, t), True)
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
    texto_borde(d, (x + 124, y + 114), "EQUIPO: " + NOM_EQ[eq], fuente("silk", 24), (230, 230, 235, 255), borde=3)
    lz.alpha_composite(con_alfa(capa, a))

_confeti = None
def confeti(lz, tl, cols):
    """Papelitos de los colores de la pareja que ganó, que caen y giran."""
    global _confeti
    if _confeti is None:
        rng = np.random.default_rng(5)
        _confeti = [(rng.uniform(0, W), rng.uniform(-900, -20), rng.uniform(260, 520), rng.uniform(-60, 60),
                     rng.uniform(0, 6.3), rng.uniform(5, 11), rng.integers(len(cols)), rng.uniform(8, 16))
                    for _ in range(170)]
    d = ImageDraw.Draw(lz)
    for x, y, v, dx, fase, giro_, ci, sz in _confeti:
        yy = y + v * tl
        if yy > H + 20:
            continue
        xx = x + dx * tl + 18 * math.sin(fase + tl * 3)
        w_ = sz * abs(math.cos(fase + tl * giro_)) + 2
        d.rectangle((xx - w_ / 2, yy - sz * 0.35, xx + w_ / 2, yy + sz * 0.35), fill=cols[ci] + (255,))

T_PREGUNTA = 3.6
def cierre(s, t, ov):
    """Final: festejo de los que ganaron (con papelitos y música propia) y después la pregunta para comentar."""
    tl = t - s["t0"]
    OY = 420 if VERT else 0       # vertical: todo el cartel baja al centro de la pantalla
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
            r = 125
            cara = (foto(cu(q, "sonrisa", 0)).crop((100, 430, 900, 1230)) if VERT else
                    foto(cu(q, "sonrisa", 0)).crop((960 - 330, 60, 960 + 330, 720))).resize((2 * r, 2 * r), Image.LANCZOS)
            masc = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(masc).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            circ = Image.new("RGBA", (2 * r, 2 * r), (0, 0, 0, 0))
            circ.paste(cara.convert("RGBA"), (0, 0), masc)
            cx = CX + (j - (len(g) - 1) / 2) * 330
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
            f = fuente("silkb", 60 if VERT else 70)
            txt = f"GANAN {NOM_EQ[eqg]}"
            texto_borde(d, (CX - d.textlength(txt, font=f) / 2, OY + 590 + 16 * (1 - a)), txt, f,
                        (255, 255, 255, int(255 * a)), borde=5)
        a = ease((tl - 0.85) / 0.4)
        if a > 0:          # el resultado: una franja con las dos parejas
            bw, bh, by = (800 if VERT else 940), 92, OY + 712
            bx = CX - bw / 2
            franja = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
            df = ImageDraw.Draw(franja)
            df.rectangle((0, 0, bw - 1, bh - 1), fill=(14, 14, 20, int(215 * a)))
            df.rectangle((0, 0, 7, bh - 1), fill=COL[EQUIPOS[eqg][0]] + (int(255 * a),))
            df.rectangle((bw - 8, 0, bw - 1, bh - 1), fill=COL[EQUIPOS[eqp][0]] + (int(255 * a),))
            ov.alpha_composite(franja, (int(bx), by))
            fa, fb = fuente("silkb", 54), fuente("silk", 21)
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
    f = fuente("silkb", 52 if VERT else 74)
    txt = "¿QUIÉN JUGÓ MEJOR?"
    texto_borde(d, (CX - d.textlength(txt, font=f) / 2, (430 if VERT else 120) + 30 * (1 - k)), txt, f, (255, 255, 255, int(255 * k)),
                borde=6)
    for j, q in enumerate(EQUIPOS["A"] + EQUIPOS["B"]):    # las seis caras van saliendo de a una, con su apodo
        a = ease((u - 0.25 - 0.13 * j) / 0.3)
        if a <= 0:
            continue
        sz = 170
        ico = icono(q, sz)
        sc = 0.6 + 0.4 * salir(min(1, a))
        im = ico.resize((int(ico.width * sc), int(ico.height * sc)), Image.LANCZOS)
        if VERT:     # en dos filas de a dos
            cx, cy0 = CX + ((j % 2) - 0.5) * 440, 700 + (j // 2) * 330
        else:
            cx, cy0 = CX + (j - 2.5) * 300, 470
        late = 6 * math.sin(u * 4 + j) if u > 1.4 else 0
        lz.alpha_composite(con_alfa(im, a), (int(cx - im.width / 2), int(cy0 - im.height / 2 + late)))
        f2 = fuente("silkb", 24)
        ap = APODO[q]
        texto_borde(d, (cx - d.textlength(ap, font=f2) / 2, cy0 + 110), ap, f2, COL[q] + (int(255 * a),), borde=3)
        f3 = fuente("silk", 24)
        nm = CORTO[q]
        texto_borde(d, (cx - d.textlength(nm, font=f3) / 2, cy0 + 148), nm, f3, (230, 230, 235, int(255 * a)), borde=3)
    a = ease((u - 1.3) / 0.3)
    if a > 0:
        f = fuente("silkb", 31 if VERT else 44)
        txt = "DEJÁ TU VOTO EN LOS COMENTARIOS"
        y = (1330 if VERT else 790) + 8 * math.sin(u * 5)
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, y), txt, f, (255, 236, 140, int(255 * a)), borde=5)
        f = fuente("silk", 26 if VERT else 30)
        txt = "¿Querés la revancha? Suscribite y la jugamos."
        texto_borde(d, (CX - d.textlength(txt, font=f) / 2, 1400 if VERT else 870), txt, f, (240, 240, 245, int(255 * ease((u - 1.9) / 0.3))),
                    borde=3)
    f = fuente("silk", 22)
    texto_borde(d, (CX - d.textlength(cred, font=f) / 2, 1470 if VERT else 1022), cred, f, (230, 230, 235, 255), borde=3)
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
    c = np.cumsum(np.insert(np.asarray(x, np.float64), 0, 0)); y = (c[k:] - c[:-k]) / k   # float64: en float32 se pierde el fondo después de unos minutos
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

def _cuerda(f0, d, sr=SR, brillo=0.5, rng=np.random.default_rng(1)):
    """Cuerda punteada (Karplus-Strong): suena a guitarra criolla."""
    n = int(d * sr)
    p = max(2, int(sr / f0))
    buf = rng.uniform(-1, 1, p).astype(np.float32)
    buf = pb(buf, 2) * (1 - brillo) + buf * brillo
    out = np.zeros(n, np.float32)
    for i in range(n):
        j = i % p
        out[i] = buf[j]
        buf[j] = 0.4985 * (buf[j] + buf[(j + 1) % p])
    return out

def musica_final(dur):
    """Milonga corta en La menor, compuesta acá: guitarra (rasgueo 3-3-2), bajo y una melodía arriba.
    Am | E7 | Dm | E7 | Am (acorde largo al final)."""
    bpm = 140
    neg = 60 / bpm
    N = int(dur * SR)
    out = np.zeros(N, np.float32)
    nota = lambda m: 440 * 2 ** ((m - 69) / 12)
    ac = {"Am": [57, 60, 64, 69], "E7": [56, 59, 62, 64], "Dm": [57, 62, 65, 69]}
    bajo = {"Am": 45, "E7": 40, "Dm": 38}
    comp = ["Am", "E7", "Dm", "E7", "Am"]
    mel = [(76, 0, 1.5), (74, 1.5, .5), (72, 2, 1), (71, 3, 1), (68, 4, 1.5), (71, 5.5, .5), (74, 6, 1), (76, 7, 1),
           (77, 8, 1.5), (76, 9.5, .5), (74, 10, 1), (72, 11, 1), (71, 12, 1.5), (72, 13.5, .5), (71, 14, 1),
           (68, 15, 1), (69, 16, 3)]
    def poner(x, t0, vol):
        i0 = int(t0 * SR); i1 = min(N, i0 + len(x))
        if 0 <= i0 < N:
            out[i0:i1] += x[:i1 - i0] * vol
    for b, c in enumerate(comp):
        t0 = b * 4 * neg
        if b == len(comp) - 1:          # acorde final, arpegiado
            for j, m in enumerate(ac[c] + [76]):
                poner(_cuerda(nota(m), 2.6), t0 + j * 0.05, 0.22)
            poner(_cuerda(nota(bajo[c]), 2.6, brillo=0.2), t0, 0.5)
            break
        for k_, golpe in enumerate((0, 1.5, 3)):          # 3-3-2
            tt = t0 + golpe * neg
            for j, m in enumerate(ac[c]):
                poner(_cuerda(nota(m), 0.9), tt + j * 0.012, 0.16 if k_ else 0.2)
        poner(_cuerda(nota(bajo[c]), 1.2, brillo=0.2), t0, 0.5)
        poner(_cuerda(nota(bajo[c] + 7), 0.9, brillo=0.2), t0 + 1.5 * neg, 0.36)
        poner(_cuerda(nota(bajo[c]), 0.9, brillo=0.2), t0 + 3 * neg, 0.36)
    for m, b0, ln in mel:
        x = _cuerda(nota(m), ln * neg + 0.4, brillo=0.7)
        poner(x, b0 * neg, 0.28)
    # golpe de caja en el 1 de cada compás (bombo: ruido grave corto)
    rng = np.random.default_rng(4)
    for b in range(len(comp) - 1):
        k = int(0.18 * SR)
        x = pb(rng.normal(0, 1, k).astype(np.float32), 30) * np.exp(-np.arange(k) / (0.05 * SR)).astype(np.float32)
        poner(x / (np.abs(x).max() + 1e-6), b * 4 * neg, 0.3)
    out = pb(out, 2)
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
    CHASQ = chasquido_puntos()
    for s in SEGS:
        if "tira" in s:
            mezclar(pista, roce * 0.22, s["t_tiro"])
            mezclar(pista, carta_s * 0.6, s["t_tiro"] + s["d_vuelo"] - 0.03)
            if s.get("plano") == "lenta":      # 23/12: un soplido grave que crece y un golpe sordo cuando la carta toca la mesa
                n_ = int(D_LENTA * SR); u_ = np.arange(n_) / n_
                sop = pb(pb(np.random.default_rng(3).normal(0, 1, n_).astype(np.float32), 60), 40)
                mezclar(pista, sop / (np.abs(sop).max() + 1e-6) * (u_ ** 2) * 0.22, s["t0"])
                tb = np.arange(int(0.7 * SR)) / SR
                mezclar(pista, (np.sin(2 * np.pi * (46 * tb + 9 * np.exp(-tb * 18))) * np.exp(-tb * 6)).astype(np.float32) * 0.5,
                        s["t_tiro"] + D_LENTA - 0.04)
        if s["tipo"] == "reparto" and con_giro(s["mano_n"]):   # 22/12: en el pica pica 2 y 3 no se reparte
            for c, (k, ta) in llegada_reparto(s["mano_n"]).items():
                mezclar(pista, carta_s * 0.22, s["t0"] + ta - 0.04)
        if s.get("canto") and not s.get("respuesta"):
            mezclar(pista, golpe * 0.35, s["voz0"] - 0.05)
        if s["tipo"] == "puntos":            # cuando sube el número del anotador
            mezclar(pista, CHASQ * 0.16, s["t0"] + 0.15)
    # música propia en el final (pedido 18/12)
    c = next(x for x in SEGS if x["tipo"] == "cierre")
    m = musica_menu(D_CIERRE + 0.6)
    # más baja (pedido 18/12): por debajo de las voces, entra y sale con fundidos, sin saltos
    m *= np.clip(np.arange(len(m)) / (0.6 * SR), 0, 1)
    m *= np.clip((len(m) - np.arange(len(m))) / (1.8 * SR), 0, 1)
    m *= 0.05 / (np.sqrt(np.mean(m[m != 0] ** 2)) + 1e-6)
    mezclar(pista, m, c["t0"] - 0.15)
    pista += voz
    # fondo: patio con pajaritos (no murmullo), un poco distinto a cada lado; baja cuando hablan
    env = pb(np.abs(voz), int(0.08 * SR))
    env = env / (np.percentile(env[env > 1e-4], 95) + 1e-6) if (env > 1e-4).any() else env
    duck = pb(1 - 0.5 * np.clip(env * 1.5, 0, 1), int(0.25 * SR))
    L, R = patio(N, 0.0), patio(N, 7.3)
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
    if os.environ.get("TOMAS"):            # TOMAS=1: escribe lo que render6 tiene que renderizar (partidos/<x>_tomas.json)
        caras = sorted({x[k_] for x in SEGS for k_ in ("toma", "toma2") if k_ in x})
        T_ = dict(caras=[list(x) for x in caras],
                  povs=[list(x) for x in sorted({(x["mano_n"], x["est"], x["a"], x["quien"]) for x in SEGS if x.get("plano") == "pov"})],
                  lentas=sorted([list(x) for x in LENTAS]),
                  festejos=[list(x) for x in sorted({(hora(x["mano_n"]), x["eq"]) for x in SEGS if x.get("plano") == "fest"})])
        json.dump(T_, open(F_TOMAS, "w"))
        print({k_: len(v) for k_, v in T_.items()}, "->", F_TOMAS); sys.exit()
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
    NF = int(min(TOTAL, float(os.environ.get("HASTA", TOTAL))) * FPS)      # HASTA=4: prueba corta
    # 24/12: el montaje se reparte en varias máquinas. TROZO=k/n: solo la imagen de esa parte (SALIDA.kk.mp4);
    # UNIR=n: junta las n partes que ya están y le pone el sonido
    F0, F1 = 0, NF
    trozo, unir = os.environ.get("TROZO"), os.environ.get("UNIR")
    if trozo:
        k_, n_ = (int(x) for x in trozo.split("/"))
        F0, F1 = NF * k_ // n_, NF * (k_ + 1) // n_
    wav = None if trozo else audio()
    import multiprocessing as mp
    def hacer(p):
        a, b = F0 + (F1 - F0) * p // partes, F0 + (F1 - F0) * (p + 1) // partes
        out = f"{SALIDA}.p{p}.mp4"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                               f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                               "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for n in range(a, b):
            ff.stdin.write(cuadro(n).tobytes())
        ff.stdin.close(); ff.wait()
        return out
    if unir:
        outs = [f"{SALIDA}.{k_:02d}.mp4" for k_ in range(int(unir))]
        assert all(os.path.exists(o) for o in outs), [o for o in outs if not os.path.exists(o)]
    else:
        with mp.get_context("fork").Pool(partes) as pool:
            outs = pool.map(hacer, range(partes))
    lista = SALIDA + ".txt"
    open(lista, "w").write("".join(f"file '{os.path.abspath(o)}'\n" for o in outs))
    if trozo:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy",
                        f"{SALIDA}.{k_:02d}.mp4"], check=True)
        for o in outs + [lista]:
            os.remove(o)
        print("OK trozo", trozo); sys.exit()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", SALIDA],
                   check=True)
    for o in outs + [lista, wav]:
        os.remove(o)
    print("OK", SALIDA, f"{TOTAL:.1f} s")
