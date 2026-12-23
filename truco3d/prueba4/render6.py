"""Renders del partido de a 6 (20/12, "yanquis contra el resto del mundo"), con escena6.py.

  PARTIDO=a6_partido.json R6=/tmp/r6x python3 render6.py           # todo, salteando lo que ya existe
  SHARD=3/20 ...                                                     # solo la parte 3 de 20 (para GitHub Actions)
  SOLO=plan ...                                                      # cuenta los renders y no hace nada

Qué se renderiza (todo a 1920x1080, 16 muestras):
- toma alta (en diagonal) por cada estado de la mesa de cada mano; en la pica pica, los que ya jugaron su mano a mano
  quedan sin cartas y en la mesa solo están las cartas del mano a mano que se juega;
- cada carta tirada, en 3D, cuadro por cuadro (solo el recorte que cambia) y el "N en mesa";
- el giro del reparto (72 cuadros a 30 fps) en cada redonda y en el primer mano a mano de cada pica pica;
- primeros planos de los seis (caras y bocas) y los primeros planos de las señas (cada gesto que pasa en el partido).
"""
import json, math, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PARTIDO = os.environ.get("PARTIDO", "a6_partido.json")
P = json.load(open(os.path.join(AQUI, "..", "partidos", PARTIDO)))
OUT = os.environ.get("R6", "/tmp/r6x")
ORD = P["jugadores"]
MESA = 6
GIRO_FPS, GIRO_N = 30, 72
ESCALA = 0.55
# (ángulo, borde de la mesa, corrimiento sobre el lado), igual que escena6.py
J = {"claude": (180, 1.15, 0.0), "deepseek": (-90, 0.725, -0.56), "gpt": (-90, 0.725, 0.56),
     "qwen": (0, 1.15, 0.0), "gemini": (90, 0.725, -0.56), "mistral": (90, 0.725, 0.56)}
POSES = {"n": ({}, (0, 1)), "piensa": ({"mirada": -1}, (0,)), "ceja": ({"ceja": 1}, (0, 1)),
         "sonrisa": ({"sonrisa": 1}, (0,)), "sorpresa": ({"sorpresa": 1}, (0,)), "sudor": ({"sudor": 1, "ceja": -1}, (0, 1))}
RES = os.environ.get("RES", "1920,1080,16").split(",")     # RES=96,54,1 para probar todo rápido
MANOS = {m["n"]: m for m in P["manos"]}
# 23/12: tomas de caras que pide el montaje (python3 montaje6.py con TOMAS=... las escribe): [hora, plano, quién, pose, giro]
F_TOMAS = os.path.join(AQUI, "..", "partidos", PARTIDO.replace("_partido.json", "_tomas.json"))
TOMAS = json.load(open(F_TOMAS)) if os.path.exists(F_TOMAS) else dict(caras=[], senas=[], lentas=[], festejos=[])
HORAS = os.environ.get("HORAS", "1")          # HORAS=0: todo de día


def hora(n):
    """23/12: la luz avanza con el partido: tarde, atardecer y, para las últimas vueltas, noche con la guirnalda."""
    if HORAS == "0":
        return 0
    v, tot = MANOS[n]["vuelta"], P["manos"][-1]["vuelta"]
    return 0 if v <= round(tot * 0.4) else 1 if v <= round(tot * 0.7) else 2


FASES = {0: dict(ladeo=0, cabeceo=0), 1: dict(ladeo=3.2, cabeceo=-1.5), 2: dict(ladeo=-3.2, cabeceo=1.5)}
CARA_POSE = {"n": {}, "ceja": {"ceja": 1}, "sudor": {"sudor": 1, "ceja": -1}, "sorpresa": {"sorpresa": 1},
             "risa": {"cara": "risa"}, "picaro": {"cara": "picaro"}, "enojo": {"cara": "enojo"}, "sonrisa": {"sonrisa": 1}}


def cara(h, plano, k, pose, gi, f, b):
    """b: 0 cerrada, 5 a medio abrir, 1 abierta, p pestañeo."""
    return f"{OUT}/c{h}_{plano}_{k}_{pose}{gi:+d}_{f}{b}.png"


