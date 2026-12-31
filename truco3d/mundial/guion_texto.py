"""El guion de un episodio en texto para leer (markdown).  EPISODIO=guion_ep1 python3 guion_texto.py"""
import importlib, json, os, sys; os.environ.setdefault("EPISODIO", "guion_ep1")
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [AQUI]
import clip; from equipos import IAS
G = importlib.import_module(os.environ["EPISODIO"]); TIT = {"plano": "Plano del salón", "tablero": "Los contadores", "tablas": "Tablas de los cuatro grupos", "cruces": "Los cruces de cuartos", "campeon": "El campeón"}
for t, x, e in G.ORDEN:
    if t != "mano":
        print(f"\n## {'Los cruces de semifinales' if e.get('fase') == 5 else TIT[t]}{': grupo ' + e['grupo'] if e.get('grupo') else ''}\n"); [print(f"**RELATO:** {r}\n") for r in e.get("relato", [])]; continue
    D, P, m, ini = clip._mano(x); g = clip.lineas("m_" + x); fin = m["marcador"]; n = {"claude": IAS[P["uno"]]["dice"], "gpt": IAS[P["dos"]]["dice"]}; ev = clip.crudo("m_" + x)["manos"][0]["eventos"]
    print(f"\n## {n['claude']} contra {n['gpt']}, mano {D['mano']}: de {ini['A']} a {ini['B']} pasa a {fin['A']} a {fin['B']}\n")
    if (1, -1) in g.RELATO: print(f"**RELATO:** {g.RELATO[(1, -1)]}\n")
    for i, z in enumerate(ev):
        tx = g.X.get((1, i), (None, None))[1]
        if tx: print(f"{n[z['quien']]}: {tx}\n")
        if (1, i) in g.RELATO: print(f"**RELATO:** {g.RELATO[(1, i)]}\n")
