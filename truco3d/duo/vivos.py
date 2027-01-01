"""Shorts "vivos" (31/12). Valentín: "hacer los shorts más piola... analizá los que más visitas tuvieron y generá todos así".
Segunda versión (31/12, después de la revisión de un editor de shorts). La plantilla de cada uno:
  1. grito: la cara del que hace el canto fuerte, con la boca ya abierta en el cuadro 0;
  2. secreto: la carta (o el tanto) que decide, en grande, sobre su dueño, y "EL OTRO NO LO SABE" sobre el que juega contra eso;
  3. la mano sin huecos: cada réplica recortada a lo que dura la voz, cada carta de cerca, cuánto se juega en cada canto y el envido anotado apenas se define;
  4. remate: silencio, la carta que define a velocidad normal, el golpe y el relato pegados, el "+N" arriba sin oscurecer nada;
  5. la cara del que pierde y, para terminar, la misma cara del principio con una pregunta corta: el final empalma con el grito.
Sirve para el mano a mano y para las manos del Mundial (LUGAR=salon). Vertical de verdad.

  vivos.sh <id> ver | segs | probar | plan | fondos i/n | actores i/n | algunos 0.5,9 | cuadros 0.3,5,12 | montar | portada
Los tiempos de vivos.json son segundos de la mano (vivos.sh <id> ver los lista): cada uno es el comienzo de una toma."""
import json, math, os, subprocess, sys, time
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI); os.environ["VERT"] = "1"
VOCES, SAL, MODO, ID = sys.argv[1:5]; ARG = sys.argv[5] if len(sys.argv) > 5 else "0/1"
sys.argv = ["vivos.py", VOCES, SAL, "nada"]
import numpy as np
import partido as X
from PIL import Image, ImageDraw, ImageFilter
M, FPS, SR = X.M, X.FPS, X.M.SR          # FPS es la grilla de tiempos (240): cada cuadro del video se renderiza en su instante justo, también en los tramos acelerados
_nom = lambda x: {k: _nom(v) for k, v in x.items()} if isinstance(x, dict) else [_nom(v) for v in x] if isinstance(x, list) else x.replace("{A}", M.CORTO["claude"].upper()).replace("{B}", M.CORTO["gpt"].upper()) if isinstance(x, str) else x
C = _nom(next(c for c in json.load(open(f"{AQUI}/vivos.json", encoding="utf-8")) if c["id"] == ID))
X.interfaz.una_letra(M); X.interfaz.leible(M); SALON = os.environ["LUGAR"] == "salon"; X.LAZO = 12; M.P["clip"] = True; M.SIN_OSCURO = True
D_FIN, D_SEC, D_PIERDE, D_MAS, V_CARTA, V_BAZA = 1.0, 1.25, 0.85, 1.05, 1.5, 2.6
OTRO, eps = X.OTRO, 1e-6


def seg(t0):
    s = min(M.SEGS, key=lambda s: abs(s["t0"] - t0)); assert abs(s["t0"] - t0) < 0.03, f"{ID}: en {t0} no empieza ninguna toma (la más cerca: {s['t0']:.2f})"; return s


def oido(s):
    """(dónde empieza, cuánto dura) lo que de verdad se oye de una línea: los audios traen silencio en las puntas."""
    if "_oido" not in s:
        v = M.leer_voz(s["i"])
        if v is None: s["_oido"] = (0.0, s["dv"])
        else:
            q = int(0.02 * SR); e = np.sqrt(np.convolve(v ** 2, np.ones(q) / q, "same")); on = np.flatnonzero(e > 0.035 * e.max()); s["_oido"] = (on[0] / SR, (on[-1] - on[0]) / SR)
        k = C.get("corta", {}).get(str(round(s["t0"], 2)))          # una frase que solo se entiende dentro del episodio se corta en la pausa
        if k:
            if "dura" not in k: a = int((s["_oido"][0] + 0.45) * SR); m = int(0.09 * SR); k["dura"] = next(j for j in range(a, len(e) - m, 240) if e[j:j + m].max() < 0.10 * e.max()) / SR - s["_oido"][0] + 0.03
            s["_oido"] = (s["_oido"][0], k["dura"]); s["texto"] = k["texto"]; s["dv"] = s["_oido"][0] + k["dura"]
    return s["_oido"]


# ---------------------------------------------------------------- el envido se anota apenas se define
FRIO = seg(C["frio"]); QUIEN = FRIO["quien"]; N_MANO = FRIO["mano_n"]
A, B = C["tramos"][0][0], C["tramos"][-1][1]
MANO = [s for s in M.SEGS if s.get("mano_n") == N_MANO and s["t0"] >= A - 0.02 and s["tipo"] != "reparto"]


def anotar_envido():
    E = next((s for s in M.SEGS if s.get("mano_n") == N_MANO and s["tipo"] == "puntos" and s["por"] == "envido"), None)
    if E is None: return None, None
    fin, pend = None, None
    for s in M.SEGS:
        if s.get("mano_n") != N_MANO or s["t0"] >= E["t0"]: continue
        c = s.get("canto") or ""
        if "ENVIDO" in c: pend = "e"
        elif c and not s.get("respuesta"): pend = "t"
        if pend == "e" and ("ENVIDO" in c or s.get("respuesta")) or ("tanto" in s and not s.get("muestra")) or "son_buenas" in s: fin = s
    for s in M.SEGS[M.SEGS.index(fin) + 1:M.SEGS.index(E)]:
        s["pts"] = dict(E["pts_nuevos"])
        if s.get("pts_nuevos"): s["pts_nuevos"] = {k: v + (E["suma"] if k == E["eq"] else 0) for k, v in s["pts_nuevos"].items()}
    return E, fin


ENV, ENV_FIN = anotar_envido()
SACA = [seg(t) for t in C.get("saca", [])]; REMATE = seg(C["remate"]); RELATO_REMATE = seg(C["relato_remate"]) if "relato_remate" in C else None
GANA = C.get("gana") or M.EQUIPOS[(next(s for s in MANO if s["tipo"] == "puntos" and s["por"] == C.get("premio", "truco")))["eq"]][0]; CERCA = "cerca_" + GANA


# ---------------------------------------------------------------- las piezas del short, en orden
P, VOZ, SON = [], [], []          # VOZ: (línea, segundo del short, desde, cuánto). SON: (qué, segundo del short, nivel)


def pieza(tipo, a, b, vel=1.0, cam=None, s=None):
    o = P[-1]["o1"] if P else 0.0; n = max(1, int(round((b - a) / vel * M.FPS))); p = dict(tipo=tipo, a=a, b=b, vel=vel, cam=cam, s=s, o=o, n=n, o1=o + n / M.FPS); P.append(p); return p


