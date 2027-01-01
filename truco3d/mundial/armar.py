"""Arma un video del Mundial con las piezas ya renderizadas: planos del salón, manos sueltas, tablero y tablas. Encima van los
contadores de los ocho partidos, el relato y los carteles de cada grupo; el sonido se mezcla todo junto.
  python3 armar.py <carpeta de renders> salida.mp4            EPISODIO=guion_muestra (de ahí sale ORDEN)
  python3 armar.py <carpeta de renders> cuadros 2,8,20 dir    cuadros sueltos para revisar
Piezas de ORDEN: ("plano", nombre, extra) ("mano", clip, extra) ("tablero", seg, extra) ("tablas", seg, extra). extra: relato=[(t, seg, texto)], grupo="A", avance=(manos al empezar, manos al terminar) en el tablero"""
import json, math, os, subprocess as sp, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
AQUI = os.path.dirname(os.path.abspath(__file__)); K = os.path.dirname(AQUI); REPO = os.path.dirname(K); sys.path += [AQUI, f"{K}/duo"]
import importlib, limpio
from equipos import IAS
G = importlib.import_module(os.environ.get("EPISODIO", "guion_muestra")); FECHA = getattr(G, "FECHA", 1); NUEVO = FECHA > 1; W, H, FPS, SR = 1920, 1080, 60 if NUEVO else 30, 48000          # 31/12 (Valentín): desde el episodio 2, 60 cuadros de verdad y una sola letra
M = json.load(open(f"{AQUI}/mundial.json")); PS = [p for p in M["partidos"] if p["fecha"] == FECHA]; PS.sort(key=lambda p: p["id"]); JU = {p["id"]: json.load(open(f"{AQUI}/partidos/{p['id']}.json")) for p in PS}
CG = dict(A=(255, 196, 61), B=(88, 196, 255), C=(255, 112, 112), D=(126, 222, 128)); NOCHE = (10, 16, 32)
_f = {}
def a_mont(n): return f"{K}/canal/marca/fuentes/Mont{dict(negra=800, gorda=900, fina=500)[n]}.ttf"
def F(n, s):
    if NUEVO: s, n = (s if n == "vt" else round(s * 1.34)), "vt"          # la de los subtítulos en todo: "la tipografía siempre tiene que ser la misma"
    r = f"{K}/prueba4/fuentes/{dict(vt='VT323-Regular', silk='Silkscreen-Bold')[n]}.ttf" if n in ("vt", "silk") else a_mont(n)
    if (n, s) not in _f: _f[(n, s)] = ImageFont.truetype(r, s)
    return _f[(n, s)]
ease = lambda x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, x)))
_c = {}
def cara(k, s, borde=(255, 255, 255)):
    if (k, s, borde) not in _c:
        q = 4; S = s * q; o = Image.new("RGBA", (S, S), (0, 0, 0, 0)); ImageDraw.Draw(o).ellipse((0, 0, S - 1, S - 1), fill=borde + (255,)); b = max(6, int(S * 0.035)); m = Image.new("L", (S, S), 0); ImageDraw.Draw(m).ellipse((b, b, S - 1 - b, S - 1 - b), fill=255)
        o.paste(Image.open(f"{AQUI}/caras/{k}.png").convert("RGB").resize((S, S), Image.LANCZOS), (0, 0), m); _c[(k, s, borde)] = o.resize((s, s), Image.LANCZOS)
    return _c[(k, s, borde)]


def marcador(pid, u):
    """(puntos, puntos, ¿terminó?) de un partido con u manos jugadas. El reloj es uno solo para las ocho mesas: una mano por vez en todas."""
    ms = JU[pid]["manos"]; n = int(u + 1e-6); m = ms[min(n, len(ms)) - 1]["marcador"] if n else {"A": 0, "B": 0}; return m["A"], m["B"], n >= len(ms)


_tira = {}
def tira(im, sc, actual=None):
    """Los contadores: ocho partidos arriba, chiquitos y sin cajas. El que se está viendo, en blanco; los demás, apagados."""
    k = (tuple(sorted(sc.items())), actual)
    if k not in _tira:
        _tira.clear(); A, Y = 172, 34; X0 = W // 2 - A * len(PS) // 2; o = Image.new("RGBA", (W, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(o); d.rounded_rectangle((X0 - 12, Y - 24, X0 + len(PS) * A + 12, Y + 24), 24, fill=NOCHE + (205,))
        for i, p in enumerate(PS):
            x = X0 + i * A + A / 2; a, b, fin = sc[p["id"]]; on = p["id"] == actual; al = 1.0 if on else 0.78
            if on: d.rounded_rectangle((x - A / 2 + 6, Y - 20, x + A / 2 - 6, Y + 21), 21, fill=(255, 206, 92, 255))
            for q, cx, pt, otro in ((p["uno"], x - 75, a, b), (p["dos"], x + 45, b, a)): g = cara(q, 30).copy(); z = al * (0.4 if fin and pt < otro else 1); g.putalpha(g.split()[3].point(lambda v: int(v * z))); o.alpha_composite(g, (int(cx), Y - 15))
            tn = NOCHE if on else (255, 255, 255)
            for t, xx, an, pt, otro in ((str(a), x - 9, "rm", a, b), ("-", x, "mm", 1, 1), (str(b), x + 9, "lm", b, a)): d.text((xx, Y), t, fill=tn + (int(255 * al * (0.55 if fin and pt < otro else 1)),), font=F("negra", 21), anchor=an)
        _tira[k] = o
    im.alpha_composite(_tira[k], (0, 0))


