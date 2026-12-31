"""La interfaz del mano a mano = la del pica pica de a 6, igual (26/12, Valentín: "los subtítulos quiero que queden como los del A6
de pica pica... toda la interfaz, las cartas y eso").

Las funciones no se copian a mano: se leen de prueba4/montaje6.py y se ejecutan adentro de montaje_duelo.py. Así, lo que se
corrija allá sale igual acá. Lo único distinto es lo que obliga ser dos:
- un panel por lado, a la misma altura, en vez de la fila que le tocaba a cada uno en la mesa de seis;
- la libreta con una cara por columna. A 30 (30/12, Valentín: todos los partidos) es la del pica pica, con la raya de malas y buenas (en
  el video acostado, más compacta: no puede llegar a la cara del de la derecha);
  a 15 lleva tres cuadraditos y sin la raya (pedido 16/12);
- los carteles sin "PICA PICA n DE 3" ni nombre de equipo.
"""
import ast, os
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
A6 = os.path.join(AQUI, "..", "prueba4", "montaje6.py")
IGUALES = ["fuente", "medidas", "caja_panel", "panel", "lider", "jugadas_hud", "aviso", "lineas_texto", "subt", "hud", "resalte_puntos",
           "habla_de", "activo_de", "palabras_vistas", "parlante", "rect_panel", "_pisa", "texto_borde", "carta", "bordeada", "tono", "validar_vertical"]
MEDIDAS = ["CP", "PARL_W", "CJ", "PAPEL", "TINTA", "ANCHO_SUBT", "CX_SUBT"]
FILA = 2                          # altura de los dos paneles: la de arriba del pica pica


def _a6():
    src = open(A6, encoding="utf-8").read(); L = src.splitlines(); f, c = {}, {}
    for n in ast.parse(src).body:
        tx = "\n".join(L[n.lineno - 1:n.end_lineno])
        if isinstance(n, ast.FunctionDef): f[n.name] = tx
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name): c[n.targets[0].id] = tx
    return f, c


def _cambio(tx, a, b):
    assert tx.count(a) == 1, f"montaje6.py cambió y la interfaz del mano a mano no se puede armar igual: {a!r}"
    return tx.replace(a, b)


def aplicar(M):
    f, c = _a6(); g = M.__dict__
    V = M.VERT; F = 0 if V else FILA
    for m in M.P["manos"]: m.setdefault("duelo", int(V))      # en vertical, las medidas grandes del pica pica
    for m in M.P["manos"]: m.setdefault("act", list(M.ORDEN))
    g["con_giro"] = lambda n: True
    gb = g["ganador_baza"]; g["ganador_baza"] = lambda bz: gb(bz) if len(bz) > 1 else ({v[0]: e for e, v in M.EQUIPOS.items()}[bz[0][0]], bz[0][0])      # una sola tirada: va ganando
    g["NOMBRE_REAL"] = {k: M.CORTO[k].title().replace("Chatgpt", "ChatGPT") for k in M.ORDEN}         # "EL PROFE (Opus 5.6)", como "EL CALCULADOR (Claude)"
    for x in MEDIDAS: exec(c[x], g)
    g["PANEL"] = {"claude": ("izq", F), "gpt": ("der", F)}
    g["_fc"].clear(); g["_ico"].clear()                                 # la letra gorda del a 6 (en la otra el 4 parece un 9)
    for x in IGUALES: exec(f[x], g)
    exec(_cambio(_cambio(f["texto_borde"], "stroke_fill=(0, 0, 0, 255)", "stroke_fill=(0, 0, 0, fill[3] if len(fill) > 3 else 255)"), "    if sombra:\n", "    if sombra and (len(fill) < 4 or fill[3] > 200):\n"), g)      # al aparecer, el borde aparece junto con la letra (antes entraba negro)
    if V: exec(_cambio(f["resalte_puntos"], "AY + 300 ", "AY + 14 "), g)          # en vertical, el "+1" va entre la libreta y las cartas jugadas: más abajo caía sobre una cara
    # la libreta: mismo papel, tinta, tamaño de cuadradito y números
    a = f["anotador"]
    a = _cambio(a, "for j_, q_ in enumerate(EQUIPOS[eq]):        # las tres caras del equipo\n                ic = icono(q_, 24)\n                im.alpha_composite(ic, (int(cx - 39 + j_ * 26), 12))",
                "for q_ in EQUIPOS[eq]:\n                ic = icono(q_, 30)\n                im.alpha_composite(ic, (int(cx - ic.width / 2), 9))")
    if M.P["a"] <= 15:
        a = _cambio(a, "        ym = 50 + 3 * 40 + 8\n        d.line((12, ym, AW - 16, ym), fill=TINTA + (255,), width=2)\n", "")
        a = _cambio(a, "for g in range(7):", "for g in range(3):")
    elif V: g["AH"] = 404          # el alto de la libreta de montaje6.py
    else:          # acostado, con los siete cuadraditos a ese tamaño le tapaba la cara al de la derecha: los mismos, más juntos
        g["AH"] = 290
        a = _cambio(a, "ym = 50 + 3 * 40 + 8", "ym = 50 + 3 * 28 + 5")
        a = _cambio(a, "sz = 26", "sz = 20")
        a = _cambio(a, "50 + 21 + g * 40 + (16 if g >= 3 else 0)", "50 + 14 + g * 28 + (10 if g >= 3 else 0)")
    if os.environ.get("LUGAR") == "salon":          # 31/12: el número de abajo cuenta los palitos ya dibujados (antes subía por su cuenta y a mitad de camino no coincidían)
        a = _cambio(a, "num = str(int(round(p_ant[eq] + (p[eq] - p_ant[eq]) * min(1.0, max(0.0, u)))))",
                    "num = str(antes + sum(u * 6 - j_ * 0.6 >= 0.5 for g in range(7) for j_ in range(min(5, max(0, p[eq] - 5 * g)) - min(5, max(0, antes - 5 * g)))))")
    g["_anot_base"] = None; exec(a, g)
    if not V: g["ANCHO_SUBT"] = min(g["ANCHO_SUBT"], int(2 * min(M.CX - M.rect_panel("claude")[2], M.rect_panel("gpt")[0] - M.CX)) - 16)      # los paneles van abajo: el subtítulo no los toca
    motivos(M)
    if os.environ.get("LUGAR") == "salon": import sys; sys.path.append(os.path.join(AQUI, "..", "mundial")); import limpio; limpio.aplicar(M)          # el Mundial va más limpio


