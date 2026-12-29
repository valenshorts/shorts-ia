"""Renders de un partido mano a mano (22/12, "Opus 5.6 vs Opus 5.5"), con escena_duelo.py. Mismo esquema que render6.py.

  PARTIDO=opus1 R6=/tmp/rd python3 render_duelo.py     # todo, salteando lo que ya existe
  SHARD=3/16 ...                                        # solo la parte 3 de 16 (para GitHub Actions)
  SOLO=plan ...                                         # cuenta los renders y no hace nada
  MANOS=2,6  TIPOS=alta,pov ...                         # solo esas manos o esas tomas

Tomas: alta en diagonal por estado de la mesa, giro del reparto, carta tirada y "N en mesa" en 3D cuadro por cuadro,
primeros planos, y primera persona del que piensa (sus cartas adelante, el rival enfrente).
"""
import json, math, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from guion_duelo import P, EV

OUT = os.environ.get("R6", "/tmp/rd")
ORD = ["claude", "gpt"]
MESA = 6
GIRO_FPS, GIRO_N = 30, 72
ESCALA = 0.55
J = {"claude": (180, 0.95), "gpt": (0, 0.95)}      # ángulo y borde de la mesa, igual que escena_duelo.py
POSES = {"n": ({}, (0, 1)), "ceja": ({"ceja": 1}, (0, 1)), "sonrisa": ({"sonrisa": 1}, (0,)),
         "sudor": ({"sudor": 1, "ceja": -1}, (0, 1))}
# VERT=1: vertical de verdad (1080x1920) para los Shorts, con cámaras propias y sin el giro del reparto
VERT = bool(os.environ.get("VERT"))
RES = os.environ.get("RES", "1080,1920,16" if VERT else "1920,1080,16").split(",")      # RES=480,270,2 para probar todo rápido
MANOS = {m["n"]: m for m in P["manos"]}


def mazo(k):
    """El mazo a la derecha de quien reparte, lejos de las cartas repartidas y del vaso (que va a la izquierda)."""
    th, edge = J[k]
    t = math.radians(th)
    r, lat = edge - 0.30, 0.36
    return [round(r * math.cos(t) - lat * math.sin(t), 3), round(r * math.sin(t) + lat * math.cos(t), 3)], th - 90 + 8


def tiradas(m):
    return [e["carta"] for e in m["eventos"] if e["tipo"] == "tirar"]


def cam_alta(n):
    if VERT:
        return "VERT" if n % 2 else "VERT2"
    return "ALTA" if n % 2 else "ALTA2"


def giro_cam(n, f):
    a0, a1 = (-150, -122) if n % 2 else (-58, -30)
    u = f / (GIRO_N - 1)
    u = u * u * (3 - 2 * u)
    t = math.radians(a0 + (a1 - a0) * u)
    r, z = 3.6 - 0.2 * u, 3.0 - 0.15 * u
    return [[round(r * math.cos(t), 4), round(r * math.sin(t), 4), round(z, 4)], [0, 0, 0.8], 21]       # abierto: los paneles de los costados no tapan a nadie


def reparto_t(f):
    a, b = GIRO_N // 12, GIRO_N - GIRO_N // 6
    return round(min(max((f - a) / b, 0), 1), 4)


def orden_reparto(n):
    mano = MANOS[n]["mano"]
    return [mano] + [k for k in ORD if k != mano]


def clave_giro(n):
    """El giro solo depende de quién reparte y de la cámara (las cartas van boca abajo)."""
    return MANOS[n]["reparte"], n % 2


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


def pov(n, s, quien):
    return f"{OUT}/pov_m{n}_{s}_{quien}.png"


def tomas_pov():
    """(mano, cartas tiradas, quién piensa) de cada pensamiento del guion."""
    out, est = set(), 0
    for e in EV:
        if e["tipo"] == "reparto":
            est = 0
        if e.get("piensa"):
            out.add((e["mano"], est, e["quien"]))
        if "tira" in e:
            est += 1
    return sorted(out)


