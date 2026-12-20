"""Renders del partido de a 4 (17/12, tercera vuelta): toma alta en diagonal por estado de la mesa, giro de cámara
del reparto (cuadro por cuadro, con las cartas volando en 3D) y primeros planos reusables.

  python3 render_partido.py          # saltea lo que ya existe en $R6 (/tmp/r6)
Las cartas que se tiran vuelan en 2D en el montaje, encima de estas tomas.
"""
import json, math, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
PARTIDO = os.environ.get("PARTIDO", "p6_partido.json")
P = json.load(open(os.path.join(AQUI, "..", "partidos", PARTIDO)))
OUT = os.environ.get("R6", "/tmp/r6")
ORD = ["claude", "gpt", "gemini", "grok"]   # sentido de juego (antihorario en la mesa)
MESA = int(os.environ.get("MESA", 0))
# 18/12 (5): el giro va a 30 cuadros por segundo de verdad, a 1920x1080 y con las mismas muestras que las tomas altas.
# Antes eran 36 cuadros a 12 por segundo estirados a 60 con interpolación: eso deformaba los ladrillos y metía ruido.
GIRO_FPS = 30 if MESA >= 5 else 12
GIRO_N = 72 if MESA >= 5 else 36     # cuadros del giro del reparto
ESCALA = 0.55 if MESA >= 5 else 1.0  # tamaño de las cartas (Valentín: más chicas, proporciones reales)
J = {"claude": (180, .95, -0.3), "gpt": (-90, .66, -0.35), "gemini": (0, .95, -0.35), "grok": (90, .66, 0.35)}
POSES = {   # nombre: (pose, bocas)
    "n": ({}, (0, 1)),
    "piensa": ({"mirada": -1}, (0,)),
    "ceja": ({"ceja": 1}, (0, 1)),
    "sonrisa": ({"sonrisa": 1}, (0,)),
    "sorpresa": ({"sorpresa": 1}, (0,)),
    "sudor": ({"sudor": 1, "ceja": -1}, (0, 1)),
}


def mazo(k):
    th, edge, lat = J[k]
    t = math.radians(th)
    r = edge - 0.22
    if MESA >= 5:   # a la derecha de quien reparte, lejos de las cartas repartidas y del vaso (que va a la izquierda)
        r, lat = edge - 0.30, 0.36
    return [round(r * math.cos(t) - lat * math.sin(t), 3), round(r * math.sin(t) + lat * math.cos(t), 3)], th - 90 + 8


def tiradas(m):
    t = []
    for e in m["eventos"]:
        if e["tipo"] == "tirar":
            t.append(e["carta"])
        if e["tipo"] == "puntos" and max(e["marcador"].values()) >= P["a"]:
            break
    return t


# 19/12: VERT=1 renderiza en vertical (1080x1920) para los Shorts; MANOS=7,8 solo esas manos (y los primeros planos)
VERT = bool(os.environ.get("VERT"))
MANOS_SOLO = {int(x) for x in os.environ.get("MANOS", "").split(",") if x}
RES = ["1080", "1920", "16"] if VERT else ["1920", "1080", "16"]


def cam_alta(n):
    if VERT:
        return "VERT" if n % 2 else "VERT2"
    return "ALTA" if n % 2 else "ALTA2"


def giro_cam(n, f):
    """Cámara del reparto: gira despacio alrededor de la mesa, en la diagonal entre dos sillas."""
    a0, a1 = (-152, -116) if n % 2 else (-64, -28)
    u = f / (GIRO_N - 1)
    u = u * u * (3 - 2 * u)
    t = math.radians(a0 + (a1 - a0) * u)
    r, z = 3.05 - 0.25 * u, 2.25 - 0.15 * u
    return [[round(r * math.cos(t), 4), round(r * math.sin(t), 4), round(z, 4)], [0, 0, 0.72], 24]