def motivos(M):
    """El porqué de cada punto con las palabras del a 6: toda la cadena del envido, y en qué estaba la mano al irse al mazo."""
    env, juego, noq, pend, mazo, querido = [], "", "", None, False, None
    for s in M.SEGS:
        tp = s["tipo"]
        if tp == "reparto": env, juego, noq, pend, mazo, querido = [], "", "", None, False, None
        if tp == "puntos":
            if s["por"] == "envido":
                assert env and querido is not None, "envido sin cadena"
                cad = env[1:] if "ENVIDO ENVIDO" in env else env
                s["motivo"] = " + ".join(cad) + ("" if querido else " NO") + (" QUERIDA" if cad[-1] == "FALTA ENVIDO" else " QUERIDO")
            elif noq: s["motivo"] = M.NIVEL[noq] + " NO QUERIDO"
            elif mazo: s["motivo"] = "AL MAZO EN EL " + juego if juego else "AL MAZO SIN CANTAR"
            elif juego: s["motivo"] = juego + " QUERIDO"
            else: s["motivo"] = "LA MANO"
        if s.get("mazo"): mazo = True
        ca = s.get("canto")
        if ca and not s.get("respuesta"):
            if ca in M.TRUCOS: juego = {"QUIERO RETRUCO": "TRUCO", "QUIERO VALE CUATRO": "RETRUCO"}.get(ca, juego)
            else: env.append(ca.upper())
            pend = ca
        elif s.get("respuesta") and pend:
            si = s["respuesta"] == "quiero"
            if pend in M.TRUCOS:
                if si: juego = M.NIVEL[pend]
                else: noq = pend
            else: querido = si
            pend = None


# ---------------------------------------------------------------- dónde cae cada cara, para que nada la tape
def proyecta(M, cam, p, z=1.0):
    from mesa_datos import CAMS
    loc, mira, lens = CAMS[cam]; v = np.array(mira, float) - loc; v /= np.linalg.norm(v); r = np.cross(v, [0, 0, 1.0]); r /= np.linalg.norm(r); u = np.cross(r, v)
    q = np.array(p, float) - loc; zz = q @ v; F = lens / 36 * max(M.W, M.H); X, Y = M.W / 2 + F * (q @ r) / zz, M.H / 2 - F * (q @ u) / zz; w, h = M.W / z, M.H / z
    return (X - (M.W * 0.5 - w / 2)) * z, (Y - min(max(0.45 * M.H - h / 2, 0), M.H - h)) * z, F / zz * z


CARA, RADIO = (0.74, 0.0, 1.355), 0.31


def cara(M, cam, k, z=1.0):
    s = -1 if k == "claude" else 1; x, y, e = proyecta(M, cam, (s * CARA[0], CARA[1], CARA[2]), z); r = RADIO * e
    return x, y, r