def relato(im, t, L, ancho=1060):
    """(31/12, Valentín: los subtítulos, como en la muestra: no cambiarlos.) El relato: abajo, palabra por palabra, con su etiqueta. Es el lugar donde va la voz de Valentín."""
    for t0, dur, tx in L:
        if not t0 <= t < t0 + dur + 0.25: continue
        d = ImageDraw.Draw(im); P = tx.split(); f = F("vt", 58); ls, cur = [], []
        for p in P:
            if cur and d.textlength(" ".join(cur + [p]), font=f) > ancho: ls.append(cur); cur = []
            cur.append(p)
        ls.append(cur); w_ = voz_palabras(tx); n = sum(t - t0 >= x for x in w_) if w_ else min(len(P), int((t - t0) / max(0.2, dur / len(P))) + 1); y = 1026 - 54 * (len(ls) - 1); w = d.textlength("RELATO DE VALENTÍN", font=F("silk", 20)); x = W / 2 - w / 2 - 16
        d.rounded_rectangle((x - 13, y - 66, x + 1, y - 46), 7, fill=(255, 70, 70), outline=(0, 0, 0), width=2); borde(d, (W / 2 + 4, y - 54), "RELATO DE VALENTÍN", F("silk", 20), (255, 224, 110), 3)
        for l in ls:
            v = " ".join(l[:max(0, n)]); n -= len(l); xx = W / 2 - d.textlength(" ".join(l), font=f) / 2
            if v: borde(d, (xx, y), v, f, (255, 255, 255), 5, "lm")
            y += 54


def cartel_grupo(im, g, t, dur):
    a = ease(t / 0.28) * ease((dur - t) / 0.18); s = _sombra(); c = Image.new("RGBA", (W, H), NOCHE + (0,)); c.putalpha(s.point(lambda v: int(v * a))); im.alpha_composite(c); y = int(752 + 16 * (1 - a)); limpio.texto(im, (W / 2, y), f"Grupo {g}", F("gorda", 46), CG[g], a, "mm", 0.6)
    for i, k in enumerate(M["grupos"][g]): x = W / 2 + (i - 1.5) * 330; q = cara(k, 74).copy(); q.putalpha(q.split()[3].point(lambda v: int(v * a))); n = IAS[k]["dice"]; f = F("negra", 30); w = 74 + 14 + f.getlength(n); im.alpha_composite(q, (int(x - w / 2), y + 40)); limpio.texto(im, (x - w / 2 + 88, y + 77), n, f, (255, 255, 255), a, "lm", 0.6)


_som = []
def _sombra():
    if not _som: x = np.linspace(0, 1, H); v = (np.clip((x - 0.60) / 0.34, 0, 1) ** 1.2 * 205).astype(np.uint8); _som.append(Image.fromarray(np.repeat(v[:, None], W, 1)))
    return _som[0]


_fondo = []
def fondo():
    if not _fondo: r = next((x for x in (f"{R}/planos/entrada_{n:04d}.jpg" for n in ((180, 90, 30, 0) if NUEVO else (149,))) if os.path.exists(x)), None); b = (Image.open(r) if r else Image.new("RGB", (W, H), (40, 46, 70))).convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(14)); _fondo.append(Image.blend(b, Image.new("RGB", (W, H), NOCHE), 0.62))
    return _fondo[0].copy().convert("RGBA")