def festejo(h, eq, f):
    return f"{OUT}/fest{h}_{eq}_{f}.png"


def lenta(n, s, f=None):
    return f"{OUT}/lenta_m{n}_{s}.json" if f is None else f"{OUT}/lenta_m{n}_{s}_{f:02d}.png"


N_LENTA = 40


def _xy(k, r, lat):
    th, edge, off = J[k]
    t = math.radians(th)
    lat = off + lat
    return r * math.cos(t) - lat * math.sin(t), r * math.sin(t) + lat * math.cos(t)


# vasos (uno por jugador, a su izquierda) y botellas, como en escena6.py
VASOS = [_xy(k, J[k][1] - 0.15, -0.36) for k in J]
BOTELLAS = [(-0.06, 0.585), (0.1, 0.6)]


R_SILLA = {"claude": 1.5, "qwen": 1.5, "deepseek": 1.1, "gpt": 1.1, "gemini": 1.1, "mistral": 1.1}
JUGADAS_XY = []
for _q in R_SILLA:
    _sx, _sy = _xy(_q, R_SILLA[_q], 0.0)
    _a = math.atan2(_sy, _sx)
    for _i in range(3):
        JUGADAS_XY.append(((0.36 + 0.075 * _i) * math.cos(_a) - math.sin(_a) * 0.03 * (_i - 1),
                           (0.2 + 0.045 * _i) * math.sin(_a) + math.cos(_a) * 0.03 * (_i - 1)))


def mazo(k):
    """El mazo a la derecha de quien reparte (o a la izquierda si ahí hay un vaso, una botella o las cartas de otro):
    se busca el primer lugar libre."""
    th, edge, off = J[k]
    for r, lat in ((edge - 0.30, 0.36), (edge - 0.30, 0.46), (edge - 0.36, 0.30), (edge - 0.30, -0.42),
                   (edge - 0.36, -0.5), (edge - 0.42, 0.36), (edge - 0.30, -0.15), (edge - 0.30, 0.15),
                   (edge - 0.30, 0.0), (edge - 0.26, -0.2), (edge - 0.26, 0.2)):
        x, y = _xy(k, r, lat)
        if any(math.hypot(x - a, y - b) < 0.2 for a, b in VASOS + BOTELLAS):
            continue
        # 22/12: ni sobre las cartas jugadas, que van en ronda alrededor del centro
        if any(math.hypot(x - a, y - b) < 0.2 for a, b in JUGADAS_XY):
            continue
        # las cartas que se reparten boca abajo delante de cada uno
        # (22/12: también las propias del que reparte: en el pica pica de ChatGPT y Mistral se enciman con el mazo)
        if any(math.hypot(x - a, y - b) < 0.26 for q in J for a, b in [_xy(q, J[q][1] - 0.15, -0.03)]):
            continue
        return [round(x, 3), round(y, 3)], th - 90 + 8
    # 22/12: si ninguno de los de siempre sirve, el lugar libre más cercano a su derecha
    libres = []
    for r in [edge - 0.2 - 0.02 * i for i in range(16)]:
        for lat in [-0.7 + 0.05 * j for j in range(29)]:
            x, y = _xy(k, r, lat)
            if (any(math.hypot(x - a, y - b) < 0.2 for a, b in VASOS + BOTELLAS + JUGADAS_XY)
                    or any(math.hypot(x - a, y - b) < 0.26 for q in J for a, b in [_xy(q, J[q][1] - 0.15, -0.03)])):
                continue
            libres.append((abs(lat - 0.36) + abs(r - (edge - 0.30)), x, y))
    if libres:
        _, x, y = min(libres)
        return [round(x, 3), round(y, 3)], th - 90 + 8
    raise SystemExit(f"no hay lugar para el mazo de {k}")


def tiradas(m):
    t = []
    for e in m["eventos"]:
        if e["tipo"] == "tirar":
            t.append(e["carta"])
        if e["tipo"] == "puntos" and max(e["marcador"].values()) >= P["a"]:
            break
    return t


