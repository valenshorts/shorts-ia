"""Control de carteles: en cada toma fija y a lo largo del recorrido dice qué cartel queda tapado o cortado, cuánto y por qué cosa.
  python3 ver_carteles.py plaza        (sin renderizar, tarda segundos)"""
import sys, collections
import sedes as S
from sedes import bpy, Vector, np
from bpy_extras.object_utils import world_to_camera_view as wc

def revisar(sede):
    S.preparar(sede); sc = bpy.context.scene; tomas = [(n, 6.0, *c) for n, c in S.CAMS[sede].items()] + [(f"{t:.1f}s", t, *S.recorrido(sede, t)) for t in np.arange(0, 10.01, 0.5)]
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

revisar(sys.argv[1])
