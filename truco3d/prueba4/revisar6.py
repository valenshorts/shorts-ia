"""Revisor con todo a la vista (como lo ve el espectador): busca jugadas que se ven mal en el video."""
import sys, json
sys.path.insert(0, "/home/claude/shorts-ia/truco3d/prueba4")
import partido6 as P6
rank, EQ = P6.rank, P6.EQ
R2 = rank("2o")   # dos

def revisar(P):
    fl = []
    for m in P["manos"]:
        ev = m["eventos"]; n = m["n"]
        cartas = {p: list(c) for p, c in m["cartas"].items()} if "cartas" in m else None
        quedan = {p: list(c) for p, c in (m.get("cartas") or {}).items()}
        ganador = next((e["quien"] for e in ev if e["tipo"] == "puntos" and e.get("por") != "envido"), None)
        trick, bazas = [], []
        for i, e in enumerate(ev):
            t = e["tipo"]
            if t == "tirar":
                q, c = e["quien"], e["carta"]
                if quedan.get(q) is not None and c in quedan[q]:
                    otras = [x for x in quedan[q] if x != c]
                    # el resto de la baza (con todo a la vista)
                    resto = []
                    for e2 in ev[i + 1:]:
                        if e2["tipo"] == "tirar" and e2["baza"] == e["baza"]:
                            resto.append((e2["quien"], e2["carta"]))
                        if e2["tipo"] in ("baza", "al_mazo", "puntos"):
                            break
                    todo = trick + resto
                    gb = next((e2.get("gana") for e2 in ev[i + 1:] if e2["tipo"] == "baza" and e2["n"] == e["baza"]), None)
                    if gb == EQ[q]:
                        quedan[q].remove(c); trick.append((q, c)); continue
                    top_otro = max([rank(cc) for p, cc in todo if EQ[p] != EQ[q]] or [0])
                    if rank(c) <= top_otro and ganador and ganador != EQ[q]:
                        mejor = [x for x in otras if rank(x) > top_otro]
                        if mejor and not any(EQ[p] == EQ[q] and rank(cc) > top_otro for p, cc in resto):
                            fl.append((n, "carta: tiró %s y tenía %s, que ganaba la baza" % (c, mejor[0]), q))
                    quedan[q].remove(c)
                trick.append((e["quien"], e["carta"]))
            elif t == "baza":
                trick = []
            elif t == "canto" and "TRUCO" in e["canto"] and not e.get("farol") and e.get("marca") not in ("apretar", "sin_nada"):
                q = e["quien"]
                mias = quedan.get(q, [])
                senadas = [e2["carta"] for e2 in ev[:i] if e2["tipo"] == "sena" and e2.get("carta") and not e2.get("mentira")
                           and q in e2.get("a", []) and e2["carta"] in quedan.get(e2["quien"], [])]
                fuertes = [x for x in mias + senadas if rank(x) >= R2]
                if not fuertes and not any(b for b in bazas):
                    fl.append((n, "truco sin cartas: " + " ".join(mias), q))
    return fl

if __name__ == "__main__":
    for f in sys.argv[1:]:
        P = json.load(open(f))
        r = revisar(P)
        print(f, len(r), r[:6])
