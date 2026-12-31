"""Que lo que dice el relator coincida SIEMPRE con la libreta, y que ninguna mano salteada pase sin aviso (Valentín, 31/12, por el 8:00 del episodio 1:
"parece como que le agregaste 2 puntos de la nada a Qwen"). Usa solo el guion y los partidos: correrlo ANTES de grabar.
  EPISODIO=guion_ep2 python3 controlar_puntajes.py        (sale con error si hay algo mal)
Reglas:
  1. "veintiocho iguales" / "treinta a veintiocho": tiene que ser el marcador de ese instante de la mano.
  2. Si el partido ya se vio en el video y se saltearon manos, la primera línea del relato lo avisa ("pasaron tres manos", "en la mano que no vimos…") y dice cómo van los dos."""
import importlib, json, os, re, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip; from controlar_numeros import UN, numeros
G = importlib.import_module(os.environ["EPISODIO"]); MAL = []; visto = {}
N = "|".join(sorted(map(re.escape, UN), key=len, reverse=True)); AVISO = re.compile(r"\b(pas(ó|aron)|salte|no vimos|no se vio|manos? (después|más tarde|de por medio)|en el medio|mientras tanto)\b", re.I)
nombre = {n: i for i, n in enumerate(UN)}
def marcadores(tx):
    t = tx.lower(); out = [(nombre[a],) * 2 for a in re.findall(rf"\b({N}) iguales\b", t)]
    return out + [(nombre[a], nombre[b]) for a, b in re.findall(rf"\b({N}) a ({N})\b", t)]
for tipo, cl, _ in G.ORDEN:
    if tipo != "mano": continue
    D, P, m, ini = clip._mano(cl); g = clip.lineas("m_" + cl); ev = clip.crudo("m_" + cl)["manos"][0]["eventos"]; EQ = {"claude": "A", "gpt": "B"}; pts = [ini["A"], ini["B"]]
    def ver(tx, donde):
        for a, b in marcadores(tx):
            if sorted((a, b)) not in [sorted(x) for x in vale]: MAL.append((cl, donde, f"dice {a} a {b} y la libreta marca {pts[0]}-{pts[1]}", tx))
    leer = lambda e: [e["marcador"]["claude"], e["marcador"]["gpt"]] if "claude" in e["marcador"] else [e["marcador"]["A"], e["marcador"]["B"]]
    vale = [pts]; r0 = g.RELATO.get((1, -1), ""); ver(r0, "al empezar"); antes = visto.get(D["p"])
    if antes and D["mano"] - antes[0] > 1:
        s = f"se saltean {D['mano'] - antes[0] - 1} manos ({antes[1][0]}-{antes[1][1]} -> {pts[0]}-{pts[1]})"
        if not AVISO.search(r0): MAL.append((cl, "salto", s + " y no se avisa", r0))
        if not (set(pts) <= set(numeros(r0))): MAL.append((cl, "salto", s + " y no dice cómo van los dos", r0))
    for i, e in enumerate(ev):
        if e["tipo"] == "puntos": pts = leer(e)
        vale = [pts]; j = i + 1          # los puntos que se anotan ahí mismo, mientras habla, también valen
        while j < len(ev) and ev[j]["tipo"] == "puntos": vale.append(leer(ev[j])); j += 1
        for k in sorted(k for k in g.RELATO if k[0] == 1 and i <= k[1] < i + 1): ver(g.RELATO[k], f"evento {k[1]}")
    visto[D["p"]] = (D["mano"], tuple(pts))
print(len(MAL), "para corregir"); [print("  ", *x[:3], "|", x[3]) for x in MAL]; sys.exit(bool(MAL))