def voz(s, o, corre=0.0):
    x, d = oido(s); VOZ.append((s, o, x + corre, d - corre)); return o + d - corre


def armar():
    x, d = oido(FRIO); pieza("frio", FRIO["voz0"] + x + 0.03, FRIO["voz0"] + x + d + 0.05, cam=QUIEN, s=FRIO); voz(FRIO, 0.0, 0.03); SON.append(("golpe", 0.0, 0.55))
    t = P[-1]["b"]
    if C.get("secreto"): S = C["secreto"]; pieza("secreto", t, t + C.get("d_secreto", D_SEC), cam=S["de"]); SON.append(("aire", P[-1]["o"], 0.16)); SON.append(("golpe", P[-1]["o"] + 0.05, 0.30))
    corte = P[-1]["o1"]; SON.append(("aire", corte - 0.18, 0.14)); k = 0; nv = 0
    des = [seg(t) for t in C.get("despues", [])]
    for s in MANO:
        if s["t0"] > REMATE["t0"] + eps and s not in des: continue
        if s in SACA or s["tipo"] == "puntos" or s is RELATO_REMATE: continue
        if s["tipo"] == "narra" and s["d"] < 1.1: s["_suelto"] = True; continue          # relato arriba de la jugada: solo si se pide como relato del remate
        if s is REMATE and "tira" in s and "i" not in s:
            ap = s["t_tiro"] + s["d_vuelo"]; p = pieza("remate", s["t0"], ap + 0.95, cam=CERCA, s=s); o = p["o"] + ap - s["t0"]; p["golpe"] = o; SON.extend([("silencio", o - 0.42, 0.40), ("roce", p["o"] + 0.08, 0.35), ("carta", o - 0.03, 1.7), ("bombo", o - 0.01, 1.0)])
            if RELATO_REMATE: voz(RELATO_REMATE, o + 0.16)
        elif s["tipo"] == "tira":
            ap = s["t_tiro"] + s["d_vuelo"]; p = pieza("mano", s["t0"], s["t1"], V_CARTA, CERCA, s); o = p["o"] + (ap - s["t0"]) / V_CARTA; k += 1; SON.extend([("roce", o - 0.30, 0.25), ("carta", o - 0.03, 1.4), ("tono", o, k)])
        elif s["tipo"] == "baza": pieza("mano", s["t0"], s["t1"], V_BAZA, CERCA, s)
        elif "i" in s:
            x, d = oido(s); a = max(s["t0"], s["voz0"] + x - 0.05); b = min(s["t1"], s["voz0"] + x + d + 0.09)
            if "tira" in s: b = max(b, min(s["t1"], s["t_tiro"] + s["d_vuelo"] + 0.22))
            if s.get("muestra"): b = max(b, min(s["t1"], s["t0"] + 1.6))
            if C.get("otro") and s["quien"] == OTRO[C["secreto"]["de"]] and not any(q.get("otro") for q in P): b = max(b, min(s["t1"], a + 1.05)); da = True          # que se llegue a leer que el otro no lo sabe
            else: da = False
            p = pieza("remate" if s is REMATE else "mano", a, b, s=s, cam=CERCA if "tira" in s and s is REMATE else None); p["otro"] = da; voz(s, p["o"] + s["voz0"] + x - a)
            if "tira" in s: o = p["o"] + s["t_tiro"] + s["d_vuelo"] - a; SON.append(("carta", o - 0.03, 1.4)); p["golpe"] = o
            elif s is REMATE: p["golpe"] = p["o"] + 0.05; SON.append(("bombo", p["golpe"], 0.7))
            if s.get("canto") and not s.get("respuesta"): nv += 1; SON.append(("canto", p["o"], nv))
            if s is REMATE and RELATO_REMATE: RELATO_REMATE["_en"] = P[-1]["o1"]
        else: pieza("mano", s["t0"], s["t1"], s=s)
        if s is ENV_FIN and s is not REMATE: P[-1]["env"] = True; SON.append(("puntos", P[-1]["o1"] + 0.15, 0.30))
    pr = ENV if C.get("premio") == "envido" else next(s for s in MANO if s["tipo"] == "puntos" and s["por"] == "truco"); pr["tramo"] = (pr["t0"], pr["t0"] + D_MAS + 5)
    if pr["por"] == "envido": pr["_quieto"] = P[-1]["b"]
    seca = REMATE["tipo"] == "tira"; pieza("mas", pr["t0"], pr["t0"] + (0.8 if seca and RELATO_REMATE else D_MAS), cam=CERCA if seca else GANA, s=pr); SON.append(("puntos", P[-1]["o"] + 0.12, 0.45)); SON.append(("golpe", P[-1]["o"] + 0.12, 0.35))
    if RELATO_REMATE and "_en" in RELATO_REMATE: voz(RELATO_REMATE, P[-1]["o"] + 0.05)
    t = pr["t0"] + 0.25
    pq = C.get("pierde_quien", OTRO[GANA])
    if pq != C.get("final_quien", QUIEN): pieza("pierde", t, t + D_PIERDE, cam=pq)          # si perdió el mismo que gritó, su cara es la del final
    q = C.get("final_quien", QUIEN); falta = max((o + d for _, o, _, d in VOZ), default=0) + 0.10 - (P[-1]["o1"] + D_FIN); pieza("final", t, t + D_FIN + max(0, falta), cam=q)


armar(); DUR = P[-1]["o1"]
LINEA = [(p, j) for p in P for j in range(p["n"])]
fuente_t = lambda p, j: min(p["a"] + (j + 0.5 * (p["vel"] != 1)) / M.FPS * p["vel"], X.TOTAL - 0.02)
tic = lambda p, j: int(round(fuente_t(p, j) * FPS))
def camara(p, j): return p["cam"] or X.toma(fuente_t(p, j))[1][1]
def nombre(p, j): c = camara(p, j); return f"a{tic(p, j):06d}_{c}"
hora = X.toma(FRIO["t0"] + 0.01)[1][2]

