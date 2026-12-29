"""Simula muchos partidos de a 6 y se queda con los que no tienen ninguna jugada marcada por revisar6.py.
   python3 simular6.py CUANTOS [CARPETA] [PROCESOS]   -> CARPETA/p_<marcas>_<n>.json (solo con 0 a 2 marcas) + resumen"""
import json, os, sys, time
from collections import Counter
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partido6 as P6, revisar6 as R

def uno(a):
    k, carpeta = a
    s = int.from_bytes(os.urandom(6), "big")
    try:
        P = P6.partido(30, s)
    except Exception as e:
        return ("ERR", repr(e))
    fl = R.revisar(P)
    c = Counter()
    for m in P["manos"]:
        ult = None
        for e in m["eventos"]:
            if e["tipo"] == "canto" and "ENVIDO" not in e["canto"]:
                if not e.get("farol") and not e.get("marca"):
                    c["canta " + e["canto"]] += 1
                    c["gana " + e["canto"]] += m["ganador"] == P6.EQ[e["quien"]]
                else:
                    c["farol/apretar"] += 1
        for j, e in enumerate(m["eventos"]):
            if e["tipo"] in ("quiero", "no_quiero"):
                u = next(x["canto"] for x in reversed(m["eventos"][:j]) if x["tipo"] == "canto")
                c[e["tipo"] + (" envido" if "ENVIDO" in u else " " + u.split()[-1].lower())] += 1
        c["mazo"] += any(e["tipo"] == "al_mazo" for e in m["eventos"])
        c["pesca"] += any(e.get("pesca") for e in m["eventos"])
        c["vistas"] += sum(1 for e in m["eventos"] if e["tipo"] == "sena" and e["vio"] and not e.get("mentira"))
        c["mentiras"] += sum(1 for e in m["eventos"] if e["tipo"] == "sena" and e.get("mentira"))
    for m in P["manos"]:
        E = m["eventos"]
        c["tampoco"] += sum(e.get("viveza") == "tampoco" for e in E); c["asusta al ancho de basto"] += sum(e.get("marca") == "asusta" for e in E)
        c["sube sin nada"] += sum(e.get("marca") == "sin_nada" for e in E); c["lo canto entonces"] += sum(e["tipo"] == "pregunta_canto" for e in E)
        if m["duelo"]: c["pica: falta"] += any(e["tipo"] == "canto" and e["canto"] == "FALTA ENVIDO" for e in E); c["pica: pesca"] += any(e.get("pesca") for e in E); c["pica"] += 1
    c["manos"] = len(P["manos"])
    if len(fl) <= 2:
        os.makedirs(carpeta, exist_ok=True)
        viv = sum(c[x] for x in ("tampoco", "asusta al ancho de basto", "sube sin nada", "pesca", "lo canto entonces"))      # 25/12: con vivezas, para elegir
        json.dump(P, open(f"{carpeta}/p_{len(fl)}_v{viv:02d}_{k}.json", "w"))
    return (len(fl), dict(c), [x[1].split(":")[0].split(" con ")[0] for x in fl])

if __name__ == "__main__":
    n = int(sys.argv[1]); carpeta = sys.argv[2] if len(sys.argv) > 2 else "/tmp/a6sim"
    base = int(time.time()) % 10 ** 6 * 10000
    with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 4) as p:
        r = p.map(uno, [(base + i, carpeta) for i in range(n)], chunksize=2)
    err = [x for x in r if x[0] == "ERR"]
    r = [x for x in r if x[0] != "ERR"]
    print(len(r), "partidos,", len(err), "errores", err[:3])
    print("marcas por partido:", sorted(Counter(x[0] for x in r).items()), "promedio", sum(x[0] for x in r) / len(r))
    t, f = Counter(), Counter()
    for x in r:
        t.update(x[1]); f.update(x[2])
    print({k: round(v / len(r), 2) for k, v in t.items()})
    for c in ("TRUCO", "QUIERO RETRUCO", "QUIERO VALE CUATRO"):
        if t["canta " + c]: print(c, "gana la mano el", round(100 * t["gana " + c] / t["canta " + c]), "%")
    print({k: round(v / len(r), 2) for k, v in f.most_common()})
