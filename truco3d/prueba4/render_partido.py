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
GIRO_N = 36          # cuadros del giro del reparto (el montaje los lleva a 60 fps)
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
    return [round(r * math.cos(t) - lat * math.sin(t), 3), round(r * math.sin(t) + lat * math.cos(t), 3)], th - 90 + 8


def tiradas(m):
    t = []
    for e in m["eventos"]:
        if e["tipo"] == "tirar":
            t.append(e["carta"])
        if e["tipo"] == "puntos" and max(e["marcador"].values()) >= P["a"]:
            break
    return t


def cam_alta(n):
    return "ALTA" if n % 2 else "ALTA2"


def giro_cam(n, f):
    """Cámara del reparto: gira despacio alrededor de la mesa, en la diagonal entre dos sillas."""
    a0, a1 = (-152, -116) if n % 2 else (-64, -28)
    u = f / (GIRO_N - 1)
    u = u * u * (3 - 2 * u)
    t = math.radians(a0 + (a1 - a0) * u)
    r, z = 3.05 - 0.25 * u, 2.25 - 0.15 * u
    return [[round(r * math.cos(t), 4), round(r * math.sin(t), 4), round(z, 4)], [0, 0, 0.72], 24]


def alta(n, s):
    return f"{OUT}/a_m{n}_{s}.png"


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
                  reparto_t=round(min(max((f - 3) / (GIRO_N - 8), 0), 1), 4),
                  orden_reparto=[ORD[(ORD.index(m["mano"]) + j) % 4] for j in range(4)]) for f in range(GIRO_N)]
        T = [dict(out=alta(n, s), cam=cam_alta(n), jugadas=t[:s], repartido=True, mazo=mz, mazo_yaw=yw)
             for s in range(len(t) + 1)]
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
    for f in os.listdir("/tmp/r5") if os.path.isdir("/tmp/r5") and not os.environ.get("MESA") else []:
        if f.startswith("cu_") and not os.path.exists(f"{OUT}/{f}"):
            os.symlink(f"/tmp/r5/{f}", f"{OUT}/{f}")
    TR = trabajos()
    for nombre, k, a in (("alta", 1, ["1920", "1080", "16"]), ("giro", 0, ["1280", "720", "6"])):   # primero las tomas altas
      for n in sorted(TR):
        m = P["manos"][max(n, 1) - 1]
        g = f"{OUT}/guion_m{n}.json"
        json.dump(dict(manos=m["cartas"], set="patio", estilo_video="santi", marcas=False, bebida="mate",
                       mesa=int(os.environ.get("MESA", 0))), open(g, "w"))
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