def revisar(M, tomas):
    """Ningún panel, ni la libreta, ni la tira de cartas jugadas puede pisar la cara del que habla ni la de enfrente."""
    out = []; hc = int(round(M.CP * 1.54))
    caja = {f"panel de {k}": M.rect_panel(k) for k in M.ORDEN}
    caja["libreta"] = (M.AX, M.AY, M.AX + M.AW, M.AY + M.AH); caja["cartas jugadas"] = (22, 16, 22 + 2 * M.CJ + 14, 16 + 44 + 80 + int(M.CJ * 1.54))
    if M.VERT:
        y1 = M.medidas(1)["ysub"]; caja["cartas jugadas"] = (M.W - 70 - 2 * 106 + 14, 250, M.W - 70, 250 + 44 + 2 * 58 + 142); caja["subtítulo"] = (M.CX_SUBT - M.ANCHO_SUBT / 2, y1 - 2 * int(68 * 0.92) - 30, M.CX_SUBT + M.ANCHO_SUBT / 2, y1 + 12)
    for cam in sorted({c for _, c, _ in tomas}):
        for k in M.ORDEN:
            if cam.startswith("hombro_") and not cam.endswith(k): continue           # el de espaldas, adelante
            if cam in ("claude", "gpt") and cam != k or cam.startswith("alta_") and not cam.endswith(k): continue
            for z in (1.0, 1.05):
                x, y, r = cara(M, cam, k, z)
                if cam != "muestra" and M.VERT and not (60 < x - r and x + r < 1020): out.append(f"{cam}: la cara de {k} se corta al costado ({x - r:.0f} a {x + r:.0f})")
                for n, (x0, y0, x1, y1) in caja.items():
                    dx, dy = max(x0 - x, 0, x - x1), max(y0 - y, 0, y - y1); d = (dx * dx + dy * dy) ** 0.5
                    if d < r * 0.97: out.append(f"{cam}: {n} pisa la cara de {k} por {r - d:.0f} px (z={z})")
    return out


def parlante_cabeza(M, lz, cam, k, z, t):
    """En la toma de arriba, el parlante al lado de la cabeza del que habla, como en el a 6. Nunca sobre un panel, la libreta o las cartas."""
    if os.environ.get("LUGAR") == "salon": return
    from PIL import Image, ImageDraw
    x, y, r = cara(M, cam, k, z); oc = [M.rect_panel(q) for q in M.ORDEN] + [(M.W - 260, 0, M.W, M.AY + M.AH + 26), (0, 0, 300, 300)]; s = -1 if k == "claude" else 1
    for X, Y in ((x - s * (r + 160), y - r * 0.25), (x + s * (r + 50), y + 25)):       # al costado y con aire: ni el sombrero ni la boina lo tocan cuando se inclinan a tirar
        b = (X - 45, Y - 60, X + 45, Y + 10)
        if b[0] > 4 and b[1] > 4 and b[2] < M.W - 4 and not any(M._pisa(b, o) for o in oc): break
    else: return
    cp = Image.new("RGBA", (90, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(cp)
    for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)): M.parlante(d, 14 + dx, 13 + dy, 2.2, (0, 0, 0, 255), t)
    M.parlante(d, 14, 13, 2.2, (255, 255, 255, 255), t); lz.alpha_composite(cp, (int(X - 45), int(Y - 60)))


# ---------------------------------------------------------------- 31/12 (Valentín): "La tipografía siempre tiene que ser la misma, la de los subtítulos"
def una_letra(M, escala=1.5):
    """Todo lo que se escribe en pantalla va en VT323. Las que eran Silkscreen se agrandan para que tengan el mismo peso y suben un poco: así quedan centradas donde estaban."""
    from PIL import ImageFont
    g, _f, _tb = M.__dict__, {}, M.texto_borde; ruta = os.path.join(AQUI, "..", "prueba4", "fuentes", "VT323-Regular.ttf")

    def fuente(nombre, s):
        s = int(s)
        if (nombre, s) not in _f: f = ImageFont.truetype(ruta, s if nombre == "vt" else int(round(s * escala))); f.sube = 0 if nombre == "vt" else round(s * 0.10); f.size = s; _f[(nombre, s)] = f          # .size queda en el tamaño pedido: hay cálculos que lo usan
        return _f[(nombre, s)]

    def texto_borde(d, xy, txt, f, fill, borde=3, sombra=True): return _tb(d, (xy[0], xy[1] - getattr(f, "sube", 0)), txt, f, fill, borde, sombra)
    g["fuente"], g["texto_borde"] = fuente, texto_borde


def leible(M):
    """31/12: que se lea en un celular. Los nombres van solos (sin apodo), grandes y con el color de cada uno aclarado hasta que se despegue del fondo azul."""
    def claro(c, meta=158):
        c = [float(v) for v in c[:3]]; L = lambda q: 0.2126 * q[0] + 0.7152 * q[1] + 0.0722 * q[2]
        while L(c) < meta: c = [v + (255 - v) * 0.06 for v in c]
        return tuple(int(v) for v in c)
    for k in M.ORDEN: M.COL[k] = claro(M.COL[k])
    M.APODO.update({k: M.CORTO[k] for k in M.ORDEN}); M.__dict__["NOMBRE_REAL"] = {k: "" for k in M.ORDEN}; M.__dict__["TAM_NOMBRE"], M.__dict__["TAM_QUIEN"], M.__dict__["TAM_LIMPIO"] = 26, 31, 34; M.__dict__["TAM_MAS"] = (124, 42, 38); M.__dict__["TAM_SUBT"] = (80, 72)
    med = M.medidas
    def medidas(n=None):
        d = dict(med(n))
        if d["cp"] == 84: d["cp"] = 116
        return d
    M.medidas = M.__dict__["medidas"] = medidas