def grupos():
    """Lista de (tipo, n, trabajos): cada grupo corre en una sesión de Blender con las cartas de la mano n."""
    G = []
    for n, m in MANOS.items():
        mz, yw = mazo(m["reparte"])
        t = tiradas(m)
        base = dict(repartido=True, mazo=mz, mazo_yaw=yw, cam=cam_alta(n))
        G.append(("alta", n, [dict(base, out=alta(n, s), jugadas=t[:s]) for s in range(len(t) + 1)]))
        T = [dict(base, out=tiro(n, s), tipo="tiro", carta=t[s - 1], frames=10, jugadas=t[:s - 1])
             for s in range(1, len(t) + 1)]
        k = 0
        for e in m["eventos"]:
            k += e["tipo"] == "tirar"
            if e["tipo"] == "muestra":
                T.append(dict(base, out=muestra(n), tipo="muestra", muestra=dict(quien=e["quien"], cartas=e["cartas"]),
                              mesa=mesa_still(n), frames=12, jugadas=t[:k]))
        G.append(("tiro", n, T))
        G.append(("giro", n, [dict(out=giro(n, f), cam=giro_cam(n, f), jugadas=[], repartido=False, mazo=mz, mazo_yaw=yw,
                                   reparto_t=reparto_t(f), orden_reparto=orden_reparto(n)) for f in range(GIRO_N)]))
        G.append(("pov", n, [dict(base, out=pov(n, s, q), cam=("VPOV_" if VERT else "POV_") + q, jugadas=t[:s])
                             for n_, s, q in tomas_pov() if n_ == n]))
    G.append(("cu", 1, [dict(out=cu(k, pn, b), cam=("VCU_" if VERT else "CU_") + k, jugadas=[], repartido=False, sin_mazo=True,
                             pose={k: pose}, boca={k: b})
                        for k in ORD for pn, (pose, bocas) in POSES.items() for b in bocas]))
    return [g for g in G if g[2]]


def correr(tipo, n, T, sufijo=""):
    g = f"{OUT}/guion_m{n}.json"
    json.dump(dict(manos=MANOS[n]["cartas"], set="patio", estilo_video="santi", marcas=False, bebida="mate",
                   escala_cartas=ESCALA, mesa=MESA), open(g, "w"))
    T = [t for t in T if not os.path.exists(t["out"])]
    if not T:
        return
    tj, log = f"{OUT}/trab_{tipo}_m{n}{sufijo}.json", f"{OUT}/log_{tipo}_m{n}{sufijo}.txt"
    json.dump(T, open(tj, "w"))
    print("mano", n, tipo, len(T), "renders", flush=True)
    with open(log, "w") as f:
        r = subprocess.run([sys.executable, os.path.join(AQUI, "escena_duelo.py"), tj, os.path.join(AQUI, "..", "cartas"),
                            *RES], env=dict(os.environ, GUION=g), stdout=f, stderr=subprocess.STDOUT)
    if r.returncode:        # se sigue con lo demás; la falla queda anotada
        print("FALLÓ", tipo, n, sufijo, flush=True)
        with open(f"{OUT}/FALLAS_{tipo}_m{n}{sufijo}.txt", "w") as f:
            f.write(open(log).read()[-900:] + "\n")


PESO = {"alta": 1.0, "tiro": 2.5, "giro": 1.0, "cu": 0.9, "pov": 1.1}     # un tiro son 10 recortes chicos


def enlazar_giros(G):
    """El giro se renderiza una vez por clave; en las otras manos se enlaza. Devuelve los grupos a renderizar."""
    hechos, out = {}, []
    for tipo, n, T in G:
        if tipo == "giro":
            c = clave_giro(n)
            if c in hechos:
                for f in range(GIRO_N):
                    if not os.path.lexists(giro(n, f)):
                        os.symlink(os.path.basename(giro(hechos[c], f)), giro(n, f))
                continue
            hechos[c] = n
        out.append((tipo, n, T))
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    G = grupos()
    G = [g for g in G if g[0] != "giro"] if VERT else enlazar_giros(G)
    if os.environ.get("SOLO") == "enlaces":
        sys.exit()
    # trozos parejos, para repartir entre varias máquinas
    trozos = []
    for tipo, n, T in G:
        tam = {"giro": 12, "tiro": 4}.get(tipo, 8)
        trozos += [(tipo, n, T[i:i + tam], f"_{i // tam}") for i in range(0, len(T), tam)]
    # MANOS y TIPOS se filtran antes de repartir; los primeros planos sirven para todas las manos
    if os.environ.get("MANOS"):
        solo = {int(x) for x in os.environ["MANOS"].split(",")}
        trozos = [t for t in trozos if t[1] in solo or t[0] == "cu"]
    if os.environ.get("TIPOS"):
        trozos = [t for t in trozos if t[0] in os.environ["TIPOS"].split(",")]
    if os.environ.get("SOLO") == "plan":
        c = {}
        for tipo, n, T, _ in trozos:
            c[tipo] = c.get(tipo, 0) + len(T)
        print(c, "trozos:", len(trozos))
        sys.exit()
    if os.environ.get("SHARD"):
        k, tot = (int(x) for x in os.environ["SHARD"].split("/"))
        carga, mios = [0.0] * tot, []
        for tr in sorted(trozos, key=lambda x: -len(x[2]) * PESO[x[0]]):
            j = min(range(tot), key=lambda i: carga[i])
            carga[j] += len(tr[2]) * PESO[tr[0]] + 1        # + 1: armar la escena
            if j == k:
                mios.append(tr)
        trozos = mios
    for tr in trozos:
        correr(*tr)
    print("listo", flush=True)
