"""Ordena los partidos sin marcas por lo entretenidos que son: python3 elegir6.py CARPETA [cuántos]"""
import glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import partido6 as P6

def datos(P):
    d = dict(manos=len(P["manos"]), final=(P["final"]["A"], P["final"]["B"]))
    c = lambda f: sum(1 for m in P["manos"] for e in m["eventos"] if f(e, m))
    d["vistas"] = c(lambda e, m: e["tipo"] == "sena" and bool(e["vio"]) and not e.get("mentira"))
    d["mentiras"] = c(lambda e, m: e["tipo"] == "sena" and e.get("mentira"))
    d["quiero"] = 0; d["falta6"] = 0; d["retruco"] = 0; d["vale4"] = 0; d["env_q"] = 0
    for m in P["manos"]:
        u = None
        for e in m["eventos"]:
            if e["tipo"] == "canto": u = e["canto"]
            if e["tipo"] == "quiero":
                if "ENVIDO" in u: d["env_q"] += 1
                else: d["quiero"] += 1
                if u == "FALTA ENVIDO" and m["duelo"]: d["falta6"] += 1
                if "RETRUCO" in u: d["retruco"] += 1
                if "CUATRO" in u: d["vale4"] += 1
    d["pesca"] = c(lambda e, m: bool(e.get("pesca")))
    # la pesca que salió: el compañero dijo "nada", el rival cantó el envido y lo perdió
    d["pesca_ok"] = sum(1 for m in P["manos"] if any(e.get("pesca") for e in m["eventos"]) and any(
        e["tipo"] == "gana_tanto" and P6.EQ[e["quien"]] == P6.EQ[next(x["quien"] for x in m["eventos"] if x.get("pesca"))]
        for e in m["eventos"]))
    d["apretar"] = c(lambda e, m: e.get("marca") == "apretar")
    d["sin_nada"] = c(lambda e, m: e.get("marca") == "sin_nada")
    d["roba"] = c(lambda e, m: e.get("marca") == "roba")
    d["farol"] = c(lambda e, m: e["tipo"] == "canto" and e.get("farol") and "ENVIDO" not in e["canto"])
    d["mazo"] = c(lambda e, m: e["tipo"] == "al_mazo")
    d["doble"] = c(lambda e, m: e["tipo"] == "respuesta_doble")
    d["tercera"] = sum(1 for m in P["manos"] if any(e["tipo"] == "baza" and e["n"] == 3 for e in m["eventos"]))
    mk = [m["marcador"] for m in P["manos"]]
    g = P["ganador"]; o = "B" if g == "A" else "A"
    d["remonta"] = max(k[o] - k[g] for k in mk)
    lid = [("A" if k["A"] > k["B"] else "B") for k in mk if k["A"] != k["B"]]
    d["cambios"] = sum(a != b for a, b in zip(lid, lid[1:]))
    d["dif"] = abs(P["final"]["A"] - P["final"]["B"])
    d["uni"] = sum(1 for m in P["manos"] if len([e for e in m["eventos"] if e["tipo"] == "tirar"]) <= 2)
    ult = P["manos"][-1]
    d["ultima"] = ult["tipo"] + ("" if ult["motivo"] != "ganó el partido con el envido" else " envido") + f" {len([e for e in ult['eventos'] if e['tipo'] == 'tirar'])}t"
    return d

def nota(d):
    n = 0
    n += {13: 1, 14: 3, 15: 4, 16: 4, 17: 3, 18: 1}.get(d["manos"], -6)
    n += 4 if d["dif"] <= 2 else 2 if d["dif"] <= 5 else -4
    n += min(4, d["quiero"]) * 1.2 + min(2, d["retruco"]) * 1.5 + min(2, d["vale4"]) * 1.5 + min(4, d["env_q"])
    n += min(1, d["falta6"]) * 4 + min(1, d["pesca"]) * 2 + min(1, d["pesca_ok"]) * 5 + min(1, d["apretar"]) * 3 + min(2, d["vistas"]) + min(1, d["mentiras"]) * 2
    n -= max(0, d["vistas"] + d["mentiras"] - 5)
    n += min(1, d["roba"]) + min(1, d["farol"]) + min(3, d["mazo"]) * 0.7 + min(1, d["doble"]) + min(8, d["remonta"]) * 0.4 + min(3, d["cambios"]) * 0.7
    n += min(6, d["tercera"]) * 0.6 - max(0, d["uni"] - 4) * 0.7 - max(0, d["farol"] + d["sin_nada"] - 2) * 2
    if "redonda" in d["ultima"] and "envido" not in d["ultima"] and int(d["ultima"].split()[-1][:-1]) >= 12: n += 4
    return n

if __name__ == "__main__":
    r = []
    for f in glob.glob(sys.argv[1] + "/p_0_*.json"):
        P = json.load(open(f)); d = datos(P); r.append((round(nota(d), 1), f, d))
    r.sort(key=lambda x: -x[0])
    print(len(r), "partidos sin marcas")
    for x in r[:int(sys.argv[2]) if len(sys.argv) > 2 else 10]: print(x[0], os.path.basename(x[1]), {k: v for k, v in x[2].items() if v})