def tablero(t, dur, u0, u1, visto={}):          # visto: la última mano que ya se mostró de cada partido; el contador nunca vuelve para atrás
    im = fondo(); d = ImageDraw.Draw(im); d.text((W / 2, 96), FASE.get(FECHA, f"FECHA {FECHA}"), fill=(255, 214, 90), font=F("negra", 74), anchor="mm"); u = u0 + (u1 - u0) * ease((t - 0.7) / max(0.5, dur - 1.9))
    for i, p in enumerate(PS):
        a = ease((t - 0.06 * i) / 0.3); x, y = (90 + (i // 2 % 2) * 880, 176 + [0, 1, 0, 1, 2, 3, 2, 3][i] * 182) if len(PS) == 8 else (90 + i % 2 * 880, 330 + i // 2 * 190) if len(PS) == 4 else (530, 454 - 95 * (len(PS) - 1) + i * 190)
        if a <= 0: continue
        c = CG.get(p["grupo"], (255, 206, 92)); o = Image.new("RGBA", (860, 172), (0, 0, 0, 0)); q = ImageDraw.Draw(o); s1, s2, fin = marcador(p["id"], max(u, visto.get(p["id"], 0))); q.rounded_rectangle((0, 0, 859, 171), 24, fill=NOCHE + (235,)); q.rounded_rectangle((0, 0, 58, 171), 24, fill=c + (255,)); q.rectangle((30, 0, 58, 171), fill=c + (255,)); q.text((29, 86), p["grupo"] if FECHA < 4 else str(i + 1), fill=NOCHE, font=F("negra", 42), anchor="mm")
        for k, fx, nx, an in ((p["uno"], 78, 208, "lm"), (p["dos"], 736, 726, "rm")): o.alpha_composite(cara(k, 112), (fx, 30)); z = next(q_ for q_ in range(30, 12, -1) if q.textlength(IAS[k]["nombre"], font=F("negra", q_)) < 168); q.text((nx, 50), IAS[k]["nombre"], fill=color(k) if NUEVO else (255, 255, 255), font=F("negra", z), anchor=an)
        g1, g2 = ((255, 214, 90) if fin and s1 > s2 else (255, 255, 255)), ((255, 214, 90) if fin and s2 > s1 else (255, 255, 255)); q.text((335, 112), str(s1), fill=g1, font=F("negra", 78), anchor="mm"); q.text((598, 112), str(s2), fill=g2, font=F("negra", 78), anchor="mm"); q.text((467, 112), "FINAL", fill=c, font=F("negra", 24), anchor="mm") if fin else q.rounded_rectangle((453, 109, 481, 115), 3, fill=(255, 255, 255, 120))
        o.putalpha(o.split()[3].point(lambda v: int(v * a))); im.alpha_composite(o, (x, int(y + 26 * (1 - a))))
    return im


def tablas(t, dur, hasta=FECHA):
    sys.argv_ = sys.argv; import jugar; T = jugar.tabla(M, hasta); im = fondo(); d = ImageDraw.Draw(im); d.text((W / 2, 70), "ASÍ QUEDARON LOS GRUPOS" if hasta == FECHA else "ASÍ LLEGAN LOS GRUPOS", fill=(255, 214, 90), font=F("negra", 60), anchor="mm"); d.text((W / 2, 128), "pasan los dos primeros de cada uno", fill=(255, 255, 255), font=F("negra", 27), anchor="mm")
    for gi, g in enumerate("ABCD"):
        a = ease((t - 0.18 * gi) / 0.35)
        if a <= 0: continue
        c = CG[g]; o = Image.new("RGBA", (860, 350), (0, 0, 0, 0)); q = ImageDraw.Draw(o); q.rounded_rectangle((0, 0, 859, 349), 24, fill=NOCHE + (236,)); q.rounded_rectangle((0, 0, 859, 62), 24, fill=c + (255,)); q.rectangle((0, 34, 859, 62), fill=c + (255,)); q.text((28, 31), f"GRUPO {g}", fill=NOCHE, font=F("negra", 34), anchor="lm")
        for x, tx in ((560, "PJ"), (665, "DIF"), (785, "PTS")): q.text((x, 32), tx, fill=NOCHE, font=F("negra", 25), anchor="mm")
        for i, f in enumerate(T[g]):
            y = 101 + i * 69
            if i < 2: q.rounded_rectangle((12, y - 33, 847, y + 33), 14, fill=c + (46,))
            q.text((40, y), str(i + 1), fill=c, font=F("negra", 32), anchor="mm"); o.alpha_composite(cara(f["k"], 60), (72, y - 30)); q.text((156, y), IAS[f["k"]]["nombre"], fill=color(f["k"]) if NUEVO else (255, 255, 255), font=F("negra", 32), anchor="lm"); df = f["pf"] - f["pc"]
            for x, tx, col in ((560, str(f["pj"]), (205, 212, 228)), (665, f"{df:+d}" if df else "0", (205, 212, 228)), (785, str(f["pts"]), (255, 214, 90))): q.text((x, y), tx, fill=col, font=F("negra", 32), anchor="mm")
        o.putalpha(o.split()[3].point(lambda v: int(v * a))); im.alpha_composite(o, (90 + gi % 2 * 880, int(162 + gi // 2 * 370 + 24 * (1 - a))))
    return im


FASE = {4: "CUARTOS DE FINAL", 5: "SEMIFINALES", 6: "LA FINAL"}
GRUPO = {k: g for g, v in M["grupos"].items() for k in v}


def cruces(t, dur, fase=4):
    """Los partidos de cuartos, semis o la final. Salen de clasificados.py: nunca escritos a mano. El color del borde es el del grupo de cada uno."""
    import clasificados; L = clasificados.cruces(fase); im = fondo(); d = ImageDraw.Draw(im); Y = 170 if len(L) == 4 else 540 - 93 * len(L); d.text((W / 2, 96 if len(L) == 4 else Y - 90), FASE[fase], fill=(255, 214, 90), font=F("negra", 74), anchor="mm")
    for i, (u, v) in enumerate(L):
        z = ease((t - 0.35 - 0.5 * i) / 0.35)
        if z <= 0: continue
        a, b = GRUPO[u], GRUPO[v]; o = Image.new("RGBA", (1240, 168), (0, 0, 0, 0)); q = ImageDraw.Draw(o); q.rounded_rectangle((0, 0, 1239, 167), 24, fill=NOCHE + (238,)); q.rounded_rectangle((0, 0, 16, 167), 8, fill=CG[a] + (255,)); q.rectangle((1224, 8, 1239, 159), fill=CG[b] + (255,))
        o.alpha_composite(cara(u, 124), (44, 22)); o.alpha_composite(cara(v, 124), (1072, 22)); q.text((196, 84), IAS[u]["nombre"], fill=color(u), font=F("vt", 74), anchor="lm"); q.text((1044, 84), IAS[v]["nombre"], fill=color(v), font=F("vt", 74), anchor="rm"); q.text((620, 84), "CONTRA", fill=(255, 255, 255), font=F("vt", 44), anchor="mm")
        o.putalpha(o.split()[3].point(lambda x: int(x * z))); im.alpha_composite(o, (340, int(Y + i * 186 + 24 * (1 - z))))
    return im


def campeon(t, dur):
    """El cierre de la final: la cara grande del que ganó. Sale del resultado del partido."""
    x = next(p for p in M["partidos"] if p["fecha"] == 6); r = JU[x["id"]]["manos"][-1]["marcador"]; k = x["uno"] if r["A"] > r["B"] else x["dos"]; im = fondo(); a = ease(t / 0.5); s = 460; c = cara(k, s, (255, 206, 92)).copy(); c.putalpha(c.split()[3].point(lambda v: int(v * a))); im.alpha_composite(c, (W // 2 - s // 2, int(200 + 30 * (1 - a)))); limpio.texto(im, (W / 2, 110), "CAMPEÓN DEL MUNDIAL", F("negra", 74), (255, 214, 90), a, "mm", 0.6); limpio.texto(im, (W / 2, 740), IAS[k]["nombre"], F("negra", 96), color(k), a, "mm", 0.6)
    return im


def color(k):
    """El color del personaje, aclarado lo justo para que se lea sobre el azul noche."""
    import clip; c = np.array(clip.COLOR[k][:3], float)
    while (c @ [0.2126, 0.7152, 0.0722]) < 118: c = c + (255 - c) * 0.12
    return tuple(int(x) for x in c)


def cartel(im, tx, u, dur):
    """El recordatorio de suscribirse: abajo a la derecha, en los últimos segundos de la pieza."""
    a = ease((u - max(0.6, dur - 5.2)) / 0.35) * ease((dur - u) / 0.25)
    if a <= 0: return
    f = F("vt", 66); w = int(f.getlength(tx)) + 150; o = Image.new("RGBA", (w, 96), (0, 0, 0, 0)); q = ImageDraw.Draw(o); q.rounded_rectangle((0, 0, w - 1, 95), 48, fill=(226, 32, 44, 255), outline=(255, 255, 255, 255), width=4); q.polygon([(46, 28), (46, 68), (80, 48)], fill=(255, 255, 255)); q.text((102, 48), tx, fill=(255, 255, 255), font=f, anchor="lm")
    o.putalpha(o.split()[3].point(lambda v: int(v * a))); im.alpha_composite(o, (W - w - 48, int(44 - 20 * (1 - a))))


# ---------------------------------------------------------------- línea de tiempo
import viajes as VJ
VIAJES, V_DUR = (VJ.viajes(G) if NUEVO and getattr(G, "SEDE", None) else {}), VJ.DUR


def piezas(R):
    import planos_datos
    out, t = [], 0.0
    for tipo, x, e in G.ORDEN:
        if tipo == "plano": d = planos_datos.DUR[x]
        elif tipo == "mano": pl = json.load(open(f"{R}/{x}/plan.json")); d = pl["total"]
        else: d = x
        d = round(d * FPS) / FPS; p = dict(tipo=tipo, x=x, e=e, t0=t, d=d)
        if tipo == "mano":
            o, fin = e.get("tramo", (0.0, pl["total"])); p["off"] = o; p["d"] = d = round((min(fin, pl["total"]) - o) * FPS) / FPS; en = lambda t: o - 0.05 <= t < o + d          # tramo: solo un pedazo de la mano (pruebas cortas)
            pl = dict(pl, puntos=[(t - o, n) for t, n in pl["puntos"]], voces=[(a - o, b - o, q, tx) for a, b, q, tx in pl["voces"] if en(a) and b <= o + d + 0.3], relato=[dict(r, t=r["t"] - o) for r in pl["relato"] if en(r["t"])])
            p.update(plan=pl, pid=G.CLIPS[x]["p"], n=G.CLIPS[x]["mano"], viaje=VIAJES.get(x)); p["rel"] = [(r["t"], r["d"], r["texto"]) for r in pl["relato"]]
            if p["viaje"] and pl.get("reparte", 9) < V_DUR - 0.05: raise SystemExit(f"{x}: reparten a los {pl['reparte']:.1f} s y la cámara llega a los {V_DUR} s")
        else:
            p["rel"] = e.get("relato", [])
            if p["rel"] and isinstance(p["rel"][0], str):          # el relato manda: la pieza dura lo que tarda en decirlo
                q, L = 0.35, []
                for tx in p["rel"]: dv = voz_relato(tx)[1]; L.append((q, dv, tx)); q += dv + 0.22
                p["rel"] = L; p["d"] = d = round(max(d if tipo != "plano" else 0, q + 0.25) * FPS) / FPS
        if p.get("viaje") and out and out[-1]["tipo"] == "mano": p["antes"] = (out[-1]["x"], round(out[-1]["d"] * FPS), out[-1]["plan"].get("acerca", 1.045))
        out.append(p); t += d
    return out, t


def borde(d, xy, t, f, c, b=4, anchor="mm"): d.text(xy, t, font=f, fill=c, anchor=anchor, stroke_width=b, stroke_fill=(0, 0, 0, c[3] if len(c) > 3 else 255))


_w = {}
def voces_relato():
    """{frase: [archivo, tiempos]} del relator, de todos los episodios (banco.nuevas): lo del episodio 1 se reusa."""
    if not _w: import banco; _w.update(banco.nuevas().get("relator", {}))
    return _w


def voz_palabras(tx):
    """A qué segundo empieza cada palabra del relato."""
    x = voces_relato().get(tx); return [q[0] for q in x[1]["palabras"]] if x else None


def voz_relato(tx):
    """(audio o None, segundos) de una frase del relato que va entre las manos."""
    if tx in voces_relato(): x = wav(voces_relato()[tx][0]); return x, len(x) / SR
    return None, len(tx) / 15 + 0.2


_lee = {}
def cuadro_mano(p, f):
    """Cuadros de la mano ya montada, en orden (o saltando, si se piden sueltos)."""
    r = _lee.get(p["x"])
    if not r or r[1] > f or f - r[1] > 90:
        if r: r[0].kill()
        r = [sp.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{f / FPS:.4f}", "-i", f"{R}/{p['x']}.mp4", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=sp.PIPE), f, None]; _lee[p["x"]] = r
    while r[1] <= f or r[2] is None:
        b = r[0].stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        r[2] = Image.frombytes("RGB", (W, H), b); r[1] += 1
    return r[2]


_vj = [None, None]
def con_viaje(im, p, u):
    """Los primeros 1,6 s: la cámara llega de la otra mesa. Al final se funde con la toma general de la mano, que es la misma cámara."""
    if u >= V_DUR + 0.25: return im
    a, b = p["viaje"]; k = min(int(u * FPS + 1e-6), int(V_DUR * FPS)); r = f"{R}/planos/viaje_{a + 1}_{b + 1}_{k:04d}.jpg"
    if _vj[0] != r:
        import montaje1v1 as V1; j = Image.open(r).convert("RGB").resize((W, H), Image.LANCZOS); j = V1.brillo(j); _vj[:] = r, Image.fromarray(np.clip(np.asarray(j, float) * V1.VIN, 0, 255).astype(np.uint8)).convert("RGBA")          # el mismo acabado que las manos
    v = _vj[1]; z = ease((u - V_DUR + 0.05) / 0.28)
    if u < 0.55 and p.get("antes"):          # arranca con el mismo acercamiento con el que terminó la otra mano, y lo va soltando
        zf = 1 + (p["antes"][2] - 1) * (1 - ease(u / 0.55)); w, h = W / zf, H / zf; v = v.resize((W, H), Image.BICUBIC, box=((W - w) / 2, max(0, H * 0.45 - h / 2), (W + w) / 2, max(0, H * 0.45 - h / 2) + h))          # el mismo encuadre que montaje_duelo.zoom
    if u < ENTRA and p.get("antes"): return Image.blend(ultimo(*p["antes"][:2]), v, ease((u + 1 / FPS) / ENTRA))          # sale fundida de lo último que se vio de la otra mesa
    return v.copy() if z <= 0 else Image.blend(v, im, z)


ENTRA, _ult = 0.17, {}
def ultimo(x, n):
    """El último cuadro que se vio de una mano (el n), entero."""
    if x not in _ult:
        b = sp.run(["ffmpeg", "-loglevel", "error", "-ss", f"{max(0, n - 12) / FPS:.4f}", "-i", f"{R}/{x}.mp4", "-frames:v", "11", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout; _ult[x] = Image.frombytes("RGB", (W, H), b[-W * H * 3:]).convert("RGBA")
    return _ult[x]


_np = {}
def _n(k):
    if k not in _np: _np[k] = sum(x.startswith(k + "_") for x in os.listdir(f"{R}/planos"))
    return _np[k]


def titulo(im, u, a):
    if a <= 0: return
    im.alpha_composite(Image.new("RGBA", (W, H), NOCHE + (int(118 * a),))); y = 520; f = F("gorda", 118); T = "MUNDIAL DE TRUCO"; tr = 7 + 5 * ease(u / 2.5); w = sum(f.getlength(c) + tr for c in T) - tr; x = W / 2 - w / 2
    for c in T: limpio.texto(im, (x, y), c, f, (255, 255, 255), a, "ls", 0.7); x += f.getlength(c) + tr
    g = F("fina", 34); S = "16 inteligencias artificiales  ·  una sola copa"; ImageDraw.Draw(im).rounded_rectangle((W / 2 - 60, y + 38, W / 2 + 60, y + 43), 2, fill=(255, 206, 92, int(255 * a))); limpio.texto(im, (W / 2, y + 98), S, g, (232, 236, 246), a, "mm", 0.7)


def vistas(PZ, p):
    """Hasta qué mano se vio ya cada partido antes de esta pieza (31/12: la tira y el tablero no pueden mostrar menos de lo que se acaba de ver)."""
    return {q["pid"]: q["n"] for q in PZ if q["tipo"] == "mano" and q["t0"] < p["t0"]}


def cuadro(PZ, TOT, nf):
    t = nf / FPS; p = next(x for x in reversed(PZ) if t >= x["t0"] - 1e-6); u = t - p["t0"]; f = int(u * FPS + 1e-6); e = p["e"]
    if p["tipo"] == "plano":
        im = Image.open(f"{R}/planos/{p['x']}_{min(f, _n(p['x']) - 1):04d}.jpg").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
        if e.get("titulo"):
            titulo(im, u, ease((min(p["d"], 4.6) - 0.3 - u) / 0.45))          # entero desde el primer cuadro: es lo primero que se ve
        if e.get("grupo"): cartel_grupo(im, e["grupo"], u, p["d"])
    elif p["tipo"] == "mano":
        im = cuadro_mano(p, f).convert("RGBA"); im = con_viaje(im, p, u) if p.get("viaje") else im; av = p["n"] - 1; V = vistas(PZ, p); sc = {q["id"]: marcador(q["id"], max(av, V.get(q["id"], 0))) for q in PS}; s = {"A": p["plan"]["inicio"]["A"], "B": p["plan"]["inicio"]["B"]}
        for tp, n in p["plan"]["puntos"]:
            if u >= tp + 0.5: s = n
        sc[p["pid"]] = (s["A"], s["B"], max(s.values()) >= 30); modo = getattr(G, "TIRA", "siempre")          # "entre": solo entre mano y mano | "siempre" | "no"
        z = dict(siempre=1.0, no=0.0).get(modo, max(ease((3.0 - u) / 0.35), ease((u - (p["d"] - 1.5)) / 0.35)))
        if z > 0: c = Image.new("RGBA", (W, H), (0, 0, 0, 0)); tira(c, sc, p["pid"]); c = c.crop((0, 0, W, 90)); c.putalpha(c.split()[3].point(lambda v: int(v * z))); im.alpha_composite(c, (0, 0))
        a = 1 - ease(u / 0.22) if not p.get("viaje") else 0
        if a > 0 and p["t0"] > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(150 * a))))
    elif p["tipo"] == "tablero": im = tablero(u, p["d"], *e["avance"], vistas(PZ, p))
    elif p["tipo"] == "cruces": im = cruces(u, p["d"], e.get("fase", FECHA + 1 if FECHA == 3 else FECHA))
    elif p["tipo"] == "campeon": im = campeon(u, p["d"])
    else: im = tablas(u, p["d"], e.get("hasta", FECHA))
    if e.get("cartel"): cartel(im, e["cartel"], u, p["d"])
    relato(im, u, p["rel"], 1060 if p["tipo"] == "mano" else 1500)          # los tableros llegan más abajo: el relato, en dos renglones como mucho
    if getattr(G, "MUESTRA", None): d = ImageDraw.Draw(im); borde(d, (28, H - 24), G.MUESTRA, F("negra", 20), (255, 255, 255, 200), 3, "lm") if p["tipo"] != "mano" else borde(d, (W / 2, 92), G.MUESTRA, F("negra", 16), (255, 255, 255, 200), 3, "mm")
    if t > TOT - 0.5: im.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * min(1, (t - TOT + 0.5) / 0.5)))))
    return im.convert("RGB")


def wav(r):
    x = np.frombuffer(sp.run(["ffmpeg", "-loglevel", "error", "-i", r, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32); return x.copy()


def musica(PZ, N, sube=0.8):
    """La música va solo en los tableros, tablas y planos; entra y sale con un fundido."""
    m = wav(f"{REPO}/demo/truco/sonidos/musica_menu.mp3"); g = np.zeros(N, np.float32); t = np.arange(N, dtype=np.float32) / SR
    for p in PZ:
        if p["tipo"] != "mano": g = np.maximum(g, np.clip(np.minimum((t - p["t0"]) / 0.4 + (1 if p["t0"] == 0 else 0), (p["t0"] + p["d"] - t) / sube), 0, 1))
    return np.resize(m, N) * g


def sonido_nuevo(PZ, TOT, sal):
    """Desde el episodio 2: mezcla.py. La voz manda frase por frase; si algo la tapa o el lugar no es el de la sede, no se arma."""
    import mezcla as Z; N = int(TOT * SR); voz, fx = np.zeros(N, np.float32), np.zeros(N, np.float32); F_ = []
    for p in PZ:
        i = int(p["t0"] * SR)
        if p["tipo"] == "mano":
            o = int(p["off"] * SR); v, x = np.load(f"{R}/{p['x']}/partes.npy")[:, o:o + int(p["d"] * SR)]; n = min(len(v), N - i); voz[i:i + n] += v[:n]; fx[i:i + n] += x[:n]; JU_ = JU[p["pid"]]; q = {"claude": JU_["uno"], "gpt": JU_["dos"]}
            F_ += [(p["t0"] + a, p["t0"] + b, q.get(k, k), tx) for a, b, k, tx in p["plan"]["voces"] if tx] + [(p["t0"] + a, p["t0"] + a + d, "relator", tx) for a, d, tx in p["rel"]]
        else:
            for t0, _, tx in p["rel"]:
                x = voz_relato(tx)[0]; j = i + int(t0 * SR)
                if x is None: raise SystemExit(f"falta grabar: {tx}")
                n = min(len(x), N - j); voz[j:j + n] += x[:n]; F_.append((p["t0"] + t0, p["t0"] + t0 + len(x) / SR, "relator", tx))
    sede = getattr(G, "SEDE", None); r = os.environ.get("AMBIENTE") or Z.ambiente(sede); amb = Z.lazo(Z.leer(r), N) if os.path.exists(r) else np.zeros((2, N), np.float32); de, puestos = Z.detalles(sede, N, F_); print("detalles del lugar en", puestos); V, L = Z.mezclar(voz, fx + de, musica(PZ, N), amb, F_)
    MAL, TAB = Z.controlar(V, L, F_, sede, r); est = V[None] + L; t = np.arange(N) / SR; est = est * np.clip(np.minimum(t / 0.3, (TOT - t) / 0.7), 0, 1)
    json.dump(dict(frases=[[round(a, 3), round(b, 3), q, tx] for a, b, q, tx in sorted(F_)], margen=[[round(a, 2), q, round(v, 1), round(m, 1), tx] for a, q, tx, v, m in TAB], fallas=MAL, sede=sede), open(sal + ".json", "w"), ensure_ascii=False, indent=0)
    ms = [m for *_, m in TAB]; print(f"MEZCLA: {len(F_)} frases, la voz le lleva al fondo {min(ms):.1f} dB como mínimo y {np.median(ms):.1f} en general; {len(MAL)} fallas"); [print("  FALLA", x) for x in MAL[:40]]
    if MAL and not os.environ.get("MEZCLA_PRUEBA"): raise SystemExit("la mezcla no pasa: no se arma nada")
    for n_, x in (("", est), (".voz", V[None].repeat(2, 0)), (".fondo", L)):
        x = x / max(1.0, np.abs(x).max() / 0.98)
        with wave.open(sal[:-4] + n_ + ".wav", "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T * 32767).astype("<i2").tobytes())


def sonido(PZ, TOT, sal):
    if NUEVO: return sonido_nuevo(PZ, TOT, sal)
    N = int(TOT * SR); voz = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
    for p in PZ:
        i = int(p["t0"] * SR)
        if p["tipo"] == "mano": x = np.load(f"{R}/{p['x']}/pista.npy")[:int(p["d"] * SR)]; voz[i:i + len(x)] += x[:N - i]
        else:
            for t0, _, tx in p["rel"]:
                x = voz_relato(tx)[0] if getattr(G, "VOZ_RELATO", False) else None; j = i + int(t0 * SR)
                if x is not None: x = x * (0.16 / (np.sqrt((x[np.abs(x) > 0.02] ** 2).mean()) + 1e-9)); voz[j:j + len(x)] += x[:N - j]
    m = wav(f"{REPO}/demo/truco/sonidos/musica_menu.mp3"); m = m / (np.sqrt((m ** 2).mean()) + 1e-9); g = np.zeros(N, np.float32)
    for p in PZ:
        if p["tipo"] != "mano": g[int(p["t0"] * SR):int((p["t0"] + p["d"]) * SR)] = 1
    k = int(0.8 * SR); c = np.cumsum(np.insert(g.astype(np.float64), 0, 0)); g2 = np.zeros(N, np.float32); g2[k // 2:N - k // 2 + 1] = ((c[k:] - c[:-k]) / k)[:N - k // 2 + 1 - k // 2]; g2[:k // 2] = g2[k // 2]; mus = np.resize(m, N) * g2 * getattr(G, "MUSICA", 0.11)
    a = wav(f"{K}/sonidos/{getattr(G, 'AMBIENTE', 'bodegon.wav')}"); a = a / (np.sqrt((a ** 2).mean()) + 1e-9); e = np.abs(voz); q = int(0.12 * SR); c = np.cumsum(np.insert(e.astype(np.float64), 0, 0)); e = np.concatenate([(c[q:] - c[:-q]) / q, np.zeros(q - 1)]); duck = 1 - 0.45 * np.clip(e / (np.percentile(e[e > 1e-4], 90) if (e > 1e-4).any() else 1), 0, 1)
    est = np.stack([voz + mus + np.resize(np.roll(a, -int(s * SR)), N) * 0.036 * duck for s in (0, 7.3)], 1).astype(np.float32); est *= np.clip(np.minimum(np.arange(N) / SR / 0.5, (TOT - np.arange(N) / SR) / 0.7), 0, 1)[:, None]; est *= 0.89 / (np.abs(est).max() + 1e-9)
    with wave.open(sal, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((est * 32767).astype(np.int16).tobytes())


if __name__ == "__main__":
    import arbitro; arbitro.exigir(G.__name__)          # con una falla no se arma
    R = sys.argv[1]; PZ, TOT = piezas(R); NF = round(TOT * FPS); print(f"{TOT:.1f} s"); [print(f"  {p['t0']:6.2f} {p['d']:5.2f} {p['tipo']} {p['x']}") for p in PZ]
    if sys.argv[2] == "cuadros":
        os.makedirs(sys.argv[4], exist_ok=True)
        for x in sys.argv[3].split(","): cuadro(PZ, TOT, int(float(x) * FPS)).save(f"{sys.argv[4]}/t{float(x):06.2f}.jpg", quality=90)
    elif sys.argv[2] == "sonido": sonido(PZ, TOT, sys.argv[3])          # solo el sonido, antes de renderizar nada
    elif sys.argv[2] == "parte":
        i, n = map(int, sys.argv[3].split("/")); ff = sp.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", f"{sys.argv[4]}.p{i}.mp4"], stdin=sp.PIPE)
        for f in range(i * NF // n, (i + 1) * NF // n): ff.stdin.write(cuadro(PZ, TOT, f).tobytes())
        ff.stdin.close(); assert ff.wait() == 0
    else:
        sal = sys.argv[2]; n = 4; ps = [sp.Popen([sys.executable, __file__, R, "parte", f"{i}/{n}", sal], stdout=sp.DEVNULL) for i in range(n)]; assert not any(p.wait() for p in ps); sonido(PZ, TOT, sal + ".wav"); open(sal + ".txt", "w").write("".join(f"file '{os.path.abspath(sal)}.p{i}.mp4'\n" for i in range(n)))
        e = sp.run(["ffmpeg", "-hide_banner", "-nostats", "-i", sal + ".wav", "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr; ga = -15 - float(e.rsplit("I:", 1)[1].split()[0])
        sp.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", sal + ".txt", "-i", sal + ".wav", "-c:v", "copy", "-af", f"volume={ga:.2f}dB,alimiter=limit=0.77:level=false", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", sal], check=True); [os.remove(f"{sal}.p{i}.mp4") for i in range(n)]; print("OK", sal)
