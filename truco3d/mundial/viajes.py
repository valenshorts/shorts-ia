"""La cámara que va de mesa en mesa (Valentín, 31/12: "una cámara que vaya mesa por mesa, pero que las mesas no cambien de lugar... como en un torneo de ajedrez").
viajes(G) dice de qué mesa a cuál va antes de cada mano. El viaje ocupa los primeros 1,6 s de la mano, mientras el relator la presenta: no alarga el video.
  EPISODIO=guion_epN python3 viajes.py lista
  EPISODIO=guion_epN FPSV=60 python3 viajes.py render <carpeta de planos> i/n     la entrada (paseo de la sede) y los viajes, un jpg por cuadro
Las rutas entre mesas (sedes.traslado) están medidas para no chocar con nada."""
import importlib, json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.append(AQUI)
DUR = 1.6; ENTRADA = 10.0


def mesas(G):
    """{partido: número de mesa, desde 0}, en el orden del fixture: el mismo de sedes.py."""
    return {p["id"]: i for i, p in enumerate(sorted((p for p in json.load(open(f"{AQUI}/mundial.json"))["partidos"] if p["fecha"] == G.FECHA), key=lambda p: p["id"]))}


def viajes(G):
    """{mano: (mesa de la que viene, mesa a la que va)}. Sin viaje: la primera mano que se ve, y las que siguen en la misma mesa."""
    N = mesas(G); ant, out = None, {}
    for t, x, e in G.ORDEN:
        if t != "mano": continue
        m = N[G.CLIPS[x]["p"]]
        if ant is not None and ant != m: out[x] = (ant, m)
        ant = m
    return out


def lados(G):
    """{mano: (lado del mazo en la mesa de la que viene, en la que llega)}: i si repartía el de la izquierda, d si el de la derecha."""
    def l(x): C = G.CLIPS[x]; M = json.load(open(f"{AQUI}/partidos/{C['p']}.json"))["manos"]; return "i" if next(m for m in M if m["n"] == C["mano"])["reparte"] == "claude" else "d"
    L = [x for t, x, _ in G.ORDEN if t == "mano"]; return {x: l(L[L.index(x) - 1]) + l(x) for x in viajes(G)}


def nombre(G, x): a, b = viajes(G)[x]; return f"viaje_{a + 1}_{b + 1}_{lados(G)[x]}"


def cuadros(G, fps): return [("entrada", f) for t, x, _ in G.ORDEN if t == "plano" for f in range(int(ENTRADA * fps))] + [(k, f) for k in sorted({nombre(G, x) for x in viajes(G)}) for f in range(int(DUR * fps) + 1)]


def render(sal, i, n):
    import sedes as S, bpy; sede, FPS = G.SEDE, S.FPSV; S.preparar(sede); os.makedirs(sal, exist_ok=True); L = cuadros(G, FPS); L = L[i * len(L) // n:(i + 1) * len(L) // n]
    for k, f in L:
        r = os.path.abspath(f"{sal}/{k}_{f:04d}.jpg"); t = f / FPS
        if os.path.exists(r): continue
        if k == "entrada": p, a, l = S.recorrido(sede, t); S.posar(t, p); S.momento(sede, t); S.poner_cam(p, a, l)
        else: x, y = (int(z) - 1 for z in k.split("_")[1:3]); q = {x: -1 if k[-2] == "i" else 1, y: -1 if k[-1] == "i" else 1}; S.momento(sede, 6.0); p, a, l = S.traslado(sede, x, y, f / int(DUR * FPS)); S.posar(6 + t, p, q); S.poner_cam(p, a, l)
        if sede == "cancha": __import__("hinchada").despejar(bpy.context.scene.camera)
        bpy.context.scene.render.filepath = r; bpy.ops.render.render(write_still=True)
    print(len(L), "cuadros")


if __name__ == "__main__":
    G = importlib.import_module(os.environ["EPISODIO"])
    if sys.argv[1] == "lista": print({c: (a + 1, b + 1) for c, (a, b) in viajes(G).items()}, len(cuadros(G, 60)), "cuadros a 60")
    else: render(sys.argv[2], *map(int, sys.argv[3].split("/")))