def cam_alta(n):
    return "ALTA" if MANOS[n]["vuelta"] % 2 else "ALTA2"     # la misma cámara en toda la vuelta (pica pica incluida)


def con_giro(n):
    return MANOS[n]["duelo"] in (None, 1)


def sin_cartas(n):
    """En la pica pica: los que ya jugaron su mano a mano en esta vuelta (sus cartas ya no están)."""
    m = MANOS[n]
    if not m["duelo"]:
        return []
    return [p for x in P["manos"] if x["vuelta"] == m["vuelta"] and x["duelo"] and x["duelo"] < m["duelo"]
            for p in x["act"]]


def giro_cam(n, f):
    a0, a1 = (-152, -116) if MANOS[n]["vuelta"] % 2 else (-64, -28)
    u = f / (GIRO_N - 1)
    u = u * u * (3 - 2 * u)
    t = math.radians(a0 + (a1 - a0) * u)
    r, z = 3.45 - 0.25 * u, 2.55 - 0.15 * u
    return [[round(r * math.cos(t), 4), round(r * math.sin(t), 4), round(z, 4)], [0, 0, 0.72], 24]


def reparto_t(f):
    a, b = GIRO_N // 12, GIRO_N - GIRO_N // 6
    return round(min(max((f - a) / b, 0), 1), 4)


def orden_reparto(n):
    m = MANOS[n]
    i0 = ORD.index(m["mano"])
    return [ORD[(i0 + j) % 6] for j in range(6)]


def clave_giro(n):
    m = MANOS[n]
    return (m["reparte"], m["mano"], m["vuelta"] % 2, hora(n))


def alta(n, s):
    return f"{OUT}/a_m{n}_{s}.png"


def tiro(n, s):
    return f"{OUT}/tiro_m{n}_{s}.json"


def muestra(n):
    return f"{OUT}/muestra_m{n}.json"


def mesa_still(n):
    return f"{OUT}/mesa_m{n}.png"


def giro(n, f):
    return f"{OUT}/g_m{n}_{f:02d}.png"


def cu(k, pose, b=0):
    return f"{OUT}/cu_{k}_{pose}{b}.png"


def alta_mazo(n):
    return f"{OUT}/a_m{n}_mazo.png"


def sena(k, g, h=0):
    return f"{OUT}/sena{h}_{k}_{g}.png"


def pov(n, s, oye, habla, b):
    return f"{OUT}/pov_m{n}_{s}_{oye}_{habla}{b}.png"


