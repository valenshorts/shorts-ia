"""Junta lo que falta grabar en tandas por voz, para pedirlo con el conector (el mismo precio y muchos menos pedidos).
  EPISODIO=guion_ep1 python3 tandas.py   ->  voces_nuevas.json {tanda: {voz, lineas:[...], texto}}"""
import importlib, json, os, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip, banco, arbitro; arbitro.exigir()          # con una falla no se piden voces
G = importlib.import_module(os.environ["EPISODIO"]); B = banco.todo(); GR = B.get("relator", {}); REL, PER = [], {}
for t, x, e in G.ORDEN:
    if t != "mano": REL += [r for r in e.get("relato", []) if r not in REL and r not in GR]; continue
    g = clip.lineas("m_" + x); D, P, m, _ = clip._mano(x); ev = clip.crudo("m_" + x)["manos"][0]["eventos"]
    for k in sorted(g.RELATO): REL += [g.RELATO[k]] if g.RELATO[k] not in REL and g.RELATO[k] not in GR else []
    for (_, i), (_, tx) in g.X.items():
        q = P["uno"] if ev[i]["quien"] == "claude" else P["dos"]; a = D.get("audio", {}).get(tx, tx)
        if tx and a not in B.get(q, {}) and a not in PER.get(q, []): PER.setdefault(q, []).append(a)
DICE = {"LuzIA": "Luzía", "Qwen": "Cuen"}          # cómo se escribe para que la voz lo diga bien
TAG = dict(relator="[excited] ", meta="[mischievously] ", luzia="[warmly] ", siri="[distracted] ", kimi="[excited] ", copilot="[confident] ", latam="[cheerful] ", perplexity="[curious] ")
SEP = os.environ.get("SEP", "\n[pause]\n"); T = {}          # las marcas también se cobran: la corta
for i in range(0, len(REL), 14): T[f"relato{i // 14}"] = dict(voz="relator", lineas=REL[i:i + 14])
for q, L in PER.items(): T[q] = dict(voz=q, lineas=L)
for k, v in T.items():
    v["texto"] = TAG.get(v["voz"], "") + SEP.join(v["lineas"])
    for a, b in DICE.items(): v["texto"] = v["texto"].replace(a, b)
    print(k, len(v["lineas"]), sum(map(len, v["lineas"])), len(v["texto"]))
json.dump(T, open(f"{AQUI}/voces_{os.environ['EPISODIO']}.json", "w"), ensure_ascii=False, indent=1)