def reparto_t(f):
    """Avance del reparto (0 a 1) en el cuadro f del giro."""
    a, b = (3, GIRO_N - 8) if GIRO_N == 36 else (GIRO_N // 12, GIRO_N - GIRO_N // 6)
    return round(min(max((f - a) / b, 0), 1), 4)


def clave_giro(n):
    """El giro solo depende de quién reparte, quién es mano y la cámara: se renderiza una vez por clave."""
    m = P["manos"][n - 1]
    return (m["reparte"], m["mano"], n % 2)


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


def trabajos():
    por_mano = {}
    for m in P["manos"]:
        mz, yw = mazo(m["reparte"])
        t = tiradas(m)
        n = m["n"]
        G = [dict(out=giro(n, f), cam=giro_cam(n, f), jugadas=[], repartido=False, mazo=mz, mazo_yaw=yw,
                  reparto_t=reparto_t(f),
                  orden_reparto=[ORD[(ORD.index(m["mano"]) + j) % 4] for j in range(4)]) for f in range(GIRO_N)]
        T = [dict(out=alta(n, s), cam=cam_alta(n), jugadas=t[:s], repartido=True, mazo=mz, mazo_yaw=yw)
             for s in range(len(t) + 1)]
        if MESA >= 6:
            # 18/12 (6): cada carta tirada se mueve en 3D (con su sombra real) desde la mano hasta la mesa: se renderiza
            # solo el recorte que cambia, cuadro por cuadro, y el montaje lo pega sobre la toma alta.
            T += [dict(out=tiro(n, s), tipo="tiro", carta=t[s - 1], frames=10, cam=cam_alta(n), jugadas=t[:s - 1],
                       repartido=True, mazo=mz, mazo_yaw=yw) for s in range(1, len(t) + 1)]
            # "N en mesa": las dos cartas del tanto se separan sobre la mesa y quedan con un brillo que las recuadra
            k = 0
            for e in m["eventos"]:
                if e["tipo"] == "tirar":
                    k += 1
                if e["tipo"] == "muestra":
                    T.append(dict(out=muestra(n), tipo="muestra", muestra=dict(quien=e["quien"], cartas=e["cartas"]),
                                  mesa=mesa_still(n), frames=12, cam=cam_alta(n), jugadas=t[:k], repartido=True,
                                  mazo=mz, mazo_yaw=yw))
                    break
        por_mano[n] = (G, T)
    T = []
    for k in J:
        for pn, (pose, bocas) in POSES.items():
            for b in bocas:
                T.append(dict(out=cu(k, pn, b), cam="CU_" + k, jugadas=[], repartido=False, sin_mazo=True,
                              pose={k: pose}, boca={k: b}))
    por_mano[0] = ([], T)
    # 18/12 (4): tomas en primera persona del que escucha (el compañero le habla), de $R6/pov.json
    pj = os.path.join(OUT, "pov.json")
    if os.path.exists(pj):
        for n, s, oye, habla in json.load(open(pj)):
            m = P["manos"][n - 1]
            mz, yw = mazo(m["reparte"])
            for b in (0, 1):
                por_mano[n][1].append(dict(out=pov(n, s, oye, b), cam="POV_" + oye, jugadas=tiradas(m)[:s],
                                           repartido=True, mazo=mz, mazo_yaw=yw, boca={habla: b}))
    return por_mano


def pov(n, s, oye, b):
    return f"{OUT}/pov_m{n}_{s}_{oye}{b}.png"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    # los primeros planos no cambian con el partido: se reusan los de la vuelta anterior si están
    for f in [] if MESA >= 6 else os.listdir("/tmp/r5") if os.path.isdir("/tmp/r5") and not os.environ.get("MESA") else []:
        if f.startswith("cu_") and not os.path.exists(f"{OUT}/{f}"):
            os.symlink(f"/tmp/r5/{f}", f"{OUT}/{f}")
    TR = trabajos()
    giro_res = ["1920", "1080", "16"] if MESA >= 5 else ["1280", "720", "6"]
    hechos = {}
    for n in sorted(TR):
        if n and MESA >= 5:
            c = clave_giro(n)
            if c in hechos:      # mismo reparto: los cuadros se reusan
                for f in range(GIRO_N):
                    if not os.path.lexists(giro(n, f)):
                        os.symlink(giro(hechos[c], f), giro(n, f))
            else:
                hechos[c] = n
    pasos = (("alta", 1, RES),) if VERT else (("alta", 1, RES), ("giro", 0, giro_res))   # vertical: sin giro
    for nombre, k, a in pasos:   # primero las tomas altas
      for n in sorted(TR):
        if MANOS_SOLO and n and n not in MANOS_SOLO:
            continue
        m = P["manos"][max(n, 1) - 1]
        g = f"{OUT}/guion_m{n}.json"
        json.dump(dict(manos=m["cartas"], set="patio", estilo_video="santi", marcas=False,
                       bebida="mate", escala_cartas=ESCALA, mesa=MESA), open(g, "w"))   # el juego de mate del patio lo saca mesa_props
        for T in (TR[n][k],):
            T = [t for t in T if not os.path.exists(t["out"])]
            if not T:
                continue
            json.dump(T, open(f"{OUT}/trab_{nombre}_m{n}.json", "w"))
            print("mano", n, nombre, len(T), "renders", flush=True)
            subprocess.run([sys.executable, os.path.join(AQUI, "escena4.py"), f"{OUT}/trab_{nombre}_m{n}.json",
                            os.path.join(AQUI, "..", "cartas"), *a], env=dict(os.environ, GUION=g), check=True,
                           stdout=open(f"{OUT}/log_{nombre}_m{n}.txt", "w"), stderr=subprocess.STDOUT)
    print("listo", flush=True)
