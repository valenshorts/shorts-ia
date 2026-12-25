"""25/12: valida los shorts del partido de a 6 y escribe lo que hay que renderizar en vertical:
partidos/<x>_tomas_v.json (caras) y partidos/<x>_necesito_v.json (nombres de las imágenes)."""
import json, os, sys
os.environ["VERT"] = "1"
sys.argv = [sys.argv[0], os.environ["VOCES"], "/tmp/sal/x.mp4"]; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montaje6 as M, cortos_a6e as C, render6 as R
L = C.exactos(M)
segs = []
for i, a, b, co in L:
    M.validar_vertical(a, b, co)
    ss = [s for s in M.SEGS if s["t0"] >= a - 1e-6 and s["t1"] <= b + 1e-6 and not any(c0 - 1e-6 <= s["t0"] and s["t1"] <= c1 + 1e-6 for c0, c1 in co)]
    d = sum(s["d"] for s in ss); assert abs(d - (b - a - sum(y - x for x, y in co))) < 0.02, i
    assert not any(s["tipo"] == "reparto" and M.con_giro(s["mano_n"]) for s in ss), i
    assert not {s["mano_n"] for s in ss} & {14, 15, 18}, i
    print(i, f"{d:.1f} s", co); segs += ss
caras = sorted({x[k] for x in segs for k in ("toma", "toma2") if k in x})
T = dict(caras=[list(x) for x in caras], povs=[], lentas=sorted([list(x) for x in M.LENTAS if any(s.get("plano") == "lenta" and s["mano_n"] == x[0] for s in segs)]),
         festejos=[list(x) for x in sorted({(M.hora(x["mano_n"]), x["eq"]) for x in segs if x.get("plano") == "fest"})])
json.dump(T, open(R.F_TOMAS, "w")); print({k: len(v) for k, v in T.items()})
R.TOMAS.clear(); R.TOMAS.update(T)
manos = {s["mano_n"] for s in segs}
nec = []
for nombre, n, tr in R.grupos():
    for t in tr:
        if nombre == "giro" or (nombre in ("alta", "tiro") and n not in manos) or (nombre == "pov"): continue
        nec.append(os.path.basename(t["out"]))
json.dump(sorted(nec), open(R.F_TOMAS.replace("_tomas_v", "_necesito_v"), "w")); print(len(nec), "trabajos")