def grupos():
    """Lista de (nombre, n, trabajos): cada grupo corre en una sesión de Blender con las cartas de la mano n."""
    G = []
    for m in P["manos"]:
        n = m["n"]
        mz, yw = mazo(m["reparte"])
        t = tiradas(m)
        sc = sin_cartas(n)
        base = dict(repartido=True, mazo=mz, mazo_yaw=yw, sin_cartas=sc, cam=cam_alta(n))
        T = [dict(base, out=alta(n, s), jugadas=t[:s]) for s in range(len(t) + 1)]
        am = next((e for e in m["eventos"] if e["tipo"] == "al_mazo"), None)
        if am:      # 22/12: se fueron al mazo: las cartas que les quedan, boca abajo
            T.append(dict(base, out=alta_mazo(n), jugadas=t, boca_abajo=am["con"]))
        G.append(("alta", n, T))
        T = [dict(base, out=tiro(n, s), tipo="tiro", carta=t[s - 1], frames=10, jugadas=t[:s - 1])
             for s in range(1, len(t) + 1)]
        k = 0
        for e in m["eventos"]:
            if e["tipo"] == "tirar":
                k += 1
            if e["tipo"] == "muestra":
                T.append(dict(base, out=muestra(n), tipo="muestra", muestra=dict(quien=e["quien"], cartas=e["cartas"]),
                              mesa=mesa_still(n), frames=40, jugadas=t[:k]))
                break
        G.append(("tiro", n, T))
        if con_giro(n):
            T = [dict(out=giro(n, f), cam=giro_cam(n, f), jugadas=[], repartido=False, mazo=mz, mazo_yaw=yw,
                      reparto_t=reparto_t(f), orden_reparto=orden_reparto(n)) for f in range(GIRO_N)]
            G.append(("giro", n, T))
    # primeros planos y señas: con las cartas de la mano 1 (no se ven)
    T = []
    for k in ORD:
        for pn, (pose, bocas) in POSES.items():
            for b in bocas:
                T.append(dict(out=cu(k, pn, b), cam="CU_" + k, jugadas=[], repartido=False, sin_mazo=True,
                              pose={k: pose}, boca={k: b}))
    G.append(("cu", 1, T))
    # 22/12: solo las señas que se ven; 23/12: con la luz de esa mano
    gestos = sorted({(hora(m["n"]), e["quien"], e["gesto"]) for m in P["manos"] for e in m["eventos"]
                     if e["tipo"] == "sena" and (e["vio"] or e.get("mentira"))})
    for h in range(3):
        T = [dict(out=sena(k, g, h), cam="SENA_" + k, jugadas=[], repartido=False, sin_mazo=True, pose={k: {"gesto": g}})
             for hh, k, g in gestos if hh == h]
        T += [dict(out=sena(k, "n", h), cam="SENA_" + k, jugadas=[], repartido=False, sin_mazo=True, pose={k: {}})
              for k in sorted({k for hh, k, _ in gestos if hh == h})]
        for hh, plano, k, pose, gi in sorted(tuple(x) for x in TOMAS["caras"]):
            if hh != h:
                continue
            for f in FASES:
                bs = ["0"] if pose == "sorpresa" else ["0", "5", "1"] + (["p"] if pose in ("n", "ceja", "picaro", "sudor", "enojo") else [])
                for b in bs:
                    pz = dict(CARA_POSE[pose], **FASES[f], giro=16 * gi, mx=gi, pesta=int(b == "p"))
                    T.append(dict(out=cara(h, plano, k, pose, gi, f, b), cam=f"{plano}_{k}", jugadas=[], repartido=False,
                                  sin_mazo=True, pose={k: pz}, boca={k: {"0": 0, "5": 0.5, "1": 1, "p": 0}[b]}))
        for hh, eq in sorted(tuple(x) for x in TOMAS["festejos"]):
            if hh == h:
                for f in FASES:
                    T.append(dict(out=festejo(h, eq, f), cam="FEST_" + eq, jugadas=[], repartido=False, sin_mazo=True,
                                  pose={k: (dict(CARA_POSE["risa"], **FASES[f], salto=0.12 * (f % 2)) if P["equipos"][k] == eq
                                            else dict(CARA_POSE["enojo" if i % 2 else "sudor"], ladeo=2 * f, cabeceo=8)) for i, k in enumerate(ORD)},
                                  boca={k: 1 if P["equipos"][k] == eq else 0 for k in ORD}))
        if T:
            G.append(("cara", -1 - h, T))
    # 23/12: la carta que define, en cámara lenta y de cerca
    for n, s in TOMAS["lentas"]:
        m = MANOS[n]
        mz, yw = mazo(m["reparte"])
        t = tiradas(m)
        q = next(e["quien"] for e in m["eventos"] if e.get("carta") == t[s - 1] and e["tipo"] == "tirar")
        G.append(("lenta", n, [dict(repartido=True, mazo=mz, mazo_yaw=yw, sin_cartas=sin_cartas(n), cam="ALTA", tipo="lenta",
                                    out=lenta(n, s), carta=t[s - 1], frames=N_LENTA, jugadas=t[:s - 1], pose={q: {"ceja": 1}})]))
    pj = os.path.join(OUT, "pov.json")
    if os.path.exists(pj):
        T = {}
        for n, s, oye, habla in json.load(open(pj)):
            m = MANOS[n]
            mz, yw = mazo(m["reparte"])
            for b in (0, 1):
                T.setdefault(n, []).append(dict(out=pov(n, s, oye, habla, b), cam=f"POV_{oye}_{habla}",
                                                jugadas=tiradas(m)[:s], repartido=True, mazo=mz, mazo_yaw=yw,
                                                boca={habla: b}, sin_cartas=sin_cartas(n)))
        G += [("pov", n, T[n]) for n in sorted(T)]
    return G