# ---------------------------------------------------------------- las caras de los planos sueltos
PILLO = dict(ceja=0.5, ceja_izq=0.7, frunce=0.35, sorpresa=0, entrecierra=0.3, sonrisa=0.55, lado=0.6); HUNDIDO = dict(ceja=0.75, ceja_izq=0, frunce=-0.9, sorpresa=0, entrecierra=0.2, sonrisa=-0.7, lado=0, pitch=7, inc=-3); CONTENTO = dict(ceja=0.75, ceja_izq=0, frunce=0, sorpresa=0, sonrisa=0.8, entrecierra=0, lado=0)
x_, d_ = oido(FRIO); X.ACT[QUIEN].grito = (FRIO["voz0"] + x_, FRIO["voz0"] + x_ + d_)
for p in P:
    v = (p["a"] - 0.05, p["b"] + 0.05)
    if p["tipo"] == "secreto": X.ACT[p["cam"]].caras.append(((p["a"], v[1]), HUNDIDO if C["secreto"].get("cara") == "hundido" else PILLO))
    elif p["tipo"] == "pierde": X.ACT[p["cam"]].caras.append((v, HUNDIDO))
    elif p["tipo"] == "final": X.ACT[p["cam"]].caras.append((v, dict(contento=CONTENTO, pillo=PILLO, hundido=HUNDIDO)[C.get("final_cara", "contento" if p["cam"] == GANA else "hundido")]))


# ---------------------------------------------------------------- imagen
AHORA = {}


def base(nf):
    """Fondo y jugadores del cuadro que se está armando (con la cámara de su pieza)."""
    import montaje1v1 as V
    p, j = AHORA["pj"]; c = camara(p, j); t = fuente_t(p, j); r = f"{SAL}/a/{nombre(p, j)}.png"; a = Image.open(r).convert("RGBA")
    if a.size != (M.W, M.H): a = a.resize((M.W, M.H), Image.LANCZOS)
    if SALON: im = X.fondo_vivo(hora, c, AHORA["o"]).copy()          # el fondo corre con el reloj del short: no salta en los cortes ni se acelera
    else:
        q = f"{SAL}/f/fondo_{hora}_{c}.png"
        if q not in X._F: X._F[q] = Image.open(q).convert("RGB").resize((M.W, M.H), Image.LANCZOS)
        im = X._F[q].copy()
    im.paste(a, (0, 0), a); u = AHORA["o"] - p["o"]; z = acerca(p, u); dx = dy = 0
    if c.startswith("cerca"):          # de arriba la madera devuelve la luz y lava las cartas: más contraste y color, sin halo
        x = np.asarray(im, float) / 255; x = np.clip(x, 0, 1) ** 1.75 * 1.04; g_ = x.mean(2, keepdims=True); im = Image.fromarray((np.clip(g_ + (x - g_) * 1.25, 0, 1) * 255).astype(np.uint8))
    else: im = V.brillo(im)
    g = p.get("golpe")
    if g is not None and AHORA["o"] >= g and p["tipo"] == "remate": e = AHORA["o"] - g; z += 0.10 * math.exp(-e / 0.10) + (0.05 if C.get("camara") == "muestra" else 0.03) * M.ease(e / 0.12); dx, dy = 14 * math.sin(e * 60) * math.exp(-e / 0.12), 12 * math.cos(e * 52) * math.exp(-e / 0.12)
    s = p["s"]
    if s and s.get("canto") and not s.get("respuesta") and p["tipo"] == "mano": z += 0.06 * math.exp(-u / 0.10)
    return Image.fromarray(np.clip(np.asarray(M.zoom(im, z, 0.5, 0.45, dx=dx, dy=dy), float) * V.VIN, 0, 255).astype(np.uint8)).convert("RGBA")


def acerca(p, u):
    if p["tipo"] == "mas" and P[P.index(p) - 1]["tipo"] == "remate" and p["cam"] == CERCA: return 1.09 if C.get("camara") == "muestra" else 1.03
    c = p["cam"] or ""
    return (1.04 if c.startswith("cerca") and C.get("camara") == "muestra" else 1.0) + (0 if c.startswith("cerca") and p["tipo"] != "remate" else 0.035 * u)


X.base = base; X.acerca = lambda t: 1.0
_toma = X.toma


def texto_grande(d, cx, y, lineas, tam, col, ancho, borde=9, e=1.0, paso=0.98):
    """Renglones del mismo tamaño, el mayor que entra. Devuelve dónde terminan."""
    while max(d.textlength(l, font=M.fuente("silkb", tam)) for l in lineas) > ancho: tam -= 2
    e = min(e, (ancho - 4) / max(d.textlength(l, font=M.fuente("silkb", tam)) for l in lineas))          # el rebote no se sale del ancho
    f = M.fuente("silkb", max(8, int(tam * e)))
    for b in (borde, 0):          # primero todos los bordes y después todas las letras: el borde de un renglón no muerde las letras del de arriba
        for i, l in enumerate(lineas): M.texto_borde(d, (cx - d.textlength(l, font=f) / 2, y + i * tam * paso - (f.size - tam) / 2), l, f, (col[i] if isinstance(col, list) else col)[:3] + (255,), borde=b, sombra=bool(b))
    return y + len(lineas) * tam * paso


def cartel(im, lineas, u, D, col=(255, 236, 140), tam=76, cartas=(), ancho=484, y=262, cx=530):
    """Un cartel por vez, arriba, entre la libreta y las cartas jugadas. Con cartas: la carta en grande y el texto abajo."""
    a = M.ease(u / 0.10) * (1 - M.ease((u - D + 0.12) / 0.12))
    if a <= 0: return
    capa = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(capa); texto_grande(d, cx, y, lineas, tam, col, ancho, 7, 1 + 0.16 * math.exp(-u / 0.06))
    for i, c in enumerate(cartas): naipe(capa, c, 185 + 110 * i, 1010, 200, 6 - 10 * i)
    im.alpha_composite(M.con_alfa(capa, a))


def debajo_de_la_boca(cam, k):
    _, y, r = X.interfaz.cara(M, cam, k, 1.05); return int(max(1090, y + 0.74 * r))


def naipe(im, c, cx, cy, w, giro=0.0):
    k = M.carta(c, w); m = 40; o = Image.new("RGBA", (k.width + 2 * m, k.height + 2 * m), (0, 0, 0, 0)); s = Image.new("L", o.size, 0); ImageDraw.Draw(s).rounded_rectangle((m, m + 12, m + k.width, m + k.height + 12), 22, fill=190); o.paste((0, 0, 0, 255), (0, 0), s.filter(ImageFilter.GaussianBlur(14))); o.alpha_composite(k, (m, m))
    if giro: o = o.rotate(giro, Image.BICUBIC, expand=True)
    im.alpha_composite(o, (int(cx - o.width / 2), int(cy - o.height / 2)))


Y_G = debajo_de_la_boca(QUIEN, QUIEN)


