"""Cuánto sale un episodio: letras nuevas del relato y de los personajes (lo del banco es gratis).  EPISODIO=guion_ep1 python3 costo.py [detalle]"""
import json, os, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip, importlib, banco
G = importlib.import_module(os.environ.get("EPISODIO", "guion_ep1")); B = banco.todo(); RR, N, gratis = {}, {}, 0
for cl in G.CLIPS:
    g = clip.lineas("m_" + cl); D, P, m, _ = clip._mano(cl); ev = clip.crudo("m_" + cl)["manos"][0]["eventos"]; RR |= {t: cl for t in g.RELATO.values()}
    for (_, i), (pi, tx) in g.X.items():
        if not tx: continue
        q = P["uno"] if ev[i]["quien"] == "claude" else P["dos"]; a = D.get("audio", {}).get(tx, tx)
        if a in B.get(q, {}): gratis += len(a)
        else: N.setdefault(q, {})[a] = cl
for t, x, e in G.ORDEN:
    if t != "mano": RR |= {r: t for r in e.get("relato", [])}
gratis += sum(len(t) for t in RR if t in B.get("relator", {})); RR = {t: c for t, c in RR.items() if t not in B.get("relator", {})}; R = sum(map(len, RR))
C = {q: sum(map(len, v)) for q, v in N.items()}; print("relato", R, "| personajes", sum(C.values()), C, "| del banco, gratis", gratis, "| total", R + sum(C.values()))
if len(sys.argv) > 1: [print("relator |", t, "|", c) for t, c in RR.items()]; [print(q, "|", t, "|", c) for q, v in N.items() for t, c in v.items()]