def correr(nombre, n, T, sufijo=""):
    m = MANOS[max(n, 1)]
    h = -1 - n if n < 0 else 0 if nombre == "cu" else hora(n)          # 23/12: la luz de esa mano (o de ese juego de caras)
    g = f"{OUT}/guion_m{n}{'cu' if nombre == 'cu' else ''}.json"
    json.dump(dict(manos=m["cartas"], hora=h, set="patio", estilo_video="santi", marcas=False, bebida="mate",
                   escala_cartas=ESCALA, mesa=MESA), open(g, "w"))
    T = [t for t in T if not os.path.exists(t["out"])]
    if not T:
        return
    tj = f"{OUT}/trab_{nombre}_m{n}{sufijo}.json"
    json.dump(T, open(tj, "w"))
    print("mano", n, nombre, len(T), "renders", flush=True)
    r = subprocess.run([sys.executable, os.path.join(AQUI, "escena6.py"), tj, os.path.join(AQUI, "..", "cartas"), *RES],
                       env=dict(os.environ, GUION=g),
                       stdout=open(f"{OUT}/log_{nombre}_m{n}{sufijo}.txt", "w"), stderr=subprocess.STDOUT)
    if r.returncode:        # se sigue con lo demás; la falla queda anotada (y el log, con la validación que no pasó)
        print("FALLÓ", nombre, n, sufijo, flush=True)
        with open(f"{OUT}/FALLAS.txt", "a") as f:
            f.write(f"{nombre} m{n}{sufijo}: " + open(f"{OUT}/log_{nombre}_m{n}{sufijo}.txt").read()[-600:] + "\n")


PESO = {"alta": 1.0, "tiro": 0.25, "giro": 0.45, "cu": 0.8, "sena": 0.6, "pov": 1.0, "cara": 0.7, "lenta": 30.0}

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    G = grupos()
    # el giro se renderiza una vez por clave (mismo reparto, misma cámara) y se enlaza
    hechos = {}
    G2 = []
    for nombre, n, T in G:
        if nombre == "giro":
            c = clave_giro(n)
            if c in hechos:
                for f in range(GIRO_N):
                    if not os.path.lexists(giro(n, f)):
                        os.symlink(os.path.basename(giro(hechos[c], f)), giro(n, f))
                continue
            hechos[c] = n
        G2.append((nombre, n, T))
    # partes del mismo tamaño (aprox.), para repartir en varias máquinas: cada grupo grande se parte en trozos
    trozos = []
    for nombre, n, T in G2:
        tam = 12 if nombre in ("giro", "tiro") else 18 if nombre == "cara" else 8
        for i in range(0, len(T), tam):
            trozos.append((nombre, n, T[i:i + tam], f"_{i // tam}"))
    if os.environ.get("SOLO") == "plan":
        from collections import Counter
        c = Counter()
        for nombre, n, T, _ in trozos:
            c[nombre] += len(T)
        print(dict(c), "trozos:", len(trozos))
        sys.exit()
    shard = os.environ.get("SHARD")
    if shard:
        k, tot = (int(x) for x in shard.split("/"))
        carga = [0.0] * tot
        mios = []
        for tr in sorted(trozos, key=lambda x: -len(x[2]) * PESO[x[0]]):
            j = min(range(tot), key=lambda i: carga[i])
            carga[j] += len(tr[2]) * PESO[tr[0]]
            if j == k:
                mios.append(tr)
        trozos = mios
    if os.environ.get("MANOS"):          # MANOS=2,6 para probar solo esas manos
        solo = {int(x) for x in os.environ["MANOS"].split(",")}
        trozos = [t for t in trozos if t[1] in solo]
    if os.environ.get("TIPOS"):          # TIPOS=giro,tiro para rehacer solo esas tomas
        tipos = set(os.environ["TIPOS"].split(","))
        trozos = [t for t in trozos if t[0] in tipos]
    for nombre, n, T, suf in trozos:
        correr(nombre, n, T, suf)
    print("listo", flush=True)