def cuadro_grito(p, u):
    im = base(0); d = ImageDraw.Draw(im); largo = len(FRIO["texto"].split()) > len(" ".join(C["canto"]).split()); n = len(C["canto"]); tope = 1636; tam = 170
    if largo: tope = 1636 - int(80 * 0.92) * min(2, len(M.lineas_texto(d, FRIO["texto"].split(), M.fuente("vt", 80), M.ANCHO_SUBT))) - 14
    while Y_G + tam * (1.0 * (n - 1) + 1.05) > tope or max(d.textlength(l, font=M.fuente("silkb", tam)) for l in C["canto"]) > 750: tam -= 2
    texto_grande(d, M.CX, Y_G, C["canto"], tam, (255, 214, 48), 776, 11, 1 + 0.10 * math.exp(-u / 0.07))
    if largo: M.subt(im, FRIO, FRIO["voz0"] + oido(FRIO)[0] + 0.03 + u, etiqueta=False, y1=1636)
    return im


def cuadro_secreto(p, u):
    S = C["secreto"]; im = base(0); y0 = debajo_de_la_boca(p["cam"], p["cam"]); e = M.salir(min(1, u / 0.16)) if u < 0.16 else 1.0; cs = S.get("cartas", []); d = ImageDraw.Draw(im); h = 1636 - y0
    if cs:
        w = min((300, 236, 190)[len(cs) - 1], int(h / 1.54)); cy = y0 + h / 2; an = w + (len(cs) - 1) * int(w * 0.62); x0 = 80 + w / 2
        for i, c in enumerate(cs): naipe(im, c, x0 + i * w * 0.62, cy + 260 * (1 - e), w, 7 - 14 * i / max(1, len(cs) - 1) if len(cs) > 1 else 5)
        xt = 80 + an + 34; an_t = 868 - xt; L = S["texto"]; tam = 150
        while max(d.textlength(l, font=M.fuente("silkb", tam)) for l in L) > an_t or len(L) * tam * 0.98 > h: tam -= 2
        texto_grande(d, xt + an_t / 2, cy - len(L) * tam * 0.98 / 2, L, tam, (255, 255, 255), an_t, 9)
    else:
        L = S["texto"]; tam = 170
        while max(d.textlength(l, font=M.fuente("silkb", tam)) for l in L) > 780 or len(L) * tam > h: tam -= 2
        texto_grande(d, M.CX, y0, L, tam, (255, 255, 255), 776, 11, 1 + 0.10 * math.exp(-u / 0.07))
    return im


def cuanto_vale(s):
    """Cuántos puntos se juegan con ese canto. Sale del reglamento, y se controla contra lo que después se anota."""
    c = s["canto"]
    if "VALE CUATRO" in c: return 4
    if "RETRUCO" in c: return 3
    if "TRUCO" in c: return 2
    if "FALTA" in c: return ENV["suma"] if ENV and "NO QUERID" not in ENV["motivo"] else None
    v = 0
    for x in MANO0:
        if x["t0"] > s["t0"] + eps: break
        k = x.get("canto") or ""
        if "REAL ENVIDO" in k: v += 3
        elif "ENVIDO" in k and "FALTA" not in k: v += 2
    return v


MANO0 = [s for s in M.SEGS if s.get("mano_n") == N_MANO]


def carteles():
    """[(desde, cuánto, renglones, color, tamaño, cartas a destacar)] en segundos del short: uno por vez."""
    L = []; mano = [p for p in P if p["tipo"] in ("mano", "remate") and p["s"]]; prim = next((p for p in mano if p.get("otro")), None)
    for p in mano:
        s = p["s"]; m = C.get("carteles", {}).get(str(round(s["t0"], 2)))
        if p is prim: L.append((p["o"], p["o1"] - p["o"], C["otro"], (255, 255, 255), 84, ())); continue
        if m: L.append((p["o"], m.get("dura", max(0.9, p["o1"] - p["o"])), m["texto"], (255, 255, 255), 84, tuple(m.get("cartas", ())))); continue
        if s.get("canto") and not s.get("respuesta") and cuanto_vale(s) and ("TRUCO" in s["canto"] or "CUATRO" in s["canto"] or C.get("premio") == "envido"): n = cuanto_vale(s); L.append((p["o"], p["o1"] - p["o"], [s["canto"].replace("QUIERO ", ""), f"{n} PUNTO" + "S" * (n > 1)], (255, 214, 48), 58 + 9 * min(n, 6), ()))
    k = next((q for q in P if q.get("env")), None)
    if k:          # el "+N" del envido va en el mismo lugar: el cartel que sigue espera a que termine
        v0, v1 = k["o1"], k["o1"] + D_ENV
        L = [(v1, max(0.9, a + D - v1), *x) if v0 <= a < v1 else (a, D, *x) for a, D, *x in L]; L = [(a, min(D, L[i + 1][0] - a) if i + 1 < len(L) else D, *x) for i, (a, D, *x) in enumerate(L)]
    return L


D_ENV = min([0.95] + [max(0.7, q["o1"] - q["o"]) for i, q in enumerate(P) if i and P[i - 1].get("env")])          # el "+N" dura lo que el plano que sigue, hasta 0,95 s
CARTELES = carteles()


def relato(im, o, abajo=False):
    """El relato de Valentín: su etiqueta y palabra por palabra, con el reloj del short."""
    for s, o0, x, d_v in VOZ:
        if s["tipo"] != "narra" or not o0 <= o < o0 + d_v + 0.12: continue
        t = s["voz0"] + x + o - o0; d = ImageDraw.Draw(im); W_ = s["texto"].split(); cer = abajo or (AHORA["pj"][0]["cam"] or "").startswith("cerca"); f = M.fuente("vt", 66 if cer else 78); k_ = 61 if cer else 72; ls = M.lineas_texto(d, W_, f, M.ANCHO_SUBT); n = M.palabras_vistas(s, t, len(W_)); y = (1636 if cer else M.medidas(N_MANO)["ysub"]) - k_ * len(ls); g = M.fuente("silkb", 31); et = "RELATO DE VALENTÍN"; w = d.textlength(et, font=g); x_ = M.CX_SUBT - w / 2
        d.ellipse((x_ - 32, y - 33, x_ - 12, y - 13), fill=(255, 70, 70), outline=(0, 0, 0), width=3); M.texto_borde(d, (x_, y - 42), et, g, (255, 224, 110, 255), borde=4)
        for l in ls:
            v = " ".join(l[:max(0, n)]); n -= len(l)
            if v: M.texto_borde(d, (M.CX_SUBT - d.textlength(" ".join(l), font=f) / 2, y), v, f, (255, 255, 255, 255), borde=4)
            y += k_


def hud_cerca(im, s, pts):
    """De cerca las cartas se ven en la mesa: quedan solo la libreta y de quién es cada fila."""
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); M.anotador(ov, pts); d = ImageDraw.Draw(ov); f = M.fuente("silkb", 46); a, b = GANA, OTRO[GANA]
    for k, y in ((a, 598), (b, 1056)) if C.get("camara") == "muestra" else ((a, 588), (b, 1032)): n = M.CORTO[k]; M.texto_borde(d, (868 - d.textlength(n, font=f), y), n, f, M.COL[k] + (255,), borde=5)
    im.alpha_composite(ov)


