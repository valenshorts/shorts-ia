"""Muestra un partido en pocas líneas por mano, para elegir cuáles van al video.  python3 ver.py f1_A1 [mano mano ...]"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
AQUI = os.path.dirname(os.path.abspath(__file__))
def carga(i):
    P = json.load(open(f"{AQUI}/partidos/{i}.json")); s = json.dumps(P); return P
def linea(m, N):
    o, tr = [], []
    n = lambda q: N.get(q, q)
    for e in m["eventos"]:
        t, q = e["tipo"], n(e["quien"])
        if t == "tirar": o.append(f"{q}·{e['carta']}")
        elif t == "canto": o.append(f"{q}:{e['canto']}{'(farol)' if e.get('farol') else ''}{'['+e['marca']+']' if e.get('marca') else ''}!")
        elif t in ("quiero", "no_quiero"): o.append(f"{q}:{'TAMPOCO QUIERO' if e.get('viveza') else t}")
        elif t == "baza": o.append(f"|{'parda' if not e['gana'] else n(e['jugador'])}|")
        elif t == "puntos": o.append(f"[+{e['suma']} {n(e['quien'])} {e.get('por')}]")
        elif t in ("tanto", "son_buenas", "muestra", "calla_tanto"): o.append(f"{q}:{t}={e['tanto']}")
        elif t in ("al_mazo", "envido_primero", "truco_anulado", "respuesta_doble"): o.append(f"{q}:{t}" + (f"(env {e['envido']}, tru {e['truco']})" if t == "respuesta_doble" else ""))
    return " ".join(o)
if __name__ == "__main__":
    P = carga(sys.argv[1]); N = {"claude": P["uno"][:4].upper(), "deepseek": P["dos"][:4].lower(), "A": P["uno"][:4].upper(), "B": P["dos"][:4].lower()}; sel = set(map(int, sys.argv[2:]))
    for m in P["manos"]:
        if sel and m["n"] not in sel: continue
        c = m["cartas"]; e = m["envido"]; print(f"{m['n']:2d} {N['A']} {' '.join(c['claude'])} ({e['claude']}) {N['B']} {' '.join(c['deepseek'])} ({e['deepseek']}) mano {N[m['mano']]}: {linea(m, N)} => {m['marcador']['A']}-{m['marcador']['B']}")
