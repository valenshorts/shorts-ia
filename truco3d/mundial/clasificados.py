"""Quién puede estar sentado en cada fase (31/12, Valentín: "Claude no pasó a cuartos de final y vos pusiste a Claude").
Sale de los partidos guardados, con la tabla del árbitro (no con la del programa que juega), y frena todo si aparece otro.

  python3 clasificados.py                 los cruces de cada fase que ya se sabe
  python3 clasificados.py archivo         escribe mesas.json: la lista de jugadores por mesa
  from clasificados import sentados, exigir_sentados
      sentados(4)                         [(mesa, izquierda, derecha), ...]     fase 4 cuartos, 5 semis, 6 final, 1 a 3 grupos
      exigir_sentados(4, [("perplexity", "latam"), ...])     corta si alguien no clasificó, si falta alguien o si el cruce es otro
Cruces: cuartos 1A-2B, 1B-2A, 1C-2D, 1D-2C. Semis: el primer cruce contra el tercero y el segundo contra el cuarto. Final: los dos que ganan."""
import json, os, sys
AQUI = os.path.dirname(os.path.abspath(__file__)); FASE = {1: "fecha 1", 2: "fecha 2", 3: "fecha 3", 4: "cuartos", 5: "semifinales", 6: "final"}


def _datos():
    M = json.load(open(f"{AQUI}/mundial.json")); R = {}
    for x in M["partidos"]:
        f = f"{AQUI}/partidos/{x['id']}.json"
        if os.path.exists(f): m = json.load(open(f))["manos"][-1]["marcador"]; R[x["id"]] = (m["A"], m["B"])
    return M, R


def cruces(fase, M=None, R=None):
    """Los pares de una fase, de izquierda a derecha, o None si todavía no se sabe. No mira lo que dice mundial.json de esa fase."""
    from arbitro import tabla
    if M is None: M, R = _datos()
    if fase < 4: return [(x["uno"], x["dos"]) for x in sorted((x for x in M["partidos"] if x["fecha"] == fase), key=lambda x: x["id"])]
    if fase == 4:
        G = [x for x in M["partidos"] if x["fecha"] < 4]
        if any(x["id"] not in R for x in G): return None
        T = {g: [k for k, _, _ in L] for g, L in tabla(M, R, 3).items()}; return [(T[a][0], T[b][1]) for a, b in ("AB", "BA", "CD", "DC")]
    antes = cruces(fase - 1, M, R)
    if not antes: return None
    G = []
    for u, v in antes:
        x = next((x for x in M["partidos"] if x["fecha"] == fase - 1 and {x["uno"], x["dos"]} == {u, v} and x["id"] in R), None)
        if not x: return None
        a, b = R[x["id"]]; G.append(x["uno"] if a > b else x["dos"])
    return [(G[0], G[2]), (G[1], G[3])] if fase == 5 else [(G[0], G[1])]


def fallas(fase, pares, M=None, R=None):
    """Todo lo que está mal en una lista de pares sentados (o de partidos) de esa fase."""
    B = cruces(fase, M, R); out = []
    if B is None: return [f"todavía no se sabe quién juega {FASE[fase]}: falta jugar la fase anterior"]
    si = {k for p in B for k in p}; hay = [k for p in pares for k in p]
    out += [f"{k} no está clasificado para {FASE[fase]}" for k in hay if k not in si]; out += [f"{k} está sentado dos veces" for k in set(hay) if hay.count(k) > 1]; out += [f"falta {k}, que juega {FASE[fase]}" for k in sorted(si - set(hay))]
    out += [f"{u} contra {v} no es un cruce de {FASE[fase]}" for u, v in pares if u in si and v in si and {u, v} not in [set(p) for p in B]]
    return out


def exigir_sentados(fase, pares):
    f = fallas(fase, pares)
    if f: raise SystemExit(f"CLASIFICADOS: no se arma {FASE[fase]}: " + "; ".join(f))


def sentados(fase): return [(i + 1, u, v) for i, (u, v) in enumerate(cruces(fase) or [])]


if __name__ == "__main__":
    os.environ.setdefault("EPISODIO", "guion_ep3"); from equipos import IAS; D = {}
    for f in range(1, 7):
        L = sentados(f); print(FASE[f] + ":", "; ".join(f"mesa {n} {IAS[u]['dice']} contra {IAS[v]['dice']}" for n, u, v in L) or "todavía no se sabe")
        if L: D[FASE[f]] = [dict(mesa=n, izquierda=u, derecha=v) for n, u, v in L]
    if sys.argv[1:] == ["archivo"]: json.dump(D, open(f"{AQUI}/mesas.json", "w"), ensure_ascii=False, indent=1)