def mas(im, s, u, D):
    """El "+N" con quién suma y por qué, como en los videos anteriores, pero sin oscurecer la jugada."""
    v = dict(s); s.update(t0=0.0, t1=D, tramo=(0.0, D)); ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    if s.get("motivo", "").count("+") > 1: s["motivo"] = s["motivo"].split("+")[-1].strip()          # "ENVIDO + ENVIDO + REAL ENVIDO QUERIDO" no se lee en un celular: queda el último canto
    if camara(*AHORA["pj"]) == "general":          # atrás está el cartel del Mundial: un panel, para que no se mezclen las letras
        a = M.ease(u / 0.12) * (1 - M.ease((u - D + 0.15) / 0.15)); pa = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(pa).rounded_rectangle((262, 232, 830, 520), 22, fill=(18, 20, 40, int(235 * a))); im.alpha_composite(pa)
    try: M.resalte_puntos(im, ov, s, min(u + 0.16, D - 0.01), s["pts_nuevos"], s["pts"], M.ease((u - 0.05) / 0.35))
    finally: s.clear(); s.update(v)
    im.alpha_composite(ov)


def cuadro(i):
    p, j = LINEA[i]; o = i / M.FPS; AHORA.update(pj=(p, j), o=o); u = o - p["o"]; M.FUERA_ZONA.clear(); t = fuente_t(p, j); s = p["s"]
    if p["tipo"] == "frio": im = cuadro_grito(p, u)
    elif p["tipo"] == "secreto": im = cuadro_secreto(p, u)
    elif p["tipo"] == "mas":
        im = base(0); ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); v = MANO0[max(0, MANO0.index(s) - 1)] if s["por"] == "truco" else REMATE
        if p["cam"] == CERCA: hud_cerca(im, s, s["pts"])
        else: M.hud(ov, dict(v, pts=s["pts"], turno=None), v["t1"] - 0.01, s["pts"]); im.alpha_composite(ov)
        mas(im, s, u, p["n"] / M.FPS + 0.4); relato(im, o)
    elif p["tipo"] == "pierde": im = base(0); relato(im, o)
    elif p["tipo"] == "final": im = base(0); d = ImageDraw.Draw(im); texto_grande(d, M.CX, Y_G if p["cam"] == QUIEN else debajo_de_la_boca(p["cam"], p["cam"]), C["pregunta"], 170 if len(C["pregunta"]) < 3 else 140, (255, 214, 48), 776, 11, 1 + 0.10 * math.exp(-u / 0.07)); relato(im, o, True)
    else:
        cer = p["cam"] == CERCA
        if cer:
            im = base(0); hud_cerca(im, s, s["pts"])
            if "i" in s:
                v_ = M.TAM_SUBT; M.__dict__["TAM_SUBT"] = (66, 66)          # un poco más chico, para no tapar las cartas de la fila de abajo
                try: M.subt(im, s, t, y1=1636)
                finally: M.__dict__["TAM_SUBT"] = v_
        X.toma = lambda t_, c=camara(p, j): (0, (0.0, c, hora)); tj = t
        if s and s["tipo"] == "tira": tj = max(t, min(s["t_tiro"] + s["d_vuelo"] + 0.001, s["t1"] - 0.01)) if t >= s["t_tiro"] + s["d_vuelo"] - 0.02 else t
        try: im = im if cer else X.cuadro(tj * M.FPS).convert("RGBA")
        finally: X.toma = _toma
        relato(im, o)
        k = next((q for q in P if q.get("env")), None)
        if k and k["o1"] <= o < k["o1"] + D_ENV: mas(im, ENV, o - k["o1"], D_ENV)
        for a, D, L, col, tam, cs in CARTELES:
            if a <= o < a + D: cartel(im, L, o - a, D, col, tam, cs, **(dict(ancho=580, cx=578) if cer else {}))
        if p is P[1 + bool(C.get("secreto"))] and u < 0.14: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(150 * (1 - u / 0.14)))))
    if p["tipo"] == "remate" and p.get("golpe") and 0 <= o - p["golpe"] < 0.10: im.alpha_composite(Image.new("RGBA", im.size, (255, 255, 255, int(110 * (1 - (o - p["golpe"]) / 0.10)))))
    assert not M.FUERA_ZONA, f"{ID}, {o:.2f} s: texto fuera de la zona segura: {M.FUERA_ZONA[:3]}"
    return im.convert("RGB")


# ---------------------------------------------------------------- sonido
def _wav(r):
    return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", r, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).copy()


def soplido(d=0.34):
    """Pasada de aire para el golpe de corte: ruido que sube y baja de tono, hecho acá."""
    n = int(d * SR); r = np.random.default_rng(31).normal(size=n); t = np.arange(n) / n; out = np.zeros(n)
    for a, fc in ((0.0, 700), (0.33, 1900), (0.66, 1100)):
        F = np.fft.rfft(r); fr = np.fft.rfftfreq(n, 1 / SR); out += np.fft.irfft(F * np.exp(-((np.log10(fr + 1) - math.log10(fc)) / 0.22) ** 2), n) * np.exp(-((t - a - 0.17) / 0.2) ** 2)
    return (out / np.abs(out).max() * np.sin(np.pi * t) ** 1.4).astype(np.float32)


def bombo(f0=52, d=0.8, golpe=1.0):
    t = np.arange(int(d * SR)) / SR; r = np.random.default_rng(7).normal(size=len(t)); x = np.sin(2 * np.pi * (f0 * t + 5.5 * (1 - np.exp(-t * 20)))) * np.exp(-t * 5.5) + 0.25 * golpe * r * np.exp(-t * 90); return (x / np.abs(x).max()).astype(np.float32)


FONDO = {"salon": "salon.wav", "bodegon": "bodegon.wav"}          # cada lugar con su sonido; uno nuevo tiene que sumarse acá o no se arma


def medir_mezcla(v, fx, cama):
    """Línea por línea: cuánto más fuerte es la voz que el fondo y que los efectos. Si alguna queda tapada, no se arma el video."""
    db = lambda x: 20 * math.log10(float(np.sqrt((x.astype(np.float64) ** 2).mean())) + 1e-9); L, mal = [], []
    for s, o, x, d in VOZ:
        i, k = int(o * SR), int((o + d) * SR); q = dict(t=round(o, 2), quien=s["quien"], texto=s["texto"], sobre_fondo=round(db(v[i:k]) - db(cama[i:k]), 1), sobre_efectos=round(db(v[i:k]) - db(fx[i:k]), 1)); L.append(q)
        if q["sobre_fondo"] < 18 or q["sobre_efectos"] < 9: mal.append(q)
    json.dump(L, open(f"{SAL}/mezcla.json", "w"), ensure_ascii=False, indent=1)
    if mal: raise SystemExit(f"{ID}: la voz queda tapada\n  " + "\n  ".join(map(str, mal)))


