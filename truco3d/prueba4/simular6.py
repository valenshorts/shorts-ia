# Simula partidos de a 6: python3 simular6.py DESDE HASTA -> /tmp/a6sim/p_<seed>.json (seed de partido6.partido)
import sys, json, os
sys.path.insert(0, "/home/claude/shorts-ia/truco3d/prueba4")
import partido6 as P6
from collections import Counter
s0, s1 = int(sys.argv[1]), int(sys.argv[2])
os.makedirs("/tmp/a6sim", exist_ok=True)
for s in range(s0, s1):
    try:
        P = P6.partido(30, s)
    except Exception as e:
        print(s, "ERR", e, flush=True); continue
    ms = P["manos"]
    ev = [e for m in ms for e in m["eventos"]]
    c = Counter(e["tipo"] for e in ev)
    mentiras = sum(1 for e in ev if e["tipo"] == "sena" and e.get("mentira"))
    vistas = sum(1 for e in ev if e["tipo"] == "sena" and e["vio"] and not e.get("mentira"))
    f = P["final"]
    json.dump(P, open(f"/tmp/a6sim/p_{s}.json", "w"))
    print(s, len(ms), f["A"], f["B"], "mazo", c["al_mazo"], "preg", c["pregunta_mazo"], "mentiras", mentiras, "vistas", vistas,
          "farol_sin_nada", sum(1 for e in ev if e.get("marca") == "sin_nada"), "envidos", c["tanto"], "truco", sum(1 for e in ev if e["tipo"]=="canto" and "TRUCO" in e["canto"]), flush=True)
