"""Renders del partido de a 4 (17/12): una cenital por estado de la mesa y primeros planos reusables.

  python3 render_partido.py [ancho alto muestras]     # saltea lo que ya existe en /tmp/r5
Las cartas que vuelan (reparto y tiradas) se dibujan en 2D en el montaje, encima de estas cenitales.
"""
import json, math, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(AQUI, "..", "partidos", "p4_partido.json")))
OUT = os.environ.get("R5", "/tmp/r5")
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
    from guion_partido import CORTE
    return [e["carta"] for e in m["eventos"][:CORTE[m["n"]] + 1] if e["tipo"] == "tirar"]


def cen(n, s):
    return f"{OUT}/c_m{n}_{s}.png"


def cu(k, pose, b=0):
    return f"{OUT}/cu_{k}_{pose}{b}.png"


def trabajos():
    por_mano = {}
    for m in P["manos"]:
        mz, yw = mazo(m["reparte"])
        t = tiradas(m)
        T = [dict(out=cen(m["n"], "pre"), cam="CENITAL", jugadas=[], repartido=False, mazo=mz, mazo_yaw=yw)]
        T += [dict(out=cen(m["n"], s), cam="CENITAL", jugadas=t[:s], repartido=True, mazo=mz, mazo_yaw=yw)
              for s in range(len(t) + 1)]
        por_mano[m["n"]] = T
    T = []
    for k in J:
        for pn, (pose, bocas) in POSES.items():
            for b in bocas:
                T.append(dict(out=cu(k, pn, b), cam="CU_" + k, jugadas=[], repartido=False, sin_mazo=True,
                              pose={k: pose}, boca={k: b}))
    por_mano[1] = T + por_mano[1]
    return por_mano


if __name__ == "__main__":
    a = sys.argv[1:] or ["1920", "1080", "16"]
    os.makedirs(OUT, exist_ok=True)
    for m in P["manos"]:
        n = m["n"]
        T = [t for t in trabajos()[n] if not os.path.exists(t["out"])]
        if not T:
            continue
        g = f"{OUT}/guion_m{n}.json"
        json.dump(dict(manos=m["cartas"], set="patio", estilo_video="santi", marcas=False, bebida="mate"), open(g, "w"))
        json.dump(T, open(f"{OUT}/trab_m{n}.json", "w"))
        print("mano", n, len(T), "renders", flush=True)
        subprocess.run([sys.executable, os.path.join(AQUI, "escena4.py"), f"{OUT}/trab_m{n}.json",
                        os.path.join(AQUI, "..", "cartas"), *a], env=dict(os.environ, GUION=g), check=True,
                       stdout=open(f"{OUT}/log_m{n}.txt", "w"), stderr=subprocess.STDOUT)
    print("listo", flush=True)