def sonido(sal):
    """La mezcla se arma acá, con el reloj del short: voces, cartas, golpes que suben con la apuesta y el fondo del lugar, que se corta justo antes del remate."""
    import wave
    N = int(DUR * SR); voz_, fx, amb = np.zeros(N, np.float32), np.zeros(N, np.float32), np.ones(N, np.float32); S = f"{M.K}/sonidos/"; n1 = lambda x: x / (np.abs(x).max() + 1e-9)
    def poner(dst, x, t, v):
        i = int(t * SR); x = x[max(0, -i):]; i = max(0, i); k = min(N - i, len(x))
        if k > 0: dst[i:i + k] += x[:k] * v
    for s, o, x, d in VOZ:
        v = M.leer_voz(s["i"])
        if v is None: raise SystemExit(f"falta la voz {s['i']} ({s['texto']})")
        v = v * (0.12 / (np.sqrt(np.mean(v ** 2)) + 1e-6)); v = np.tanh(v * 1.1) / np.tanh(1.1); a, b = max(0, int((x - 0.02) * SR)), min(len(v), int((x + d + 0.05) * SR)); v = v[a:b].astype(np.float32).copy()
        if s.get("piensa"): y = M.pb(v, 3) * 0.75 + v * 0.25; v = (y / (np.abs(y).max() + 1e-6) * np.abs(v).max() * 0.85).astype(np.float32)
        k = int(0.012 * SR); v[:k] *= np.linspace(0, 1, k); v[-3 * k:] *= np.linspace(1, 0, 3 * k); poner(voz_, v, o - min(0.02, x), 1.33)
    carta, roce, golpe, chas = n1(_wav(S + "carta.wav")), n1(_wav(S + "roce.wav")), n1(_wav(S + "golpe.wav")), n1(M.chasquido_puntos()); aire = soplido()
    for q, t, v in SON:
        if q == "golpe": poner(fx, golpe, t, v)
        elif q == "aire": poner(fx, aire, t, v)
        elif q == "carta": poner(fx, carta, t, v)
        elif q == "roce": poner(fx, roce, t, v)
        elif q == "puntos": poner(fx, chas, t, v)
        elif q == "bombo": poner(fx, bombo(), t, v); poner(fx, golpe, t, 0.5 * v)
        elif q == "canto": poner(fx, bombo(48 + 7 * v, 0.45), t, 0.20 + 0.06 * min(v, 5))
        elif q == "tono": poner(fx, bombo(60 * 2 ** (v / 6), 0.35, 0.3), t, 0.42 + 0.06 * min(v, 5))
        elif q == "silencio": i, k = int(t * SR), int(v * SR); r = int(0.05 * SR); amb[i:i + k] = 0; amb[max(0, i - r):i] *= np.linspace(1, 0, r)[-min(r, i):] if i else 1
    # 31/12 (Valentín): "los sonidos de fondo... que concuerde con cada setting, que no sea tan fuerte para que no mate a mi voz". El fondo es el del lugar y todo baja cuando alguien habla.
    a = _wav(S + FONDO[os.environ["LUGAR"]]); a = a / (np.sqrt((a ** 2).mean()) + 1e-9); ult = max([t for q, t, _ in SON if q == "bombo"], default=DUR); sube = 1 + 0.25 * np.clip((np.arange(N) / SR - ult) / 0.4, 0, 1)
    habla = np.zeros(N, np.float32); r0, r1 = int(0.06 * SR), int(0.22 * SR)          # 1 mientras se habla: entra 60 ms antes y suelta en 220 ms
    for s, o, x, d in VOZ: i, k = int(o * SR), min(N, int((o + d) * SR)); habla[i:k] = 1; h0 = max(0, i - r0); habla[h0:i] = np.maximum(habla[h0:i], np.linspace(0, 1, i - h0)); h1 = min(N, k + r1); habla[k:h1] = np.maximum(habla[k:h1], np.linspace(1, 0, h1 - k))
    n_voz = float(np.sqrt((voz_[habla > 0.99] ** 2).mean())); piso = n_voz * 10 ** (-19 / 20); cama = [np.resize(np.roll(a, -int(d * SR)), N) * piso * amb * sube * (1 - 0.55 * habla) for d in (3.0, 10.3)]; fx = fx * 0.8 * (1 - 0.62 * habla)
    medir_mezcla(voz_, fx, cama[0]); est = np.stack([voz_ + fx + c for c in cama], 1).astype(np.float32); r = int(0.004 * SR); est[-r:] *= np.linspace(1, 0, r)[:, None]; est *= 0.89 / (np.abs(est).max() + 1e-9)
    with wave.open(sal, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((est * 32767).astype(np.int16).tobytes())


# ---------------------------------------------------------------- control: nada de lo escrito puede contradecir la mano
def controlar():
    m = next(x for x in M.P["manos"] if x["n"] == N_MANO); tiene = lambda k, c: c in m["cartas"][k]; S = C.get("secreto") or {}; E = []
    for c in S.get("cartas", []):
        if not tiene(S["de"], c): E.append(f"el secreto dice que {S['de']} tiene {c} y no es cierto")
    todos = [(" ".join(S.get("texto", [])), S.get("cartas", []))] + [(" ".join(x["texto"]), x.get("cartas", [])) for x in C.get("carteles", {}).values()]
    for tx, cs in todos:
        if "MÁS ALTA" in tx and ".ª" not in tx and cs != ["1e"]: E.append(f"{tx!r}: la más alta es solo el ancho de espada")
        if "2.ª MÁS ALTA" in tx and cs != ["1b"]: E.append(f"{tx!r}: la segunda es solo el ancho de basto")
        if "3.ª MÁS ALTA" in tx and cs != ["7e"]: E.append(f"{tx!r}: la tercera es solo el siete de espada")
    if "tira" in REMATE and REMATE["tipo"] == "tira" and C.get("premio", "truco") == "truco" and REMATE["quien"] != GANA and not any(s["tipo"] == "baza" and s["gana"] == "parda" for s in MANO): E.append("el remate no lo tira el que gana")
    import re
    def envido(k):
        v = lambda c: 0 if int(c[:-1]) >= 10 else int(c[:-1]); cs = m["cartas"][k]; return max([v(c) for c in cs] + [20 + v(a) + v(b) for i, a in enumerate(cs) for b in cs[i + 1:] if a[-1] == b[-1]])
    dichos = [(S.get("de"), S.get("texto", []))] + ([(OTRO[S["de"]], C["otro"])] if C.get("otro") else []) + [(seg(float(t)).get("quien"), x["texto"]) for t, x in C.get("carteles", {}).items()]
    for k, x in dichos:
        for n in re.findall(r"TIENE (?:SOLO )?(\d+|CERO)(?![.\d])", " ".join(x)):
            if envido(k) != int(n.replace("CERO", "0")): E.append(f"{' '.join(x)!r}: {k} tiene {envido(k)} de envido")
    for t, x in C.get("carteles", {}).items():
        if "1 A 1" in " ".join(x["texto"]):
            g_ = [s["gana"] for s in MANO0 if s["tipo"] == "baza" and s["t0"] < float(t)]
            if sorted(g_) != ["A", "B"]: E.append(f"en {t} no van 1 a 1: {g_}")
    if REMATE.get("_oido") is None and "i" in REMATE: E.append("el remate no suena")
    for s in MANO0:
        if s["tipo"] == "puntos" and s["por"] == "truco" and "NO QUERID" not in s["motivo"] and "MAZO" not in s["motivo"]:
            c = [x for x in MANO0 if x.get("canto") and "TRUCO" in x["canto"] + ("TRUCO" if "VALE" in x["canto"] else "") and not x.get("respuesta")]
            if c and cuanto_vale(c[-1]) != s["suma"]: E.append(f"el cartel dice {cuanto_vale(c[-1])} y se anotan {s['suma']}")
    L = sorted(CARTELES)
    for a, b in zip(L, L[1:]):
        if a[0] + a[1] > b[0] + 0.02: E.append(f"dos carteles a la vez en {b[0]:.1f} s: {a[2]} y {b[2]}")
    V = sorted((o, o + d, s["texto"]) for s, o, _, d in VOZ)
    for a, b in zip(V, V[1:]):
        if a[1] > b[0] + 0.03: E.append(f"dos voces a la vez en {b[0]:.1f} s: {a[2]!r} y {b[2]!r}")
    if E: raise SystemExit(f"{ID}: NO PASA\n  " + "\n  ".join(E))


def _bytes(j): return cuadro(j).tobytes()


def main():
    i, n = (int(x) for x in ARG.split("/")) if MODO in ("fondos", "actores") else (0, 1); usados = sorted({(hora, camara(p, j)) for p, j in LINEA}); q_p = C.get("portada_quien", QUIEN); K_PORT = f"portada_{q_p}"; t_port = C.get("portada_t", FRIO["voz0"] + oido(FRIO)[0] + 0.30)
    t_port = next((t_port + d * g for d in [x * 0.05 for x in range(20)] for g in (1, -1) if max(X.ACT[q_p].pose(t_port + d * g + e)["parp"] for e in (-0.03, 0, 0.03)) < 0.05), t_port)          # que la portada no caiga en un parpadeo
    if MODO == "ver":
        for s in M.SEGS: print(f"{s['t0']:7.2f} {s['t1'] - s['t0']:5.2f} {s['tipo']:8} {s.get('quien') or '':8} {X.toma(s['t0'] + 0.01)[1][1]:13} {'(P) ' if s.get('piensa') else ''}{s.get('texto', '')} {s.get('tira', '')} {s.get('canto') or ''}")
    elif MODO == "segs":
        for s in M.SEGS: print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in s.items() if k not in ("idx",)})
    elif MODO in ("probar", "plan"):
        M.validar_vertical(0, X.TOTAL); controlar(); assert not FRIO.get("piensa"), "el arranque en frío tiene que ser un canto en voz alta"
        for p in P: print(f"  {p['o']:6.2f} {p['n'] / M.FPS:5.2f} {p['tipo']:8} {p['cam'] or camara(p, 0):13} {(p['s'] or {}).get('texto', '') or (p['s'] or {}).get('tira', '') or (p['s'] or {}).get('motivo', '')} {'| envido anotado' if p.get('env') else ''}")
        for c in CARTELES: print(f"  cartel {c[0]:.2f} {c[1]:.2f} {c[2]}")
        print(f"{ID}: {DUR:.1f} s; {len({nombre(p, j) for p, j in LINEA})} cuadros; cámaras {[c for _, c in usados]}")
    elif MODO == "fondos":
        import bpy, mesa
        os.makedirs(f"{SAL}/f", exist_ok=True); E = None
        if SALON:
            import salon
            os.environ.update(ANCHO=os.environ.get("ANCHO_F", "608"), MUESTRAS=os.environ.get("MUESTRAS_F", "18")); L = [(h, c, j) for h, c in usados for j in range(X.LAZO)][i::n]
            for h, c, j in L:
                r = f"{SAL}/f/fondo_{h}_{c}_{j:02d}.jpg"
                if os.path.exists(r): continue
                if E is None: E = X.crear_escena(0, h, True); E.poner(0.5); bpy.context.scene.render.image_settings.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 93
                salon.posar_gente(j / X.FPS_LAZO, 38 if c in ("general", "muestra") or c.startswith("alta") else 24); mesa.camara(c); E.render(r)
        else:
            for h, c in usados[i::n]: E = X.crear_escena(0, h, True, float(os.environ.get("DETALLE", 1))); X.CAM_FIJA = c; E.poner(0.5); mesa.camara(c); E.render(f"{SAL}/f/fondo_{h}_{c}.png")
        print("fondos listos", flush=True)
    elif MODO == "tapa":          # solo la cara y el fondo de la portada (después, `portada` la arma)
        import bpy, mesa
        os.makedirs(f"{SAL}/f", exist_ok=True); os.makedirs(f"{SAL}/p", exist_ok=True); os.environ.update(ANCHO="960", MUESTRAS="18")
        if SALON: import salon
        E = X.crear_escena(0, hora, True, *([] if SALON else [float(os.environ.get("DETALLE", 1))])); X.CAM_FIJA = q_p; E.poner(0.5)
        if SALON: bpy.context.scene.render.image_settings.file_format = "JPEG"; bpy.context.scene.render.image_settings.quality = 93; salon.posar_gente(0, 24)
        mesa.camara(q_p); E.render(f"{SAL}/f/fondo_{hora}_{q_p}" + ("_00.jpg" if SALON else ".png")); bpy.context.scene.render.image_settings.file_format = "PNG"
        for g, k in ((1, "claude"), (-1, "gpt")): mesa.CAMS[f"portada_{k}"] = ((0.66 * g, -1.10, 1.46), (-0.74 * g, 0.0, 1.174), 42.9); mesa.ABRE[f"portada_{k}"] = 30
        X.CAM_FIJA = K_PORT; os.environ.update(ANCHO="1080", MUESTRAS="16"); E = X.crear_escena(N_MANO, hora, False); E.poner(t_port); mesa.camara(K_PORT); E.render(f"{SAL}/p/{ID}.png")
    elif MODO in ("actores", "algunos"):
        import mesa
        os.makedirs(f"{SAL}/a", exist_ok=True); t0 = time.time(); X.CAM_FIJA = None; T = {}
        for x in ([LINEA[min(len(LINEA) - 1, int(float(x) * M.FPS))] for x in ARG.split(",")] if MODO == "algunos" else LINEA): T.setdefault(nombre(*x), x)
        T = sorted(T.items()) if MODO == "algunos" else [y for k, y in enumerate(sorted(T.items())) if (k // 20) % n == i]; E = X.crear_escena(N_MANO, hora, False)
        for nom, (p, j) in T:
            r = f"{SAL}/a/{nom}.png"
            if os.path.exists(r): continue
            X.CAM_FIJA = camara(p, j); E.poner(tic(p, j) / FPS); mesa.camara(X.CAM_FIJA); E.render(r)
        print(f"{len(T)} cuadros en {time.time() - t0:.0f} s", flush=True)
        if i == 0 and not os.environ.get("SIN_PORTADA"):          # la cara de la portada, con la lente de las portadas de siempre
            for s, k in ((1, "claude"), (-1, "gpt")): mesa.CAMS[f"portada_{k}"] = ((0.66 * s, -1.10, 1.46), (-0.74 * s, 0.0, 1.174), 42.9); mesa.ABRE[f"portada_{k}"] = 30
            X.CAM_FIJA = K_PORT; os.makedirs(f"{SAL}/p", exist_ok=True); os.environ.update(ANCHO="1080", MUESTRAS="16"); E = X.crear_escena(N_MANO, hora, False); E.poner(t_port); mesa.camara(K_PORT); E.render(f"{SAL}/p/{ID}.png")
    elif MODO == "cuadros":
        os.makedirs(f"{SAL}/control", exist_ok=True)
        for x in ARG.split(","): cuadro(min(len(LINEA) - 1, int(float(x) * M.FPS))).save(f"{SAL}/control/v{float(x):06.2f}.jpg", quality=90)
    elif MODO == "guion": json.dump(dict(id=ID, dura=DUR, voces=[dict(t=round(o, 2), d=round(d, 2), quien=s["quien"], texto=s["texto"]) for s, o, _, d in VOZ], carteles=[[round(c[0], 2), round(c[1], 2), " ".join(c[2])] for c in CARTELES], puntos=[s["pts_nuevos"] for s in MANO0 if s.get("pts_nuevos")]), open(ARG, "w"), ensure_ascii=False, indent=1)
    elif MODO == "sonido": sonido(f"{SAL}/{ID}.wav"); print("OK", DUR)
    elif MODO == "montar":
        controlar(); sale = f"{SAL}/{ID}.mp4"; sonido(sale + ".wav"); e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sale + ".wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; ga = -14.5 - float(e.rsplit("I:", 1)[1].split()[0])
        for op in (["-aac_pns", "0"], ["-aac_pns", "0", "-aac_coder", "fast"], ["-aac_pns", "0", "-b:a", "320k"]):          # el codificador puede inventar picos (+5 dB) al comprimir: se mide ya comprimido y, si se pasa, se prueba otro modo
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", sale + ".wav", "-af", f"volume={ga:.2f}dB,alimiter=limit=0.76:level=false", "-c:a", "aac", "-b:a", "192k", *op, sale + ".m4a"], check=True)
            pico = float(subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sale + ".m4a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.rsplit("Peak:", 1)[1].split()[0])
            if pico <= -1: break
        assert pico <= -0.5, f"{ID}: el sonido satura al comprimir, pico {pico} dB"
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{M.W}x{M.H}", "-r", str(M.FPS), "-i", "-", "-i", sale + ".m4a", "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", sale], stdin=subprocess.PIPE)
        import multiprocessing as mp
        with mp.get_context("fork").Pool(os.cpu_count() or 2) as pool:          # un cuadro por núcleo, en orden
            for b in pool.imap(_bytes, range(len(LINEA)), chunksize=12): ff.stdin.write(b)
        ff.stdin.close(); assert ff.wait() == 0; os.remove(sale + ".wav"); os.remove(sale + ".m4a"); print("OK", sale, f"{DUR:.1f} s")
    elif MODO == "portada":
        r = f"{SAL}/f/fondo_{hora}_{q_p}" + ("_00.jpg" if SALON else ".png"); r = r if os.path.exists(r) else f"{SAL}/f/fondo_{hora}_{QUIEN}" + ("_00.jpg" if SALON else ".png"); f0 = Image.open(r).convert("RGB"); W, H = f0.size; w, a_ = W / 1.435, H / 1.435
        im = f0.resize((1080, 1920), Image.LANCZOS, box=((W - w) / 2, (H - a_) * 0.47, (W + w) / 2, (H - a_) * 0.47 + a_)); c = Image.open(f"{SAL}/p/{ID}.png").convert("RGBA"); im.paste(c, (0, 0), c)
        m = Image.new("L", (1, 1920), 0); [m.putpixel((0, y), int(255 * min(1, max(0, (y - 1040) / 190)))) for y in range(1920)]; im.paste(Image.new("RGB", im.size, (22, 18, 34)), (0, 0), m.resize(im.size)); im = im.convert("RGBA"); cs = C.get("portada_cartas", (C.get("secreto") or {}).get("cartas", [])); d = ImageDraw.Draw(im); y = 1240
        R_ = []
        for tx, col in zip(C["portada"], ((255, 255, 255), (255, 212, 48))):
            for z in range(240, 40, -2):
                f = M.fuente("vt", z)
                if f.getlength(tx) <= 900: break
            d.text((540, y), tx, font=f, fill=col, anchor="ma", stroke_width=12, stroke_fill=(14, 11, 22)); R_.append((y, tx, f, col)); y += int(f.size * 0.92)
        for y, tx, f, col in R_: d.text((540, y), tx, font=f, fill=col, anchor="ma")          # las letras arriba de todos los bordes
        for k, c in enumerate(cs): naipe(im, c, (860 if q_p == "gpt" else 220) + (k - (len(cs) - 1) / 2) * 150, 1010, 290, (-9 if q_p == "gpt" else 9) + 8 * (k - (len(cs) - 1) / 2) * -1)
        im.convert("RGB").save(f"{SAL}/{ID}.jpg", quality=93)


if __name__ == "__main__": main()
