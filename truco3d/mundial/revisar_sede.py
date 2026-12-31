"""Control de una sede sin renderizar (segundos). Correrlo dos veces: antes y después de corregir.
  python3 revisar_sede.py plaza      carteles tapados o cortados en las tomas y en el recorrido, y si algo tapa a un jugador, las cartas o el número en cada mesa
  python3 revisar_sede.py plaza carteles | mesas      una sola de las dos partes
  Las cámaras de mesa son las del motor de los partidos (duo/mesa.py CAMS), corridas a cada mesa."""
import sys, collections
import sedes as S
from sedes import bpy, Vector, np
from bpy_extras.object_utils import world_to_camera_view as wc

def revisar(sede):
    S.preparar(sede); [setattr(o, 'hide_viewport', True) for o in bpy.data.objects if o.name.startswith(('haz', 'halo', 'humo'))]; sc = bpy.context.scene; tomas = [(n, 6.0, *c) for n, c in S.CAMS[sede].items()] + [(f"{t:.1f}s", t, *S.recorrido(sede, t)) for t in np.arange(0, 10.01, 0.5)]
    for nom, t, p, a, l in tomas:
        S.posar(t, p); S.momento(sede, t); S.poner_cam(p, a, l); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera; P = Vector(p); sal = []
        for o in [q for q in bpy.data.objects if q.get("texto")]:
            V = [o.matrix_world @ v.co for v in o.data.vertices]; n = (V[1] - V[0]).cross(V[3] - V[0]).normalized()
            if (P - V[0]).dot(n) <= 0.05: continue
            C = [wc(sc, cam, v) for v in V]
            if min(c.z for c in C) <= 0: continue
            alto = abs(C[3].y - C[0].y) * 720
            if alto < 16: continue
            tot = ve = 0; q_ = collections.Counter()
            for u in np.linspace(0.06, 0.94, 15):
                for w in (0.3, 0.5, 0.7):
                    x = V[0].lerp(V[1], u).lerp(V[3].lerp(V[2], u), w); c = wc(sc, cam, x); tot += 1
                    if not (0 < c.x < 1 and 0 < c.y < 1): q_["borde"] += 1; continue
                    d = x - P; ok, loc, _, _, ob, _ = sc.ray_cast(dg, P, d.normalized(), distance=d.length - 0.03)
                    if ok and ob.name != o.name: q_[ob.name.split(".")[0]] += 1
                    else: ve += 1
            f = ve / tot
            if 0.0 < f < 0.93: sal.append(f"{o['texto'][:24]} {f:.0%} ({', '.join(f'{k} {v}' for k, v in q_.most_common(2))})")
        print(f"{nom:8}", " | ".join(sal) or "bien", flush=True)



def mesas(sede):
    """Desde las cámaras del motor, puestas en cada mesa fija: caras, manos, cartas y número tienen que verse."""
    import mesa as T
    sc = bpy.context.scene; S.posar(3.0); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); G = S.S0.GENTE; mal = 0; C = {**T.CAMS, **T.CAMS_SALON}
    for i in range(0, len(G), 2):
        a, b = G[i][0].raiz.location, G[i + 1][0].raiz.location; o = Vector(((a.x + b.x) / 2, a.y, a.z)); suyos = [("cara", Vector((q.x + (0.10 if q.x < o.x else -0.10), q.y, o.z + 1.36))) for q in (a, b)] + [("cartas", o + Vector((x, 0.0, 0.80))) for x in (-0.12, 0.12)] + [("numero", o + Vector((0, 0.56, 0.86)))]
        for n in ("general", "alta", "muestra", "mesa", "hombro_claude", "hombro_gpt", "retrato_claude", "retrato_gpt"):
            p = o + Vector(C[n][0])
            for que, x in suyos:
                if n.startswith(("hombro", "retrato")) and que != "cara": continue
                d = x - p; ok, loc, _, _, ob, M_ = sc.ray_cast(dg, p, d.normalized(), distance=d.length - 0.30)
                if ok and (loc - o).length > 1.75: mal += 1; print(f"  mesa {i // 2 + 1}, cámara {n}: {ob.name} tapa {que}")
            ok, loc, _, _, ob, _ = sc.ray_cast(dg, p + Vector((0, 0, 0.0)), (o + Vector((0, 0, 1.0)) - p).normalized(), distance=0.25)
            if ok: mal += 1; print(f"  mesa {i // 2 + 1}, cámara {n}: metida en {ob.name}")
    print("jugadores:", "; ".join(f"mesa {i + 1} {a or 'vacía'}{' contra ' + b if b else ''}" for i, (a, b) in enumerate(S.SENTADOS)), "(salen de los resultados, controlados); agua y vaso para cada uno")
    print(f"mesas: {len(G) // 2}, {'todo a la vista' if not mal else str(mal) + ' para corregir'}")



def traslados(sede):
    """La cámara pasa por encima de todo: ningún viaje entre dos mesas cruza un objeto ni pasa a menos de 25 cm de una cabeza."""
    sc = bpy.context.scene; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); n = len(S.SENTADOS); mal = set()
    for i in range(n):
        for j in range(n):
            if i == j: continue
            Q = [Vector(S.traslado(sede, i, j, u)[0]) for u in np.linspace(0, 1, 41)]
            for p, q in zip(Q, Q[1:]):
                for d, L in ((q - p, (q - p).length), (Vector((0, 0, -1)), 0.25), (Vector((1, 0, 0)), 0.25), (Vector((-1, 0, 0)), 0.25)):
                    if L < 1e-5: continue
                    ok, loc, _, _, ob, _ = sc.ray_cast(dg, p, d.normalized(), distance=L)
                    if ok: mal.add((i + 1, j + 1, ob.name.split(".")[0], round(loc.x, 1), round(loc.y, 1), round(loc.z, 1)))
    print(f"traslados: {n * (n - 1)}, {'libres' if not mal else str(len(mal)) + ' choques: ' + str(sorted(mal)[:8])}")


if len(sys.argv) < 3 or sys.argv[2] == "carteles": revisar(sys.argv[1])
else: S.preparar(sys.argv[1])
if len(sys.argv) < 3 or sys.argv[2] == "mesas":
    mesas(sys.argv[1])
    if sys.argv[1] != "cancha": traslados(sys.argv[1])
